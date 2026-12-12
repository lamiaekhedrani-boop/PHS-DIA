"""Configuration et réutilisation des contrats expérimentaux."""
from hashlib import file_digest
import json
import os
from pathlib import Path
import resource
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "results"
CONFIG = json.loads((ROOT / "config.json").read_text())
OLD = ROOT.parent / "supervised_boosting"
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "2"
os.environ.setdefault("MPLCONFIGDIR", "/tmp/phs-corrected-matplotlib")
sys.path.insert(0, str(ROOT.parent))

from public_dataset.src.events import DAY, Event, History, NATIVE

FEATURES = (*NATIVE, "users_per_ip_10min")


def available():
    with open("/proc/meminfo") as stream:
        return next(int(line.split()[1]) / 1024 for line in stream if line.startswith("MemAvailable:"))


BUDGET = min(1024, int(available() / 4))


def memory():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    if rss > .85 * BUDGET or available() < 512:
        raise MemoryError(f"Pic RSS de {rss:.1f} Mio, budget de {BUDGET} Mio.")
    return rss


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def save(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)
