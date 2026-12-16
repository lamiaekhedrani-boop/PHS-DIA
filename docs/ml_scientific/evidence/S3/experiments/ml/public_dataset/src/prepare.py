"""Lecture ZIP progressive, tri SQLite et extraction avant échantillonnage."""
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
from hashlib import blake2b, sha256
import io
from itertools import groupby, islice
import shutil
import sqlite3
import struct
from time import perf_counter, process_time
from zipfile import ZipFile
import zlib

from .events import DAY, DEVICES, NATIVE, Event, History, boolean, from_rba
from .runtime import ARCHIVE, BUDGET, CONFIG, DATA, OUT, check_memory, digest, rss_mib, save

MD5 = "cc1b1078b3929650e6c08678caffcc57"
LABELS = ("attack", "ato")
PARTS = ("D1", "D2", "D3", "D4", "D5a", "D5b", "D5c")
META = ("id", "time", *LABELS, "device", "ip_seen_d1", "user_seen_d1", "weight")
FEATURE_FIELDS = (*META, *NATIVE)
MISSING = ("", "-")


@contextmanager
def partial_csv(path):
    """Préfixe local ZIP64 non vérifié, exclusivement pour le pilote."""
    with path.open("rb") as stream:
        while True:
            header = stream.read(30)
            sig, _, flags, method, _, _, _, size, _, n, e = struct.unpack("<4s5H3I2H", header)
            if sig != b"PK\x03\x04" or flags or method not in (0, 8):
                raise ValueError("En-tête ZIP non pris en charge.")
            name = stream.read(n)
            stream.read(e)
            if name.endswith(b".csv"):
                break
            stream.seek(size, io.SEEK_CUR)
        if method != 8:
            raise ValueError("Le pilote attend une entrée CSV DEFLATE.")

        def lines():
            pending = b""
            decoder = zlib.decompressobj(-15)
            while chunk := stream.read(65_536):
                *complete, pending = (pending + decoder.decompress(chunk)).split(b"\n")
                for line in complete:
                    yield line.decode("utf-8") + "\n"
        yield lines()


@contextmanager
def dataset(pilot):
    if pilot and not ARCHIVE.exists():
        with partial_csv(ARCHIVE.with_suffix(".zip.part")) as stream:
            yield stream, {"integrity": "Préfixe non vérifié, pilote uniquement."}
        return
    with ZipFile(ARCHIVE) as archive:
        csv_file, = (item for item in archive.infolist() if item.filename.endswith(".csv"))
        if not pilot and digest(ARCHIVE, "md5") != MD5:
            raise ValueError("Empreinte officielle MD5 différente.")
        metadata = {
            "url": "https://zenodo.org/records/6782156",
            "version": "v1.0.0", "license": "CC BY 4.0",
            "doi": "10.5281/zenodo.6782156", "publication": "10.1145/3546069",
            "archive_bytes": ARCHIVE.stat().st_size, "csv_bytes": csv_file.file_size,
            "archive_sha256": digest(ARCHIVE),
            "archive_md5_official": MD5,
        }
        with archive.open(csv_file) as binary, io.TextIOWrapper(binary, encoding="utf-8", newline="") as file:
            yield file, metadata


def connect(path):
    db = sqlite3.connect(path)
    db.executescript("PRAGMA journal_mode=DELETE; PRAGMA synchronous=NORMAL; "
                     "PRAGMA cache_size=-65536; PRAGMA temp_store=FILE; PRAGMA threads=1;")
    return db


