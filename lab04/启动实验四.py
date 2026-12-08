from pathlib import Path
import os, sys

LAB = Path(__file__).resolve().parent
for line in (LAB / ".env").read_text().splitlines() if (LAB / ".env").exists() else []:
    if "=" in line and not line.lstrip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key, value)
python = os.environ.get("LAB04_PYTHON") or str(LAB.parents[1] / "scrapy-course/.venv/bin/python")
if not Path(python).is_file():
    raise SystemExit("请通过 LAB04_PYTHON 指定已安装 requirements.txt 的 Python。")
os.chdir(LAB)
os.execv(python, [python, "-m", "jupyterlab", "--ServerApp.root_dir=" + str(LAB)])
