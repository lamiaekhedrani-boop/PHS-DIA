import argparse

parser = argparse.ArgumentParser()
parser.add_argument("stage", choices=("prepare", "compare", "final", "retrain", "notebooks"))
parser.add_argument("--pilot", type=int, default=0, help="Nombre de lignes du pilote de préparation.")
args = parser.parse_args()
if args.stage == "prepare":
    from .prepare import run
    run(args.pilot)
elif args.stage == "notebooks":
    from .notebooks import run
    run()
else:
    from .study import run
    run(args.stage)