def ingest(db, stream, limit):
    reader = csv.reader(stream)
    fields = next(reader)
    indices = {field: fields.index(field) for field in ("User ID", "IP Address", "Login Timestamp",
               "Login Successful", "Is Attack IP", "Is Account Takeover", "Device Type", "index")}
    db.execute("CREATE TABLE event (id INTEGER PRIMARY KEY, t INTEGER NOT NULL, "
               "subject TEXT, ip TEXT, success INTEGER NOT NULL, attack INTEGER NOT NULL, "
               "ato INTEGER NOT NULL, device INTEGER NOT NULL)")
    missing = [0] * len(fields)
    empty = [0] * len(fields)
    last = -1
    regressions = 0
    observed = 0
    source = islice(reader, limit) if limit else reader
    chunk_size = 25_000
    while batch := list(islice(source, chunk_size)):
        rows = []
        for values in batch:
            if len(values) != len(fields):
                raise ValueError(f"Ligne CSV invalide, index de lecture {observed}.")
            for index, value in enumerate(values):
                empty[index] += value == ""
                missing[index] += value in MISSING
            get = lambda name: values[indices[name]]
            event = from_rba({name: get(name) for name in ("User ID", "IP Address", "Login Timestamp", "Login Successful")})
            regressions += event.time < last
            last = event.time
            device = get("Device Type").lower()
            rows.append((int(get("index")), event.time, event.subject, event.ip, event.success,
                         boolean(get("Is Attack IP")), boolean(get("Is Account Takeover")),
                         DEVICES.index(device) if device in DEVICES else len(DEVICES)))
            observed += 1
        with db:
            db.executemany("INSERT INTO event VALUES (?,?,?,?,?,?,?,?)", rows)
        if observed % 250_000 == 0:
            print(f"Ingestion : {observed:,} lignes, pic {rss_mib():.0f} Mio", flush=True)
        check_memory()
        if rss_mib() > BUDGET * 0.55:
            chunk_size = min(chunk_size, 5_000)
    db.executescript("CREATE INDEX by_subject ON event(subject,t,id);"
                     "CREATE INDEX by_time ON event(t); CREATE INDEX by_ip ON event(ip,t);")
    return {"columns": fields, "empty": dict(zip(fields, empty)), "missing_empty_or_dash": dict(zip(fields, missing)),
            "out_of_order": regressions, "rows_raw": observed}


def iso(time):
    return datetime.fromtimestamp(time / 1000, timezone.utc).isoformat()


def profile(db):
    row = db.execute("SELECT count(*), min(t), max(t), sum(success), sum(attack), sum(ato) FROM event").fetchone()
    count, start, end, success, attack, ato = row
    monthly = db.execute("""SELECT strftime('%Y-%m',t/1000,'unixepoch') AS month,
                              count(*),sum(attack),sum(ato) FROM event GROUP BY month""").fetchall()
    people = db.execute("""SELECT count(*),min(n),avg(n),max(n),sum(n=1),sum(n<=5)
                           FROM (SELECT count(*) AS n FROM event WHERE subject IS NOT NULL GROUP BY subject)""").fetchone()
    # Projection commune. Sans identifiant de collecte, deux événements légitimes peuvent être identiques.
    repeats = db.execute("""SELECT coalesce(sum(n-1),0),coalesce(sum(CASE WHEN variants>1 THEN n ELSE 0 END),0)
      FROM (SELECT count(*) AS n,count(DISTINCT attack*2+ato) AS variants
            FROM event GROUP BY subject,t,ip,success HAVING n>1)""").fetchone()
    return {
        "rows": count, "start": iso(start), "end": iso(end), "start_ms": start, "end_ms": end,
        "successful": success, "failed": count - success, "attack": attack, "ato": ato,
        "ips": db.execute("SELECT count(DISTINCT ip) FROM event").fetchone()[0],
        "users": dict(zip(("count","min_events","mean_events","max_events","one_event","up_to_five"), people)),
        "coincident_events": repeats[0], "coincident_rows_conflicting_labels": repeats[1],
        "monthly": [dict(zip(("month", "rows", "attack", "ato"), item)) for item in monthly],
        "positive_entities": {label: dict(zip(("users","ips"), db.execute(
            f"SELECT count(DISTINCT subject), count(DISTINCT ip) FROM event WHERE {label}=1").fetchone()))
            for label in LABELS},
    }


def boundaries(db, summary, pilot):
    warm = summary["start_ms"] + (0 if pilot else CONFIG["warmup_days"] * DAY)
    rows = db.execute("SELECT count(*) FROM event WHERE t>=?", (warm,)).fetchone()[0]
    if not rows:
        raise ValueError("Aucune ligne après le warm-up.")
    cuts = [db.execute("SELECT t FROM event WHERE t>=? ORDER BY t LIMIT 1 OFFSET ?",
                       (warm, int(rows * fraction))).fetchone()[0] for fraction in CONFIG["fractions"]]
    return [warm, *cuts, summary["end_ms"] + 1]


def choose(row_id, attack, ato, modulus):
    return attack or ato or int.from_bytes(blake2b(str(row_id).encode(), digest_size=8).digest(), "little") % modulus == 0


