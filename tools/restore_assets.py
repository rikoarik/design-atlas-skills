#!/usr/bin/env python3
"""Explicit opt-in offline restore. Normal skill installation never calls this."""
from pathlib import Path
import argparse
import subprocess
import sys
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1]/"skills/dexotic-design-atlas")
    parser.add_argument("--timeout",type=float,default=20)
    parser.add_argument("--jobs",type=int,choices=range(1,9),default=1,help="Legacy option; the verified fetcher processes references sequentially")
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    cmd=[sys.executable,str(args.root/"scripts/reference_assets.py"),"--root",str(args.root),"--all","--timeout",str(args.timeout)]
    if args.dry_run: cmd.append("--dry-run")
    return subprocess.call(cmd)
if __name__=="__main__": raise SystemExit(main())
