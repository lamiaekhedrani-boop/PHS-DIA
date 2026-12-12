import argparse

parser=argparse.ArgumentParser()
parser.add_argument("stage",choices=("generate","compare","final","retrain","notebooks","report"))
stage=parser.parse_args().stage
if stage=="generate":
    from .dataset import generate
    generate()
elif stage in ("compare","final","retrain"):
    from .study import comparison,final,retrain
    {"compare":comparison,"final":final,"retrain":retrain}[stage]()
elif stage=="notebooks":
    from .notebooks import execute
    execute()
else:
    from .report import report
    report()
