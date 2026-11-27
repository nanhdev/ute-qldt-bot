import html
import json
import os
import random
import re
from datetime import datetime
import requests
QLDT_LOGIN_PAGE = "https://qldt1.ute.udn.vn/login"
QLDT_LOGIN_API = "https://qldt1.ute.udn.vn/Account/Login"
QLDT_GRADES_URL = "https://qldt1.ute.udn.vn/sinh-vien/ket-qua-hoc-tap"
DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "diem.json",
)
def login_qldt(msv, password):
    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Referer": QLDT_LOGIN_PAGE,
    })
    resp_get = session.get(QLDT_LOGIN_PAGE, timeout=15)
    resp_get.raise_for_status()

    match = re.search(
        r'name="__RequestVerificationToken"[^>]*value="([^"]+)"',
        resp_get.text,
    )
    if not match:
        raise RuntimeError("Không tìm thấy __RequestVerificationToken trên trang login.")

    payload = {
        "ReturnUrl": "",
        "LoaiTaiKhoan": "SinhVien",
        "Email": msv,
        "Password": password,
        "__RequestVerificationToken": match.group(1),
        "RememberMe": "false",
    }

    resp_post = session.post(
        QLDT_LOGIN_API,
        data=payload,
        allow_redirects=False,
        timeout=15,
    )
    location = resp_post.headers.get("Location", "")
    has_auth_cookie = ".AspNetCore.Identity.Application" in session.cookies

    if not (resp_post.status_code == 302 and "/sinh-vien" in location and has_auth_cookie):
        raise RuntimeError("Login failed")

    return session
LETTER_TO_GPA4 = {
    "A": 4.0,
    "B": 3.0,
    "C": 2.0,
    "D": 1.0,
    "F": 0.0,
}
def lay_diem(session):
    resp = session.get(QLDT_GRADES_URL, timeout=15)
    resp.raise_for_status()

    grades = {}
    rows = re.findall(r'<tr class="tenHP"[^>]*>(.*?)</tr>', resp.text, re.DOTALL)

    for row in rows:
        cols = re.findall(r"<td[^>]*>(.*?)</td>", row, re.DOTALL)
        if len(cols) < 7:
            continue

        clean = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
        ma_hp = clean(cols[0])
        lop_hp = clean(cols[1])
        ten_hp = clean(cols[2])
        tc_str = clean(cols[3])
        dtk_str = clean(cols[4])
        letter = clean(cols[5])
        hoc_ky = clean(cols[6])

        if not dtk_str or not letter:
            continue

        try:
            credits = float(tc_str)
            score_10 = float(dtk_str)
        except ValueError:
            continue

        key = f"{ma_hp}_{lop_hp}"
        grades[key] = {
            "name": ten_hp,
            "credits": int(credits) if credits.is_integer() else credits,
            "score_10": score_10,
            "score_4": LETTER_TO_GPA4.get(letter.upper()),
            "letter": letter,
            "semester": hoc_ky,
        }

    return grades


def tinh_gpa(ds_diem):
    tong_tc = 0
    tong_4 = 0.0
    tong_10 = 0.0

    for item in ds_diem.values():
        tc = item.get("credits", 0)
        d4 = item.get("score_4")
        d10 = item.get("score_10")
        if tc > 0 and d4 is not None and d10 is not None:
            tong_tc += tc
            tong_4 += d4 * tc
            tong_10 += d10 * tc

    if tong_tc == 0:
        return 0.0, 0.0, 0

    return round(tong_4 / tong_tc, 2), round(tong_10 / tong_tc, 2), tong_tc


def doc_diem():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def luu_diem(ds_diem):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(ds_diem, f, ensure_ascii=False, indent=2)


def lay_gif():
    category = random.choice(["happy", "dance", "thumbsup", "smile"])
    try:
        resp = requests.get(f"https://nekos.best/api/v2/{category}", timeout=10)
        resp.raise_for_status()
        results = resp.json().get("results", [])
        if results:
            url = results[0].get("url", "")
            if url.lower().endswith(".gif"):
                return url
    except Exception:
        pass
    return ""


