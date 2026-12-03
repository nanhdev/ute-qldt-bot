import subprocess
import sys
sys.dont_write_bytecode = True

try:
    import requests
except ImportError:
    print("[*] Dang cai dat thu vien requests...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])

import json
import os
import time
from datetime import datetime
from commands.diem import check_diem
from commands.tkb import check_tkb
from commands.lichthi import check_lich_thi
from commands.hocphi import check_hoc_phi
from commands.chao import check_chao
from commands.todo import check_todo
from commands.menu import xu_ly_lenh

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
def log(level: str, message: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{level}] {message}", flush=True)
def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
def main() -> None:
    print("========================================")
    print("  NanhDev QLDT Bot - Starting...")
    print("========================================", flush=True)
    session = None
    is_running = False

    while True:
        try:
            cfg = load_config()
            session = check_diem(session, cfg)
            check_tkb(session, cfg)
            check_lich_thi(session, cfg)
            check_hoc_phi(session, cfg)
            check_chao(cfg)
            check_todo(cfg)
            if not is_running:
                info = getattr(session, "student_info", {}) or {}
                if info.get("name") or info.get("msv"):
                    parts = []
                    if info.get("name"):
                        parts.append(info["name"])
                    if info.get("msv"):
                        parts.append(f"MSV: {info['msv']}")
                    if info.get("major"):
                        parts.append(f"Ngành: {info['major']}")
                    log("INFO", "Tài khoản: " + " | ".join(parts))
                is_running = True
            for _ in range(15):
                try:
                    xu_ly_lenh(session, cfg)
                except Exception:
                    pass
                time.sleep(2)
            continue
        except Exception as e:
            is_running = False
            log("ERR", f"Lỗi: {e}")
            log("INFO", "Tạm dừng ...30s thử lại")
            session = None
            time.sleep(30)
if __name__ == "__main__":
    main()

