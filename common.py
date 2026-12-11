import os
import requests
from datetime import datetime

WEBHOOK_URL = os.environ.get("WEBHOOK_URL")

def log_msg(msg):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}")

def notify(msg):
    if not WEBHOOK_URL:
        log_msg("NOTIFY SKIPPED: WEBHOOK_URL 未設定")
        return
    try:
        requests.post(WEBHOOK_URL, json={"msg": msg}, timeout=10)
    except requests.exceptions.RequestException as e:
        log_msg(f"NOTIFY FAILED:{e}")

def warn_msg(msg, logfile):
    log_msg(msg)
    with open(logfile, "a") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    notify(msg)