"""Mesures de ressources sous Linux et écritures atomiques."""
import hashlib
import json
import os
from pathlib import Path
import resource

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "results"
DATA = ROOT / "data" / "processed"
ARCHIVE = ROOT / "data" / "raw" / "rba" / "rba-dataset.zip"
CONFIG = json.loads((ROOT / "configs" / "study.json").read_text())
MIB = 1024**2

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "2"


def rss_mib():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def available_mib():
    with open("/proc/meminfo") as stream:
        for line in stream:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1024
    raise RuntimeError("Mémoire disponible inconnue.")


BUDGET = min(2048, int(available_mib() / 4))


def check_memory():
    if rss_mib() >= BUDGET * 0.85 or available_mib() < 512:
        raise MemoryError(f"Traitement interrompu pour préserver le système. Pic {rss_mib():.0f} Mio, budget {BUDGET} Mio.")


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)
