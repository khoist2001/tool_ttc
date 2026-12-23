# khoiYi TTC Studio — 3D Web UI

Giao diện điều khiển Web UI 3D tách biệt hoàn toàn trong thư mục `web_ui/`, tái sử dụng trực tiếp lõi `Facebook` và `TuongTacCheo` từ `../khoiYi_ttc_v2.py` mà không làm thay đổi bản CLI gốc.

## Chạy nhanh

- **Windows (1 click):** bấm đúp vào `run_ui.bat`.
- **Dòng lệnh:**
  ```bash
  py server.py
  # hoặc từ thư mục gốc:
  py web_ui/server.py
  ```
- **Tùy chọn:**
  - `py server.py --no-browser` — chỉ chạy server, không tự mở trình duyệt.
  - `TTC_UI_PORT=9000 py server.py` — chỉ định cổng thủ công (mặc định tự chọn từ `8765`).

> Không cần Node.js hay cài thêm thư viện ngoài (chỉ dùng Python stdlib + `requests` đã cài ở thư mục gốc).

## Thành phần

| File | Vai trò |
| :--- | :--- |
| `server.py` | HTTP server đa luồng (`ThreadingHTTPServer`), worker cày xu nền, REST API và luồng realtime SSE `/api/events`. |
| `run_ui.bat` | Launcher 1 click cho Windows. |
| `static/index.html` | Bố cục dashboard (Topbar điều khiển, 4 thẻ KPI 3D, thanh Telemetry 60 FPS, cột điều khiển & bảng log realtime). |
| `static/styles.css` | Hệ thống màu Dark Spatial Glassmorphism, hiệu ứng 3D Tilt/Glare, thanh đếm ngược Neon & responsive. |
| `static/fx3d.js` | Engine 3D Canvas chạy offline (Cyber-Grid, Icosahedron, Octahedron Core, Neural Particles, pháo hoa nhận xu). |
| `static/app.js` | Kết nối SSE realtime, chuyển nhiệm vụ trực tiếp lúc đang chạy, quản lý TTC / Cookie FB / Proxy. |

## API nội bộ (`127.0.0.1:8765`)

- `GET /api/state` — lấy toàn bộ trạng thái, thống kê và danh sách log hiện tại.
- `GET /api/events` — luồng **Server-Sent Events (SSE)** đẩy cập nhật tức thì (`state`, `log`, `logs_cleared`).
- `POST /api/ttc/login` · `POST /api/ttc/delete` — đăng nhập bằng `access_token` / tài khoản đã lưu và xóa tài khoản TTC.
- `POST /api/cookies/load` · `POST /api/cookies/select` — nạp & kiểm tra song song Cookie FB, đổi nick đang chạy.
- `POST /api/proxies/check` — lọc Proxy sống/chết song song.
- `POST /api/settings` — đổi danh sách nhiệm vụ, Delay, quota đổi nick, bật/tắt tự chuyển nhiệm vụ ngay khi đang chạy.
- `POST /api/worker/start` · `pause` · `resume` · `stop` — điều khiển luồng chạy nền.
