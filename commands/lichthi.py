import json
import os
import random
from datetime import datetime, timedelta, timezone
import requests

HK_URL = "https://qldt1.ute.udn.vn/hoc-ky-sinh-vien"
LICHTHI_URL = "https://qldt1.ute.udn.vn/sinh-vien/lich-thi/danh-sach"

DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "lichthi.json",
)

_da_nhac = set()


def lay_gif_thi():
    reaction = random.choice(["nervous", "sweat", "thumbsup", "happy", "wave"])
    try:
        r = requests.get(f"https://api.otakugifs.xyz/gif?reaction={reaction}", timeout=10)
        r.raise_for_status()
        url = r.json().get("url", "")
        if url.lower().endswith(".gif"):
            return url
    except Exception:
        pass
    return ""


def lay_lich_thi(session):
    r_hk = session.get(HK_URL, timeout=15)
    r_hk.raise_for_status()
    ds_hk = r_hk.json().get("data", [])
    if not ds_hk:
        return {}

    ket_qua = {}
    for hk in ds_hk[:3]:
        ma_hk = hk.get("maHK", "")
        r_lt = session.get(f"{LICHTHI_URL}/{ma_hk}", timeout=15)
        r_lt.raise_for_status()
        for item in r_lt.json().get("data", []):
            lhp = (item.get("tenLHP") or "").strip()
            mon = (item.get("tenHP") or "").strip()
            if not mon:
                continue
            ngay_raw = (item.get("ngThi") or "").split("T")[0]
            ket_qua[f"{ma_hk}_{lhp}_{mon}"] = {
                "lhp": lhp,
                "mon": mon,
                "gv": (item.get("hoTenGV") or "").strip(),
                "ngay": ngay_raw,
                "gio": (item.get("gioThi") or "").strip(),
                "phong": (item.get("phongThi") or "").strip(),
                "ghichu": (item.get("ghiChu") or "").strip(),
            }
    return ket_qua


def doc_lichthi():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def luu_lichthi(ds):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(ds, f, ensure_ascii=False, indent=2)


def _fmt_ngay(ngay_iso):
    try:
        return datetime.strptime(ngay_iso, "%Y-%m-%d").strftime("%d/%m/%Y")
    except Exception:
        return ngay_iso or "Chưa rõ"


def gui_lich_thi(cfg, tieu_de, ds_mon):
    lines = [f"📝 <b><u>{tieu_de}</u></b>", ""]
    for m in ds_mon:
        ngay_dep = _fmt_ngay(m.get("ngay", ""))
        dem = f"  •  <i>{m['dem']}</i>" if m.get("dem") else ""
        ghichu = f"\n• Ghi chú: <i>{m['ghichu']}</i>" if m.get("ghichu") else ""
        lines.append(
            f"<blockquote>📘 <b>{m['mon']}</b>{dem}\n"
            f"• Ngày: <code>{ngay_dep}</code>  |  Giờ: <code>{m['gio'] or '-'}</code>\n"
            f"• Phòng: <b>{m['phong'] or '-'}</b>{ghichu}</blockquote>\n"
        )
    lines.append("⚡ <i>NanhDev QLDT Bot</i>")
    caption = "\n".join(lines)

    token = cfg["bot_token"]
    chat_id = cfg["chat_id"]
    gif_url = lay_gif_thi()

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


def check_lich_thi(session, cfg):
    lt_moi = lay_lich_thi(session)
    lt_cu = doc_lichthi()

    if not lt_cu and lt_moi:
        luu_lichthi(lt_moi)
    else:
        mon_moi = [v for k, v in lt_moi.items() if k not in lt_cu or lt_cu[k] != v]
        if mon_moi:
            gui_lich_thi(cfg, "CẬP NHẬT LỊCH THI MỚI", mon_moi)
            luu_lichthi(lt_moi)

    now = datetime.now(timezone(timedelta(hours=7)))
    today_key = now.strftime("%Y-%m-%d")
    if "06:00" <= now.strftime("%H:%M") <= "06:05" and today_key not in _da_nhac:
        sap_thi = []
        for v in lt_moi.values():
            if not v.get("ngay"):
                continue
            try:
                so_ngay = (datetime.strptime(v["ngay"], "%Y-%m-%d").date() - now.date()).days
            except ValueError:
                continue
            if 0 <= so_ngay <= 3:
                nhan = "Hôm nay thi!" if so_ngay == 0 else f"Còn {so_ngay} ngày"
                sap_thi.append({**v, "dem": nhan})

        if sap_thi:
            gui_lich_thi(cfg, "NHẮC LỊCH THI SẮP TỚI", sap_thi)
        _da_nhac.add(today_key)

