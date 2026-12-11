# server-monitor

透過 Python 寫的 Linux 伺服器監控腳本。定時檢查服務狀態、主機 port 和網站狀態回應，發現異常就寫 log，並透過 n8n Webhook 寄告警通知信。

## 功能

- **check_svc.py**：檢查本機的 systemd 服務（例如 ssh、docker、smbd）有沒有在運作
  - 服務名稱用參數傳入：`check_svc.py ssh docker`
  - 用 `systemctl` 查 LoadState（服務存不存在）和 is-active（有沒有在跑）
  - 每個指令都有 timeout（不會卡住）
- **check_port.py**：檢查其他主機
  - **Port 檢查**：用 socket 連線測試，可以分辨 refused（有回應但沒服務）和 timeout（通常是防火牆）
  - **網站檢查**：用 requests 確認 HTTP status code 是 200（port 通不代表網站正常）
  - 主機和網址清單從 `config.json` 讀取（不寫死在程式裡）
- **common.py**：共用函式
  - `log_msg`：寫一般 log
  - `warn_msg`：寫警告 log＋發告警通知
  - `notify`：POST 到 n8n Webhook（沒設定網址或送失敗都不會讓主程式當掉）

## 使用方式

1. 複製設定檔範本，填入要監控的主機：
   ```bash
   cp config.example.json config.json
   ```
2. 檢查 JSON 格式：
   ```bash
   python3 -m json.tool config.json
   ```
3. 手動測試（寫入 /var/log 需要 sudo權限）：
   ```bash
   sudo python3 check_svc.py ssh docker
   sudo python3 check_port.py
   ```
4. 部署：把程式、common.py、config.json 放在**同一個資料夾**
   ```bash
   sudo cp check_svc.py check_port.py common.py config.json /usr/local/bin/
   ```
5. 設定 root crontab（`sudo crontab -e`），每行各自帶 Webhook 網址：
   ```
   # 服務：ssh、docker 每小時；smbd 每天
   0 * * * * WEBHOOK_URL=http://localhost:5678/webhook/check-svc /usr/bin/python3 /usr/local/bin/check_svc.py ssh docker >> /var/log/crontab_warning_svc_py.log 2>&1
   0 0 * * * WEBHOOK_URL=http://localhost:5678/webhook/check-svc /usr/bin/python3 /usr/local/bin/check_svc.py smbd >> /var/log/crontab_warning_svc_py.log 2>&1

   # 主機 port＋網站：每小時
   0 * * * * WEBHOOK_URL=http://localhost:5678/webhook/check-port /usr/bin/python3 /usr/local/bin/check_port.py >> /var/log/crontab_warning_port_py.log 2>&1
   ```
   >兩支程式用不同的 Webhook，n8n 那邊就可以設定不同的信件主旨。

## 設定檔格式

`servers` 是「IP: [port 清單]」，`urls` 是要檢查 status code 的網址（請參考 `config.example.json`）。

> config.json 含真實 IP，已經用 `.gitignore` 排除，不會上傳。

## Log 位置

| 檔案 | 內容 |
|---|---|
| `/var/log/warning_svc_py.log` | check_svc 的警告 |
| `/var/log/warning_port_py.log` | check_port 的警告 |
| `/var/log/crontab_warning_svc_py.log` | cron 執行 check_svc 的輸出（含 OK 和錯誤訊息） |
| `/var/log/crontab_warning_port_py.log` | cron 執行 check_port 的輸出 |

>排查時先看 warning log；如果什麼都沒有，再看 crontab log 有沒有 Traceback。

## 通知

Webhook 網址從環境變數 `WEBHOOK_URL` 讀取，**不寫在程式裡**。n8n 端：Webhook（POST）→ Gmail，信件內容用 `{{ $json.body.msg }}`。

## 環境

- Ubuntu Server
- Python 3（requests）
- n8n（Docker）
- cron

---