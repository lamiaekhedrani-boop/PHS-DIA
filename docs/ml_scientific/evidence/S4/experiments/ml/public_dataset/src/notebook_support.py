"""Lecture commune des instantanés de résultats pour Jupyter."""
from .runtime import OUT

import json

from IPython.display import Image, display

results = OUT / "full"
pilot = OUT / "pilot"


def read(name, *, pilote=False):
    path = results / name
    if pilote and not path.exists() and (pilot / name).exists():
        path = pilot / name
        print("Périmètre : pilote sur le préfixe RBA.")
    if not path.exists():
        print(f"Phase incomplète : {name} indisponible.")
        return None
    return json.loads(path.read_text())


def figure(name, interpretation):
    path = results / name
    if path.exists():
        display(Image(filename=str(path)))
        print(interpretation)
