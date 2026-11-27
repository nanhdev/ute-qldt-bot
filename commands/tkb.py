import html
import random
import re
from datetime import datetime, timedelta, timezone
import requests
TKB_URL = "https://qldt1.ute.udn.vn/sinh-vien/thoi-khoa-bieu"
_da_gui = set()
def _clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def lay_tkb(session, target_date):
    ngay_query = target_date.strftime("%Y-%m-%d")
    ngay_tim = target_date.strftime("%d/%m")

    resp = session.get(f"{TKB_URL}?ngay={ngay_query}", timeout=15)
    resp.raise_for_status()
    html_text = resp.text

    if "tkbw-session" not in html_text:
        ma_hks = re.findall(r'<option value="(\d+)"', html_text)[:3]
        for hk in ma_hks:
            r = session.get(f"{TKB_URL}?MaHocKy={hk}&ngay={ngay_query}", timeout=15)
            r.raise_for_status()
            if "tkbw-session" in r.text:
                html_text = r.text
                break

    days = re.split(r'<div class="tkbw-day[^"]*">', html_text)[1:]
    for day_html in days:
        m_date = re.search(r'<span class="tkbw-day__date">([^<]+)</span>', day_html)
        if not m_date or _clean(m_date.group(1)) != ngay_tim:
            continue

        m_name = re.search(r'<span class="tkbw-day__name">([^<]+)</span>', day_html)
        thu = _clean(m_name.group(1)) if m_name else ""

        sessions = []
        blocks = re.split(r'<div class="tkbw-session[^"]*"[^>]*>', day_html)[1:]
        for blk in blocks:
            def get_cls(cls):
                m = re.search(rf'<span class="{cls}"[^>]*>(.*?)</span>', blk, re.DOTALL)
                return _clean(m.group(1)) if m else ""

            tiet = get_cls("tkbw-session__time")
            mon = get_cls("tkbw-session__name")
            gv = get_cls("tkbw-session__gv")
            phong = get_cls("tkbw-session__room")
            if mon:
                sessions.append({"tiet": tiet, "mon": mon, "gv": gv, "phong": phong})

        return thu, sessions

    return "", []

def lay_gif_tkb():
    reaction = random.choice(["happy", "smile", "wave", "thumbsup", "yay"])
    try:
        r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", timeout=10)
        r.raise_for_status()
        url = r.json().get("url", "")
        if url.lower().endswith(".gif"):
            return url
    except Exception:
        pass
    return ""


def gui_tkb(cfg, nhan, thu, ngay_str, ds_buoi):
    lines = [f"📅 <b><u>LỊCH HỌC {nhan.upper()}</u></b> • <i>{thu}, {ngay_str}</i>", ""]

    if not ds_buoi:
        lines.append(f"<blockquote>🎉 {nhan} không có lịch học, nghỉ ngơi nhé!</blockquote>")
    else:
        for b in ds_buoi:
            lines.append(
                f"<blockquote>📘 <b>{b['mon']}</b>\n"
                f"• Tiết: <code>{b['tiet']}</code>  |  Phòng: <b>{b['phong']}</b>\n"
                f"• GV: <i>{b['gv']}</i></blockquote>\n"
            )

    lines.extend(["", "⚡ <i>NanhDev QLDT Bot</i>"])
    caption = "\n".join(lines)
    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]
    gif_url = lay_gif_tkb()

    if gif_url and len(caption) <= 1024:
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


def check_tkb(session, cfg):
    now = datetime.now(timezone(timedelta(hours=7)))
    hm = now.strftime("%H:%M")
    today_key = now.strftime("%Y-%m-%d")

    if "20:00" <= hm <= "20:05" and f"toi_{today_key}" not in _da_gui:
        target = now + timedelta(days=1)
        thu, ds_buoi = lay_tkb(session, target)
        gui_tkb(cfg, "Ngày mai", thu, target.strftime("%d/%m"), ds_buoi)
        _da_gui.add(f"toi_{today_key}")

    elif "06:30" <= hm <= "06:35" and f"sang_{today_key}" not in _da_gui:
        thu, ds_buoi = lay_tkb(session, now)
        gui_tkb(cfg, "Hôm nay", thu, now.strftime("%d/%m"), ds_buoi)
        _da_gui.add(f"sang_{today_key}")

