import random
from datetime import datetime, timedelta, timezone
import requests

_da_chao = set()


def _lay_gif(reactions):
    reaction = random.choice(reactions)
    try:
        r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", timeout=10)
        r.raise_for_status()
        url = r.json().get("url", "")
        if url.lower().endswith(".gif"):
            return url
    except Exception:
        pass
    return ""


def _gui(cfg, caption, reactions):
    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]
    gif_url = _lay_gif(reactions)

    if gif_url:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendAnimation",
            json={"chat_id": chat_id, "animation": gif_url, "caption": caption, "parse_mode": "HTML"},
            timeout=15,
        ).raise_for_status()
        return

    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": caption, "parse_mode": "HTML"},
        timeout=15,
    ).raise_for_status()


def check_chao(cfg):
    now = datetime.now(timezone(timedelta(hours=7)))
    hm = now.strftime("%H:%M")
    today_key = now.strftime("%Y-%m-%d")

    if "05:30" <= hm <= "05:35" and f"sang_{today_key}" not in _da_chao:
        thu_vn = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"][now.weekday()]
        ngay_str = now.strftime("%d/%m/%Y")
        caption = (
            f"☀️ <b>CHÀO BUỔI SÁNG!</b>\n\n"
            f"<blockquote>📅 Hôm nay là <b>{thu_vn}, {ngay_str}</b>\n"
            f"✨ Chúc bạn một ngày mới tràn đầy năng lượng và học tập thật tốt nhé!</blockquote>\n\n"
            f"⚡ <i>NanhDev QLDT Bot</i>"
        )
        _gui(cfg, caption, ["wave", "smile", "happy"])
        _da_chao.add(f"sang_{today_key}")

    elif "22:00" <= hm <= "22:05" and f"toi_{today_key}" not in _da_chao:
        caption = (
            f"🌙 <b>CHÚC NGỦ NGON!</b>\n\n"
            f"<blockquote>🛌 Một ngày vất vả rồi, nghỉ ngơi sớm để mai chiến tiếp nhé!\n"
            f"💤 Ngủ thật ngon nha!</blockquote>\n\n"
            f"⚡ <i>NanhDev QLDT Bot</i>"
        )
        _gui(cfg, caption, ["sleep", "tired", "pat"])
        _da_chao.add(f"toi_{today_key}")

