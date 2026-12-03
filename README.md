<div align="center">

# 🎓 NanhDev QLDT Assistant Bot

**Trợ lý Telegram tự động dành cho sinh viên Đại học Sư phạm Kỹ thuật - Đại học Đà Nẵng (`qldt1.ute.udn.vn`)**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot%20API-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![Requests](https://img.shields.io/badge/Requests-Pure%20HTTP-green?style=for-the-badge)](https://pypi.org/project/requests/)
[![Author](https://img.shields.io/badge/Author-NanhDev-0f172a?style=for-the-badge&logo=github)](https://github.com/NanhDev)

</div>

---

## ✨ Tính năng nổi bật

- 📊 **Canh điểm thi mới tự động (`30s/lần`)**: Phát hiện ngay khi có môn mới công bố điểm, tự tính **GPA hệ 4 & hệ 10**, tổng số tín chỉ và gửi thông báo kèm GIF anime.
- 📅 **Nhắc Thời khóa biểu thông minh**: Tự động nhận diện học kỳ hiện tại theo ngày, gửi TKB **ngày mai lúc `20:00`** và **hôm nay lúc `06:30`** (kèm tiết học, phòng học, giảng viên).
- 📝 **Canh Lịch thi & Đếm ngược**: Báo ngay khi trường xếp lịch thi mới và nhắc đếm ngược mỗi sáng **`06:00`** cho các môn thi trong `0–3` ngày tới.
- 💳 **Theo dõi Học phí & Công nợ**: Tự động báo khi có khoản thu mới hoặc nhắc đóng học phí lúc **`06:00`** sáng nếu vẫn còn công nợ.
- ⏰ **Nhắc việc / Deadline cá nhân**: Đặt lịch nhắc theo giờ hoặc ngày cụ thể qua Telegram, tự động xóa khi đã hoàn thành nhắc.
- ☀️ **Chào buổi sáng & Chúc ngủ ngon**: Tự động gửi lời chúc kèm GIF vào **`05:30`** sáng và **`22:00`** tối.
- 🇻🇳 **Chuẩn giờ Việt Nam (`UTC+7`)**: Hoạt động chính xác dù chạy trên máy cá nhân hay VPS nước ngoài.
- ⚡ **Siêu nhẹ & Không cần cài đặt phức tạp**: Chỉ dùng duy nhất thư viện `requests` (tự động cài nếu máy chưa có) và chặn sinh `__pycache__`.

---

## 📂 Cấu trúc dự án

```text
├── bot.py                  # File khởi chạy chính & điều phối bot
├── config.json             # Cấu hình Cookie QLDT, Bot Token, Chat ID
├── commands/
│   ├── diem.py             # Canh điểm mới & tính GPA
│   ├── tkb.py              # Lấy & nhắc Thời khóa biểu tự động
│   ├── lichthi.py          # Canh lịch thi mới & đếm ngược
│   ├── hocphi.py           # Theo dõi công nợ học phí
│   ├── todo.py             # Quản lý & nhắc Deadline cá nhân
│   ├── chao.py             # Chào buổi sáng & Chúc ngủ ngon
│   └── menu.py             # Xử lý lệnh tương tác trực tiếp trên Telegram
└── data/
    ├── diem.json           # Lưu mốc bảng điểm đã đồng bộ
    ├── lichthi.json        # Lưu mốc lịch thi đã đồng bộ
    ├── hocphi.json         # Lưu mốc học phí đã đồng bộ
    └── todo.json           # Lưu danh sách việc cần nhắc
```

---

## 🚀 Hướng dẫn cài đặt từ A–Z

### Bước 1: Tải mã nguồn & cài Python
- Cài đặt **Python 3.10+** (khi cài trên Windows nhớ tích chọn **Add Python to PATH**).
- Clone repository về máy:
  ```bash
  git clone https://github.com/NanhDev/ute-qldt-bot.git
  cd ute-qldt-bot
  ```

### Bước 2: Tạo Bot Telegram & lấy `chat_id`
1. Mở Telegram, tìm **`@BotFather`** -> gửi `/newbot` -> đặt tên và username (kết thúc bằng `bot`) để nhận **Bot Token**.
2. Mở link bot vừa tạo, bấm **Start** (bắt buộc để bot có quyền nhắn tin cho bạn).
3. Tìm **`@userinfobot`** trên Telegram -> bấm **Start** để lấy dãy số `Id` (đây chính là **`chat_id`** của bạn).

### Bước 3: Lấy Cookie & cấu hình `config.json`
*(Do cổng QLDT sử dụng xác thực CAPTCHA khi đăng nhập, bot dùng cookie phiên đăng nhập từ trình duyệt thay cho tài khoản/mật khẩu).*

1. Đăng nhập tại `https://qldt1.ute.udn.vn` trên trình duyệt (nên tick **Ghi nhớ tài khoản** để cookie giữ được lâu hơn).
2. Mở **DevTools (`F12`)** -> tab **Network** -> bấm **F5** tải lại trang -> chọn một request tới `qldt1.ute.udn.vn`.
3. Ở mục **Request Headers**, copy toàn bộ giá trị của dòng **`Cookie`**.
4. Mở file `config.json` ở thư mục gốc và điền thông tin:

```json
{
  "cookie": "CHUOI_COOKIE_QLDT_CUA_BAN",
  "bot_token": "TOKEN_CUA_BOTFATHER",
  "chat_id": "CHAT_ID_CUA_BAN"
}
```

> [!WARNING]
> Tuyệt đối không chia sẻ hoặc push file `config.json` chứa `cookie` thật và `bot_token` lên GitHub công khai!

> [!NOTE]
> Khi cookie hết hạn, bot sẽ báo lỗi trên màn hình console và thử lại mỗi 30 giây. Bạn chỉ cần đăng nhập lại trên trình duyệt, dán cookie mới vào `config.json` và lưu lại là bot sẽ tự chạy tiếp.

### Bước 4: Khởi chạy Bot
Chạy trực tiếp bằng lệnh:
```bash
python bot.py
```
*(Nếu máy chưa cài `requests`, `bot.py` sẽ tự động cài đặt ngay ở lần chạy đầu tiên).*

---

## 💬 Danh sách lệnh Telegram

Bạn có thể nhắn trực tiếp cho bot bất cứ lúc nào (phản hồi trong `1–2 giây`):

| Lệnh | Chức năng | Ví dụ |
| :--- | :--- | :--- |
| `/start`, `/help` | Hiển thị bảng hướng dẫn lệnh | `/help` |
| `/diem` | Xem nhanh GPA hệ 4, hệ 10 & tổng tín chỉ | `/diem` |
| `/tkb` | Xem thời khóa biểu hôm nay | `/tkb` |
| `/tkb_mai` | Xem thời khóa biểu ngày mai | `/tkb_mai` |
| `/lichthi` | Xem các môn sắp thi & môn GV tổ chức thi | `/lichthi` |
| `/hocphi` | Kiểm tra tổng học phí, đã nộp & công nợ | `/hocphi` |
| `/nhac` | Đặt nhắc việc theo giờ hoặc ngày + giờ | `/nhac 21:00 Nộp bài Web`<br>`/nhac 29/11 20:00 Ôn thi` |
| `/todo` | Xem danh sách việc đang chờ nhắc | `/todo` |

---

## ⏰ Lịch trình tự động (Giờ Việt Nam UTC+7)

| Thời gian | Tác vụ tự động |
| :--- | :--- |
| **Mỗi 30 giây** | Quét điểm thi mới, lịch thi mới, biến động học phí & kiểm tra deadline `/nhac` |
| **05:30 sáng** | Chào buổi sáng kèm Thứ / Ngày / Tháng / Năm |
| **06:00 sáng** | Đếm ngược lịch thi (`0–3` ngày tới) & nhắc đóng học phí (nếu còn nợ) |
| **06:30 sáng** | Gửi Thời khóa biểu hôm nay |
| **20:00 tối** | Gửi Thời khóa biểu ngày mai |
| **22:00 tối** | Gửi lời chúc ngủ ngon |

---

<div align="center">
  Phát triển bởi <b>NanhDev</b> • Chúc bạn học tập thật tốt! 🎓
</div>