def extract(db, cuts, directory, modulus):
    directory.mkdir(parents=True, exist_ok=True)
    db.execute("CREATE TEMP TABLE IF NOT EXISTS train_ip (ip TEXT PRIMARY KEY) WITHOUT ROWID")
    db.execute("DELETE FROM train_ip")
    db.execute("INSERT OR IGNORE INTO train_ip SELECT ip FROM event WHERE ip IS NOT NULL AND t>=? AND t<?", cuts[:2])
    totals = {}
    for part, left, right in zip(PARTS, cuts[:-1], cuts[1:], strict=True):
        values = db.execute("""SELECT count(*),count(DISTINCT subject),count(DISTINCT ip),sum(attack),sum(ato)
                              FROM event WHERE t>=? AND t<?""", (left, right)).fetchone()
        totals[part] = dict(zip(("rows","users","ips","attack","ato"), values))
        attack_modulus = max(1, int((values[3] or 0) / 20_000 + .999)) if modulus > 1 else 1
        totals[part].update(start=iso(left), end_exclusive=iso(right), attack_modulus=attack_modulus)
    from bisect import bisect_right
    from contextlib import ExitStack

    with ExitStack() as stack:
        writers = {}
        for part in PARTS:
            file = stack.enter_context((directory / f"{part}.csv.tmp").open("w", newline=""))
            writers[part] = csv.writer(file)
            writers[part].writerow(FEATURE_FIELDS)
        cursor = db.execute("SELECT subject,t,id,ip,success,attack,ato,device FROM event ORDER BY subject,t,id")
        processed = 0
        for subject, user_rows in groupby(cursor, key=lambda row: row[0]):
            history = History()
            seen = False
            for time, cohort in groupby(user_rows, key=lambda row: row[1]):
                # Le contrôle mémoire interrompt les cohortes exceptionnellement grandes.
                batch = []
                partition = bisect_right(cuts, time) - 1
                for record in cohort:
                    _, _, row_id, ip, success, attack, ato, device = record
                    event = Event(time, subject, ip, bool(success))
                    weight = 1 if ato or partition < 0 else (totals[PARTS[partition]]["attack_modulus"] if attack else modulus)
                    if partition >= 0 and choose(row_id, 0, 0, weight):
                        values = history.features(event)
                        ip_seen = ip is not None and db.execute(
                            "SELECT 1 FROM train_ip WHERE ip=?", (ip,)).fetchone() is not None
                        writers[PARTS[partition]].writerow(
                            (row_id,time,attack,ato,device,int(ip_seen),int(seen),weight,*values.values()))
                    elif not batch:
                        history.features(event, emit=False)
                    if subject:
                        batch.append(event)
                    processed += 1
                    if processed % 25_000 == 0:
                        check_memory()
                for event in batch:
                    history.append(event)
                if partition == 0:
                    seen = True
        print(f"Historique calculé sur {processed:,} événements.", flush=True)
    for part in PARTS:
        path = directory / f"{part}.csv"
        path.with_suffix(".csv.tmp").replace(path)
        totals[part]["feature_file_sha256"] = digest(path)
        totals[part]["feature_file_bytes"] = path.stat().st_size
        totals[part]["source_partition_sha256"] = partition_digest(db, cuts[PARTS.index(part):PARTS.index(part)+2])
    return totals


def partition_digest(db, cuts):
    digestor = sha256()
    for row in db.execute("SELECT id,t,subject,ip,success,attack,ato,device FROM event WHERE t>=? AND t<? ORDER BY t,id", cuts):
        digestor.update(repr(row).encode("utf-8") + b"\n")
    return digestor.hexdigest()


def run(pilot=0):
    started = perf_counter()
    cpu = process_time()
    directory = DATA / ("pilot" if pilot else "full")
    results = OUT / ("pilot" if pilot else "full")
    directory.mkdir(parents=True, exist_ok=True)
    database = directory / "events.sqlite"
    if (results / "data.json").exists() and all((directory / f"{part}.csv").exists() for part in PARTS):
        raise FileExistsError("Préparation déjà terminée pour ce périmètre.")
    if database.exists():
        raise FileExistsError(f"Base d'une préparation interrompue : {database}")
    if not pilot and shutil.disk_usage(DATA).free < 15 * 1024**3:
        raise RuntimeError("Préparation complète suspendue : 15 Gio libres requis.")
    with connect(database) as db:
        with dataset(pilot) as (stream, provenance):
            ingestion = ingest(db, stream, pilot)
        ingested = perf_counter()
        summary = profile(db)
        cuts = boundaries(db, summary, pilot)
        modulus = 1 if pilot else CONFIG["negative_sampling_modulus"]
        statistics = extract(db, cuts, directory, modulus)
    save(results / "data.json", {"provenance": provenance, "ingest": ingestion, "profile": summary,
          "partitions": statistics, "pilot_limit": pilot, "negative_sampling_modulus": modulus,
          "database_bytes": database.stat().st_size, "ingest_seconds": ingested - started,
          "total_seconds": perf_counter() - started, "cpu_seconds": process_time() - cpu,
          "peak_rss_mib": rss_mib(), "budget_mib": BUDGET})
