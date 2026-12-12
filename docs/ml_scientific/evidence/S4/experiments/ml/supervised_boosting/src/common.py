"""Ressources et sorties de l'étude."""
import json
import os
from pathlib import Path
import resource
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
SEED = 42
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "2"
os.environ.setdefault("MPLCONFIGDIR", str(ARTIFACTS / "matplotlib"))

# Réutilisation explicite des modules expérimentaux, indépendants de l'application.
sys.path.insert(0, str(ROOT.parent / "src"))
sys.path.insert(0, str(ROOT.parent))
from public_dataset.src.events import DAY, Event, HISTORICAL, History, NATIVE, VERSION, from_keycloak

FEATURES = (*NATIVE, "users_per_ip_10min")


def available():
    with open("/proc/meminfo") as file:
        return next(int(line.split()[1]) / 1024 for line in file if line.startswith("MemAvailable:"))


BUDGET = min(1024, int(available() / 4))


def check_memory():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    if peak > .85 * BUDGET or available() < 512:
        raise MemoryError(f"Pic RSS {peak:.1f} Mio, budget {BUDGET} Mio.")
    return peak


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n")
    tmp.replace(path)


def load(path):
    return json.loads(path.read_text())