def gui_tele(cfg, mon_moi, gpa_4, gpa_10, tong_tc):
    lines = ["🎓 <b><u>CẬP NHẬT ĐIỂM THI MỚI</u></b>", ""]

    for item in mon_moi:
        name = item["name"]
        tc = item.get("credits", "?")
        d10 = item.get("score_10", "-")
        chu = item.get("letter", "-")
        lines.append(
            f"<blockquote>📘 <b>{name}</b> <i>({tc} tín chỉ)</i>\n"
            f"• Điểm số: <code>{d10}</code>\n"
            f"• Điểm chữ: <b>{chu}</b></blockquote>"
        )

    lines.extend([
        "",
        f"<blockquote>📊 <b>Tổng quan tích lũy</b>\n"
        f"• GPA hệ 4: <code>{gpa_4}</code> / 4.0\n"
        f"• GPA hệ 10: <code>{gpa_10}</code> / 10\n"
        f"• Tổng tín chỉ: <b>{tong_tc} TC</b></blockquote>",
        "",
        "⚡ <i>NanhDev QLDT Bot</i>",
    ])

    caption = "\n".join(lines)
    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]
    media_url = cfg.get("media_url", "").strip() or lay_gif()

    if media_url.lower().endswith(".gif"):
        media_endpoint = f"https://api.telegram.org/bot{token}/sendAnimation"
        media_key = "animation"
    elif media_url:
        media_endpoint = f"https://api.telegram.org/bot{token}/sendPhoto"
        media_key = "photo"
    else:
        media_endpoint = None
        media_key = None

    if media_endpoint and len(caption) <= 1024:
        resp = requests.post(
            media_endpoint,
            json={"chat_id": chat_id, media_key: media_url, "caption": caption, "parse_mode": "HTML"},
            timeout=15,
        )
        resp.raise_for_status()
        return

    if media_endpoint:
        requests.post(
            media_endpoint,
            json={"chat_id": chat_id, media_key: media_url},
            timeout=15,
        )

    resp = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": caption, "parse_mode": "HTML"},
        timeout=15,
    )
    resp.raise_for_status()


def check_diem(session, cfg):
    if session is None:
        session = login_qldt(cfg["msv"], cfg["password"])
        print("Login qldt.ute.udn.vn success")

    diem_moi = lay_diem(session)
    diem_cu = doc_diem()

    if not diem_cu and diem_moi:
        gpa_4, gpa_10, tong_tc = tinh_gpa(diem_moi)
        luu_diem(diem_moi)
        summary = (
            "✅ <b>ĐỒNG BỘ BẢNG ĐIỂM THÀNH CÔNG</b>\n\n"
            f"<blockquote>📚 Tổng số môn: <b>{len(diem_moi)}</b> ({tong_tc} TC)\n"
            f"📊 GPA hệ 4: <code>{gpa_4}</code> / 4.0\n"
            f"📈 GPA hệ 10: <code>{gpa_10}</code> / 10</blockquote>\n\n"
            "👀 <i>Bot đang canh điểm mới mỗi 30 giây...</i>"
        )
        requests.post(
            f"https://api.telegram.org/bot{cfg['bot_token']}/sendMessage",
            json={"chat_id": cfg["chat_id"], "text": summary, "parse_mode": "HTML"},
            timeout=15,
        ).raise_for_status()
        return session

    mon_moi = [
        info for key, info in diem_moi.items()
        if key not in diem_cu or diem_cu[key] != info
    ]

    if mon_moi:
        gpa_4, gpa_10, tong_tc = tinh_gpa(diem_moi)
        gui_tele(cfg, mon_moi, gpa_4, gpa_10, tong_tc)
        luu_diem(diem_moi)
        print(f"[+] Nhận điểm  {len(mon_moi)} môn ")
    else:
        pass

    return session

