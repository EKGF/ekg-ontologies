"""Run every test module in its own process, several at a time."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from pathlib import Path
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]


def run(module, tests):
    started = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests), "-p", module.name],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    count = re.search(r"^Ran (\d+) tests?", result.stdout, re.MULTILINE)
    return result, int(count[1]) if count else 0, time.monotonic() - started


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1,
                        help="How many modules to run at the same time (default: one per processor)")
    parser.add_argument("--tests", type=Path, default=ROOT / "tests", help="Directory with the test modules")
    arguments = parser.parse_args()
    # Large modules tend to take longest, so start with those.
    modules = sorted(arguments.tests.glob("test_*.py"), key=lambda path: -path.stat().st_size)
    if not modules:
        parser.error(f"no test modules in {arguments.tests}")
    total, failed = 0, []
    with ThreadPoolExecutor(arguments.jobs) as pool:
        running = {pool.submit(run, module, arguments.tests): module.name for module in modules}
        for done in as_completed(running):
            result, count, seconds = done.result()
            total += count
            passed = result.returncode == 0 and count > 0
            print(f"{'ok  ' if passed else 'FAIL'} {running[done]}: {count} tests in {seconds:.0f}s", flush=True)
            if not passed:
                failed.append(running[done])
                print(result.stdout, flush=True)
    print(f"\n{total} tests in {len(modules)} modules, {len(failed)} modules failed")
    for name in sorted(failed):
        print(f"  {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
