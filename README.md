# GTote - Google Drive to Telegram Desktop Sync (PySide6)

## 1) Assumptions

1. App chạy local trên Windows 10/11 trước tiên, nhưng code vẫn chạy được trên macOS/Linux nếu có đủ dependency.
2. Telegram dùng **Bot API** nên giới hạn upload mặc định theo bot hiện tại là 50MB mỗi file.
3. Người dùng cung cấp `config/credentials.json` từ Google Cloud OAuth Desktop app.
4. MVP ưu tiên luồng folder sync; input file ID vẫn parse được và có thể mở rộng cho single-file action.
5. Scheduler dùng timer nội bộ app; khi đóng app thì scheduler dừng.

## 2) Product Specification

- Kết nối Google Drive OAuth 2.0, lưu token cục bộ.
- Parse link/ID file hoặc folder Drive.
- Tải danh sách file folder (tùy chọn recursive), filter theo extension/keyword/time.
- Download file về local với chế độ xử lý trùng tên: skip/rename/overwrite.
- Upload tự động lên Telegram theo mẫu caption.
- Lưu trạng thái đã xử lý vào SQLite để tránh re-upload file không đổi.
- Có dashboard, logs realtime, lịch sử jobs, settings persist.

## 3) Implementation Plan

1. Config + models (dataclass settings, file, job).
2. SQLite + repository cho processed files và job history.
3. Google Drive service: OAuth, list folder, download/export.
4. Telegram service: test kết nối, test message, upload file.
5. Sync service: anti-duplicate + full sync pipeline.
6. PySide6 UI theo sidebar 6 màn hình.
7. Scheduler service không overlap job.
8. Logging ra file + realtime UI panel.
9. Tests cho parser/validator/sync decision.
10. README + `.env.example`.

## 4) Text UI Wireframe

```text
+---------------------------------------------------------------------------------+
| Sidebar                | Main Panel                                             |
|------------------------+--------------------------------------------------------|
| Dashboard              | [Trạng thái Drive] [Trạng thái Telegram]              |
| Google Drive           | [Folder local] [Last sync] [Counters]                 |
| Telegram               | [Kết nối Drive] [Test Telegram] [Download/Upload/Sync]|
| Sync Jobs              |                                                        |
| Logs                   |                                                        |
| Settings               |                                                        |
+---------------------------------------------------------------------------------+

Google Drive Screen:
[Link/ID input][Parse ID][Load Files]
[Recursive][Ext Filter][Keyword][Modified After]
[Table files]
[Download Selected]

Telegram Screen:
[Bot token]
[Chat ID / @channel]
[Caption template]
[(*) Document] [( ) Media]
[Test Connection] [Send Test Message]
```

## 5) Proposed File Tree

```text
app.py
main.py
requirements.txt
README.md
.env.example
config/
  settings.py
ui/
  main_window.py
  dashboard_view.py
  drive_view.py
  telegram_view.py
  jobs_view.py
  logs_view.py
  settings_view.py
services/
  google_drive_service.py
  telegram_service.py
  sync_service.py
  scheduler_service.py
storage/
  database.py
  repositories.py
models/
  file_item.py
  job_record.py
  app_settings.py
utils/
  logger.py
  validators.py
  link_parser.py
  helpers.py
tests/
  test_link_parser.py
  test_validators.py
  test_sync_logic.py
```

---

## Setup

### 1. Create virtual env and install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Google Drive API setup

1. Vào [Google Cloud Console](https://console.cloud.google.com/).
2. Tạo project mới.
3. Enable **Google Drive API**.
4. Vào **APIs & Services > OAuth consent screen**, cấu hình app type External (hoặc Internal nếu workspace).
5. Vào **Credentials > Create Credentials > OAuth client ID**.
6. Chọn **Desktop app**.
7. Download JSON và lưu thành `config/credentials.json`.

Lần đầu kết nối app sẽ mở browser để đăng nhập và tạo `config/token.json`.

### 3. Telegram bot setup

1. Chat với `@BotFather` trên Telegram.
2. Dùng `/newbot`, lấy bot token.
3. Thêm bot vào group/channel nếu cần.
4. Lấy chat ID:
   - Cách nhanh: gửi message vào chat/group rồi gọi:
     `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   - Dùng `chat.id` trong JSON.

### 4. Run app

```bash
python main.py
```

## Build EXE (Windows)

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed main.py
```

Copy thêm `config/credentials.json` cạnh executable hoặc đóng gói bằng spec tùy nhu cầu.

## Notes

- UI label dùng tiếng Việt, code/comment dùng tiếng Anh.
- Nếu Telegram upload lỗi giới hạn dung lượng, app sẽ báo rõ lỗi.
- Trạng thái anti-duplicate dựa trên `(drive_file_id, modified_time)` trong SQLite.
