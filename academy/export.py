"""Export a reproducible training database for use in external SQLite clients."""
import argparse
import sqlite3
from pathlib import Path
from contextlib import closing
from .data import build,describe

def export(path,seed=42,scale=1):
    path=Path(path)
    if path.exists():
        raise ValueError("Choose a new database path; existing files are never overwritten.")
    with closing(build(seed,scale)) as source,closing(sqlite3.connect(str(path))) as destination:
        source.backup(destination)
        return describe(destination)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--scale",type=int,choices=range(1,21),default=1)
    args=parser.parse_args()
    for table in export(args.output,args.seed,args.scale):
        print(table["name"],table["rows"])
