import json
import os
import random
from datetime import datetime, timedelta, timezone
import requests

DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "todo.json",
)


def _now_vn():
    return datetime.now(timezone(timedelta(hours=7)))


def doc_todo():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def luu_todo(ds):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(ds, f, ensure_ascii=False, indent=2)


def them_nhac(thoi_gian, noi_dung):
    now = _now_vn()
    parts = thoi_gian.strip().split()
    try:
        if len(parts) == 2:
            ngay_str, gio_str = parts
            ngay_fmt = "%d/%m/%Y" if len(ngay_str) > 5 else "%d/%m"
            d = datetime.strptime(ngay_str, ngay_fmt)
            nam = d.year if len(ngay_str) > 5 else now.year
            gio, phut = map(int, gio_str.split(":"))
            target = now.replace(year=nam, month=d.month, day=d.day, hour=gio, minute=phut, second=0, microsecond=0)
        else:
            gio, phut = map(int, parts[0].split(":"))
            if not (0 <= gio <= 23 and 0 <= phut <= 59):
                return None
            target = now.replace(hour=gio, minute=phut, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
    except ValueError:
        return None

    ds = doc_todo()
    item = {
        "time": target.strftime("%Y-%m-%d %H:%M"),
        "text": noi_dung.strip(),
    }
    ds.append(item)
    luu_todo(ds)
    return item


def _lay_gif():
    reaction = random.choice(["wave", "wink", "thumbsup", "happy"])
    try:
        r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", timeout=10)
        r.raise_for_status()
        url = r.json().get("url", "")
        if url.lower().endswith(".gif"):
            return url
    except Exception:
        pass
    return ""


def check_todo(cfg):
    ds = doc_todo()
    if not ds:
        return

    now_str = _now_vn().strftime("%Y-%m-%d %H:%M")
    con_lai = []
    den_han = []

    for item in ds:
        if item["time"] <= now_str:
            den_han.append(item)
        else:
            con_lai.append(item)

    if not den_han:
        return

    luu_todo(con_lai)
    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]

    for item in den_han:
        caption = (
            "⏰ <b><u>NHẮC VIỆC / DEADLINE</u></b>\n\n"
            f"<blockquote>📌 <b>{item['text']}</b>\n"
            f"🕒 Đúng hẹn: <code>{item['time']}</code></blockquote>\n\n"
            "⚡ <i>NanhDev QLDT Bot</i>"
        )
        gif_url = _lay_gif()
        if gif_url:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendAnimation",
                json={"chat_id": chat_id, "animation": gif_url, "caption": caption, "parse_mode": "HTML"},
                timeout=15,
            )
        else:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": caption, "parse_mode": "HTML"},
                timeout=15,
            )

