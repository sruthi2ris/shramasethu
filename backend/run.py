"""Quick start: creates DB, runs migrations, starts the dev server."""

import subprocess
import sys

if __name__ == "__main__":
    if "setup" in sys.argv:
        subprocess.run([sys.executable, "setup_db.py"])

    subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"])
