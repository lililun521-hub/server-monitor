import json
import os
import socket
import requests
import urllib3
from common import log_msg, warn_msg

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

with open(CONFIG_FILE) as f:
    config = json.load(f)

servers = config["servers"]
urls = config["urls"]

LOGFILE = "/var/log/warning_port_py.log"

def check_port(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=3):
            log_msg(f"{ip} {port} OK")
    except OSError as e:
        warn_msg(f"{ip} {port} ERROR: {e}", LOGFILE)

def check_http(url):
    try:
        r = requests.get(url, timeout=5, verify=False)
        if r.status_code != 200:
            warn_msg(f"{url} HTTP {r.status_code}", LOGFILE)
        else:
            log_msg(f"{url} OK")
    except requests.exceptions.RequestException as e:
        warn_msg(f"{url} ERROR: {e}", LOGFILE)


for ip in servers:
    for port in servers[ip]:
        check_port(ip, port)


for url in urls:
    check_http(url)