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
from commands.diem import check_diem
from commands.tkb import check_tkb
from commands.lichthi import check_lich_thi
from commands.hocphi import check_hoc_phi
from commands.chao import check_chao
from commands.todo import check_todo
from commands.menu import xu_ly_lenh
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
def main() -> None:
    print("NanhDev - Starting ...")
    session = None

    while True:
        try:
            cfg = load_config()
            session = check_diem(session, cfg)
            check_tkb(session, cfg)
            check_lich_thi(session, cfg)
            check_hoc_phi(session, cfg)
            check_chao(cfg)
            check_todo(cfg)
            for _ in range(15):
                try:
                    xu_ly_lenh(session, cfg)
                except Exception:
                    pass
                time.sleep(2)
            continue
        except Exception as e:
            print(f" Lỗi: {e}")
            session = None
            time.sleep(30)
if __name__ == "__main__":
    main()

