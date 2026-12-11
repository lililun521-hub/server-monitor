import subprocess
import sys
from common import log_msg, warn_msg

LOGFILE = "/var/log/warning_svc_py.log"

services = sys.argv[1:]

if len(services) == 0:
    print("錯誤：沒有指定要檢查的服務")
    sys.exit(1)

for svc in services:
    try:
        result = subprocess.run(["systemctl", "show", "-p", "LoadState", "--value", svc], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        warn_msg(f"{svc} LoadState TIMEOUT", LOGFILE)
        continue

    load = result.stdout.strip()

    if load == "not-found":
        warn_msg(f"{svc} NOT FOUND", LOGFILE)
        continue

    try:
        result = subprocess.run(["systemctl", "is-active", svc], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        warn_msg(f"{svc} is-active TIMEOUT", LOGFILE)
        continue

    status = result.stdout.strip()

    if status == "active":
        log_msg(f"{svc} OK")
    elif status == "failed":
        warn_msg(f"{svc} FAILED", LOGFILE)
    elif status == "inactive":
        warn_msg(f"{svc} STOPPED", LOGFILE)
    else:
        warn_msg(f"{svc} UNKNOWN", LOGFILE)