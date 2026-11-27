from datetime import datetime, timedelta
import requests
from commands.diem import lay_diem, tinh_gpa
from commands.tkb import lay_tkb, gui_tkb
from commands.lichthi import lay_lich_thi, gui_lich_thi
from commands.hocphi import lay_hoc_phi, gui_hoc_phi
from commands.todo import them_nhac, doc_todo
_offset = None
def xu_ly_lenh(session, cfg):
    global _offset
    token = cfg["bot_token"]
    my_chat_id = str(cfg["chat_id"])

    params = {"timeout": 1}
    if _offset is not None:
        params["offset"] = _offset

    r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", params=params, timeout=10)
    if r.status_code != 200:
        return

    for upd in r.json().get("result", []):
        _offset = upd["update_id"] + 1
        msg = upd.get("message") or {}
        chat_id = str((msg.get("chat") or {}).get("id", ""))
        raw_text = (msg.get("text") or "").strip()
        text = raw_text.lower()

        if chat_id != my_chat_id or not text.startswith("/"):
            continue

        if text in ("/start", "/help"):
            help_msg = (
                "⚡ <b><u>@NanhDev QLDT BOT</u></b>\n\n"
                "<blockquote>📌 <b>Danh sách lệnh:</b>\n"
                "• /diem — Xem GPA & tổng tín chỉ\n"
                "• /tkb — Xem lịch học hôm nay\n"
                "• /tkb_mai — Xem lịch học ngày mai\n"
                "• /lichthi — Xem các môn sắp thi\n"
                "• /hocphi — Xem công nợ học phí\n"
                "• /nhac 21:00 Nội dung — Đặt nhắc việc\n"
                "• /todo — Xem danh sách việc</blockquote>"
            )
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": my_chat_id, "text": help_msg, "parse_mode": "HTML"},
                timeout=15,
            )

        elif text == "/diem":
            ds = lay_diem(session)
            gpa_4, gpa_10, tong_tc = tinh_gpa(ds)
            msg_diem = (
                "📊 <b><u>TỔNG QUAN ĐIỂM</u></b>\n\n"
                f"<blockquote>📚 Số môn đã có điểm: <b>{len(ds)}</b>\n"
                f"• GPA hệ 4: <code>{gpa_4}</code> / 4.0\n"
                f"• GPA hệ 10: <code>{gpa_10}</code> / 10\n"
                f"• Tổng tín chỉ: <b>{tong_tc} TC</b></blockquote>"
            )
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": my_chat_id, "text": msg_diem, "parse_mode": "HTML"},
                timeout=15,
            )

        elif text in ("/tkb", "/tkb_mai"):
            d = datetime.now() + (timedelta(days=1) if text == "/tkb_mai" else timedelta(0))
            nhan = "Ngày mai" if text == "/tkb_mai" else "Hôm nay"
            thu, ds_buoi = lay_tkb(session, d)
            gui_tkb(cfg, nhan, thu, d.strftime("%d/%m"), ds_buoi)

        elif text == "/lichthi":
            hom_nay = datetime.now().date()
            lt = [
                v for v in lay_lich_thi(session).values()
                if not v.get("ngay") or datetime.strptime(v["ngay"], "%Y-%m-%d").date() >= hom_nay
            ]
            if not lt:
                requests.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": my_chat_id, "text": "📝 Hiện chưa có lịch thi nào."},
                    timeout=15,
                )
            else:
                gui_lich_thi(cfg, "LỊCH THI HIỆN TẠI", lt[:10])

        elif text == "/hocphi":
            hp = list(lay_hoc_phi(session).values())
            if not hp:
                requests.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": my_chat_id, "text": "💳 Hiện chưa có dữ liệu học phí."},
                    timeout=15,
                )
            else:
                gui_hoc_phi(cfg, "THÔNG TIN HỌC PHÍ", hp)

        elif text.startswith("/nhac"):
            parts = raw_text.split(maxsplit=3)
            item = None
            if len(parts) >= 3 and ":" in parts[1]:
                item = them_nhac(parts[1], " ".join(parts[2:]))
            elif len(parts) == 4 and "/" in parts[1] and ":" in parts[2]:
                item = them_nhac(f"{parts[1]} {parts[2]}", parts[3])

            if item:
                reply = f"✅ Set thành công: <b>{item['text']}</b> lúc <code>{item['time']}</code>"
            else:
                reply = "⚠️ Cú pháp: <code>/nhac 21:00 Nội dung</code> hoặc <code>/nhac 29/11 21:00 Nội dung</code>"
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": my_chat_id, "text": reply, "parse_mode": "HTML"},
                timeout=15,
            )

        elif text == "/todo":
            ds = doc_todo()
            if not ds:
                reply = "📝 Danh sách nhắc việc đang trống."
            else:
                lines = ["📋 <b><u>DANH SÁCH NHẮC VIỆC</u></b>", ""]
                for idx, item in enumerate(ds, 1):
                    lines.append(f"{idx}. <code>{item['time']}</code> — <b>{item['text']}</b>")
                reply = "\n".join(lines)
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": my_chat_id, "text": reply, "parse_mode": "HTML"},
                timeout=15,
            )
