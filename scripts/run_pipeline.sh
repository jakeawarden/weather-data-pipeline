#!/bin/bash

# Navigate to the project root
cd "$(dirname "$0")/.." || exit 1

# Execute the pipeline with an exclusive file lock
.venv/bin/python - <<'PYTHON'
import fcntl
import subprocess
import sys

with open("logs/pipeline.lock", "a") as lock:
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Pipeline already running. Skipping execution.")
        sys.exit(0)

    result = subprocess.run([sys.executable, "main.py"])
    sys.exit(result.returncode)
PYTHON