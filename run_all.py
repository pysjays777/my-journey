"""Run every project's tests, and optionally redraw every chart."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECTS = ["transfer-check", "promo-assistant", "kpi-pipeline", "support-triage", "crypto-research"]


def main():
    failed = []
    for p in PROJECTS:
        print(f"== {p}")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=ROOT / p)
        if r.returncode:
            failed.append(p)
        if "--charts" in sys.argv:
            subprocess.run([sys.executable, "charts.py"], cwd=ROOT / p, check=True)
    print("all tests passed" if not failed else f"failed: {', '.join(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
