import json
import os
import random
from datetime import datetime, timedelta, timezone
import requests

_da_nhac_hp = set()
HOCPHI_URL = "https://qldt1.ute.udn.vn/sinh-vien/hoc-phi/danh-sach"
DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "hocphi.json",
)

def lay_hoc_phi(session):
    r = session.get(HOCPHI_URL, timeout=15)
    r.raise_for_status()
    new_data = (r.json().get("data") or {}).get("newData") or []

    ket_qua = {}
    for item in new_data:
        hk = str(item.get("maHocKy", ""))
        if not hk:
            continue
        ket_qua[hk] = {
            "hk": hk,
            "tc": item.get("soTinChi", 0),
            "tong": int(item.get("totalAmount") or 0),
            "da_nop": int(item.get("paidAmount") or 0),
            "con_no": int(item.get("conNo") or 0),
            "trang_thai": item.get("congNoStatusLabel") or item.get("statusLabel") or "",
        }
    return ket_qua


def doc_hoc_phi():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def luu_hoc_phi(ds):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(ds, f, ensure_ascii=False, indent=2)


def _fmt_tien(so):
    return f"{so:,}".replace(",", ".") + " đ"


def lay_gif_hp():
    reaction = random.choice(["happy", "cry", "sweat", "thumbsup", "smile"])
    try:
        r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", timeout=10)
        r.raise_for_status()
        url = r.json().get("url", "")
        if url.lower().endswith(".gif"):
            return url
    except Exception:
        pass
    return ""


def gui_hoc_phi(cfg, tieu_de, ds_ky):
    lines = [f"💳 <b><u>{tieu_de}</u></b>", ""]
    for hp in ds_ky:
        no_str = _fmt_tien(hp["con_no"])
        icon = "✅" if hp["con_no"] == 0 else "⚠️"
        lines.append(
            f"<blockquote>📘 <b>Học kỳ {hp['hk']}</b> <i>({hp['tc']} TC)</i>\n"
            f"• Tổng phải nộp: <code>{_fmt_tien(hp['tong'])}</code>\n"
            f"• Đã nộp: <code>{_fmt_tien(hp['da_nop'])}</code>\n"
            f"• Còn nợ: <b>{no_str}</b> {icon} <i>({hp['trang_thai']})</i></blockquote>\n"
        )
    lines.append("⚡ <i>NanhDev QLDT Bot</i>")
    caption = "\n".join(lines)

    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]
    gif_url = lay_gif_hp()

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


def check_hoc_phi(session, cfg):
    hp_moi = lay_hoc_phi(session)
    hp_cu = doc_hoc_phi()

    if not hp_cu and hp_moi:
        luu_hoc_phi(hp_moi)
        return

    thay_doi = [v for k, v in hp_moi.items() if k not in hp_cu or hp_cu[k] != v]
    if thay_doi:
        gui_hoc_phi(cfg, "CẬP NHẬT HỌC PHÍ", thay_doi)
        luu_hoc_phi(hp_moi)

    now = datetime.now(timezone(timedelta(hours=7)))
    today_key = now.strftime("%Y-%m-%d")
    if "06:00" <= now.strftime("%H:%M") <= "06:05" and today_key not in _da_nhac_hp:
        con_no = [v for v in hp_moi.values() if v.get("con_no", 0) > 0]
        if con_no:
            gui_hoc_phi(cfg, "NHẮC ĐÓNG HỌC PHÍ", con_no)
        _da_nhac_hp.add(today_key)
