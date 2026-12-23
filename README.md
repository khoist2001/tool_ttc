<div align="center">

# 🚀 KHOIYI TTC STUDIO — 3D WEB UI & AUTO TOOL V3
### 💎 Bản Quyền Chính Thức: **khoiYi - VIP PREMIUM**

[![Python Version](https://img.shields.io/badge/Python-3.8%20%7C%203.10%20%7C%203.14%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![UI Mode](https://img.shields.io/badge/Interface-3D%20Web%20UI%20%2B%20CLI%20v3-22C55E?style=for-the-badge)](https://github.com/khoist2001/tool_ttc/tree/webUI)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20MacOS%20%7C%20Termux-brightgreen?style=for-the-badge)](https://github.com/khoist2001/tool_ttc)
[![Zero Extra Deps](https://img.shields.io/badge/Web%20UI-Zero%20Node.js%20%2F%20No%20Extra%20Pip-38BDF8?style=for-the-badge)](https://github.com/khoist2001/tool_ttc/tree/webUI)

*Hệ thống tự động hóa tương tác Facebook và cày xu TuongTacCheo phiên bản **3D Web UI Studio**, tích hợp nền 3D Glassmorphism mượt 60 FPS, điều khiển trực tiếp qua SSE realtime, tự cập nhật GraphQL `doc_id` và bảo vệ nick chống checkpoint toàn diện.*

---

</div>

## 📖 MỤC LỤC
- [Giới Thiệu](#-giới-thiệu)
- [Tính Năng Nổi Bật (Bản Web UI & v3)](#-tính-năng-nổi-bật-bản-web-ui--v3)
- [Công Nghệ Sử Dụng](#-công-nghệ-sử-dụng)
- [Danh Sách 10 Nhiệm Vụ Hỗ Trợ](#-danh-sách-10-nhiệm-vụ-hỗ-trợ)
- [Cấu Trúc Thư Mục](#-cấu-trúc-thư-mục)
- [Hướng Dẫn Cài Đặt](#-hướng-dẫn-cài-đặt)
- [Hướng Dẫn Chạy Web UI 3D (Khuyên Dùng)](#-hướng-dẫn-chạy-web-ui-3d-khuyên-dùng)
- [Hướng Dẫn Chạy Bản Terminal CLI](#-hướng-dẫn-chạy-bản-terminal-cli)
- [Chuẩn Bị Access Token TTC, Cookie FB & Proxy](#-chuẩn-bị-access-token-ttc-cookie-fb--proxy)
- [Xử Lý Lỗi Thường Gặp (Troubleshooting)](#-xử-lý-lỗi-thường-gặp-troubleshooting)
- [Tuyên Bố Miễn Trừ Trách Nhiệm](#-tuyên-bố-miễn-trừ-trách-nhiệm)

---

## 🌟 GIỚI THIỆU

**khoiYi TTC Studio (Nhánh `webUI`)** nâng cấp công cụ tự động cày xu trên [TuongTacCheo.com](https://tuongtaccheo.com) với **Bảng Điều Khiển Web UI 3D** tách riêng trong thư mục `web_ui/`, giữ nguyên 100% file CLI [khoiYi_ttc_v2.py](khoiYi_ttc_v2.py) ở thư mục gốc.

- **Không cần Node.js, không cần npm, không cần cài thêm thư viện ngoài** (chỉ cần `requests` có sẵn).
- **1 click mở thẳng trình duyệt** bằng `web_ui/run_ui.bat` hoặc 1 lệnh `py web_ui/server.py`.
- **Dùng chung dữ liệu** (`tokenttcfb.json`, `cookie_fb.txt`, `proxy.txt`) giữa bản Web UI và bản CLI.

---

## ✨ TÍNH NĂNG NỔI BẬT (BẢN WEB UI & V3)

### 🎨 Giao Diện Web UI 3D Spatial Glassmorphism
- **Hiệu ứng 3D thời gian thực (Offline 100%, 60 FPS):**
  - Sàn lưới **3D Cyber-Grid** phối cảnh tăng tốc khi đang chạy.
  - Khối **Icosahedron 3D** xoay theo chuột + **Lõi pha lê Octahedron 3D** đổi màu theo trạng thái (`Sẵn sàng` / `Đang chạy` / `Tạm dừng` / `Lỗi`).
  - Thẻ thống kê **3D Tilt** nghiêng theo góc chuột kèm ánh sáng phản quang (`glare`), số xu chạy lăn mượt và hiệu ứng **pháo hoa + `+Xu` bay nổi** mỗi khi nhận xu thành công.
  - Có nút **`3D FX: ON/OFF`** bật/tắt tức thì và tự tạm dừng khi ẩn tab trình duyệt.
- **Điều khiển trực tiếp không cần tắt mở lại:**
  - Bấm chọn / bỏ chọn bất kỳ nhiệm vụ nào ngay lúc tool đang chạy.
  - Nút **Bắt đầu / Tạm dừng / Tiếp tục / Dừng**, chỉnh Delay / quota đổi nick và đổi nick Facebook đang chạy bằng 1 click.
  - Thanh đếm ngược **60 FPS** đồng bộ thời gian server, không giật khựng.
- **Nhật ký Realtime (SSE) & Thống kê phiên:**
  - Theo dõi **Số dư TTC**, **+Xu phiên này**, **Tỷ lệ thành công (%)**, **Tốc độ Xu/giờ**, **Thời gian chạy**.
  - Bộ lọc log (`Tất cả` / `Thành công` / `Thất bại` / `Hệ thống`), ô tìm kiếm theo ID/loại và hiển thị rõ lý do lỗi thật từ Facebook / TTC.

### ⚙️ Nâng Cấp Lõi Tự Động Hóa v3
- **Đăng nhập TTC chuẩn API chính thức:** Dùng `POST /logintoken.php` với `access_token` để lấy `PHPSESSID`, tên tài khoản và số dư chính xác, tự động đăng nhập lại nếu phiên hết hạn.
- **Tự chuyển nhiệm vụ thông minh:** Khi nhiệm vụ đã chọn hết job hoặc gặp lỗi, tool tự quét sang các nhiệm vụ còn lại; nếu một loại lỗi 2 lần liên tiếp sẽ tạm bỏ qua 5 phút rồi quay lại.
- **Tự cập nhật `doc_id` Facebook GraphQL:** Hỗ trợ chuẩn Comet GraphQL mới nhất cho Reaction, Follow, Comment, Share và **Group (`GroupCometJoinForumMutation`)**, tự gọi `/ajax/bootloader-endpoint/` lấy `doc_id` mới nếu Facebook đổi phiên bản.
- **Tự phát hiện & loại nick Checkpoint giữa lúc chạy:** Nếu nick FB bị checkpoint / hết phiên, tool tự loại khỏi vòng xoay và chuyển sang nick LIVE tiếp theo (hoặc dừng an toàn khi hết nick sống).
- **Chống làm trùng job (`seen_jobs`) & Lọc Proxy sống/chết song song:** Bỏ qua job đã xử lý trong phiên và kiểm tra song song danh sách proxy trước khi gán cho nick FB.

---

## 🛠️ CÔNG NGHỆ SỬ DỤNG

| Thành Phần | Công Nghệ | Chi Tiết |
| :--- | :--- | :--- |
| **Core Automation** | `Python 3.8 – 3.14+` + `requests` | Lõi `Facebook` Comet GraphQL & `TuongTacCheo` REST Client tại `khoiYi_ttc_v2.py`. |
| **Web UI Server** | `ThreadingHTTPServer` + `SSE` | Server local đa luồng tích hợp sẵn trong Python stdlib (`web_ui/server.py`), đẩy log & trạng thái realtime qua `/api/events`. |
| **Frontend 3D** | `HTML5` + `CSS3 Glassmorphism` + `Canvas 3D` | Không cần build tool hay CDN ngoài, chạy mượt 60 FPS với `requestAnimationFrame`. |
| **Proxy & Check** | `ThreadPoolExecutor` | Lọc Proxy Live/Die và kiểm tra nhiều Cookie Facebook song song. |

---

## 🎯 DANH SÁCH 10 NHIỆM VỤ HỖ TRỢ

| STT | Mã Tool | Loại Nhiệm Vụ | Endpoint TTC |
| :---: | :---: | :--- | :--- |
| `1` | `LIKE` | **LIKE VIP (BÀI VIẾT)** | `/kiemtien/likepostvipcheo/` |
| `2` | `LIKE_RE` | **LIKE VIP RẺ (BÀI VIẾT)** | `/kiemtien/likepostvipre/` |
| `3` | `SUB` | **THEO DÕI (SUB)** | `/kiemtien/subcheo/` |
| `4` | `CX` | **CẢM XÚC VIP (REACTION)** | `/kiemtien/camxucvipcheo/` |
| `5` | `CX_RE` | **CẢM XÚC VIP RẺ** | `/kiemtien/camxucvipre/` |
| `6` | `CMT` | **BÌNH LUẬN (COMMENT)** | `/kiemtien/cmtcheo/` |
| `7` | `SHARE` | **CHIA SẺ (SHARE)** | `/kiemtien/sharecheo/` |
| `8` | `PAGE` | **LIKE FANPAGE (PAGE)** | `/kiemtien/likepagecheo/` |
| `9` | `CX_CMT` | **CẢM XÚC BÌNH LUẬN** | `/kiemtien/camxuccheobinhluan/` |
| `10` | `GROUP` | **THAM GIA NHÓM (GROUP)** | `/kiemtien/thamgianhomcheo/` |

---

## 📂 CẤU TRÚC THƯ MỤC

```text
tool_ttc/
├── khoiYi_ttc_v2.py            # Lõi Facebook/TTC & Tool bản Terminal CLI v3
├── web_ui/                     # Thư mục Web UI 3D tách biệt hoàn toàn
│   ├── server.py               # Backend local + REST API + SSE realtime
│   ├── run_ui.bat              # Khởi chạy 1 click trên Windows
│   ├── README.md               # Tài liệu chi tiết riêng cho Web UI
│   └── static/
│       ├── index.html          # Giao diện Dashboard
│       ├── styles.css          # Theme Dark Glassmorphism & hiệu ứng 3D
│       ├── fx3d.js             # Engine 3D Canvas (Cyber-Grid, Core 3D, Tilt, Sparks)
│       └── app.js              # Logic điều khiển SSE & tương tác UI
├── requirements.txt            # Chỉ cần requests
├── cookie_fb.example.txt       # File mẫu Cookie Facebook
├── proxy.example.txt           # File mẫu danh sách Proxy
├── .gitignore                  # Loại trừ file nhạy cảm (tokenttcfb.json, cookie_fb.txt, proxy.txt)
└── README.md                   # Tài liệu tổng quan dự án
```

---

## 💻 HƯỚNG DẪN CÀI ĐẶT

**Yêu cầu:** Python 3.8 trở lên (khuyên dùng Python 3.10 – 3.14+).

```bash
# 1. Tải mã nguồn nhánh webUI từ GitHub
git clone -b webUI https://github.com/khoist2001/tool_ttc.git
cd tool_ttc

# 2. Cài đặt thư viện (chỉ cần requests)
pip install -r requirements.txt
```

---

## 🖥️ HƯỚNG DẪN CHẠY WEB UI 3D (KHUYÊN DÙNG)

### Cách 1: Mở 1 click trên Windows
Mở thư mục `web_ui/` và bấm đúp vào file **`run_ui.bat`**. Trình duyệt sẽ tự mở giao diện tại `http://127.0.0.1:8765`.

### Cách 2: Chạy bằng 1 dòng lệnh (Windows / Linux / macOS)
```bash
# Windows
py web_ui/server.py

# Linux / macOS
python3 web_ui/server.py
```

**Tùy chọn nâng cao:**
- Chạy không tự mở trình duyệt (ví dụ trên VPS): `py web_ui/server.py --no-browser`
- Đổi cổng (mặc định tự chọn từ `8765`): đặt biến môi trường `TTC_UI_PORT=9000`

### Quy trình thao tác trên giao diện Web UI
1. **Tab `Tài khoản TTC`:** Bấm **Chọn** tài khoản đã lưu trong `tokenttcfb.json` hoặc dán **Access_token TTC** mới rồi bấm **Đăng nhập**.
2. **Tab `Proxy` (tùy chọn):** Nạp từ `proxy.txt` hoặc dán danh sách proxy → bấm **Kiểm tra Live/Die**.
3. **Tab `Cookie FB`:** Bấm **Nạp từ `cookie_fb.txt`** (hoặc bấm **Dán Cookie tay**) để tool tự kiểm tra trạng thái `LIVE` / `CHECKPOINT`.
4. **Chọn nhiệm vụ & cấu hình:** Tích chọn các ô nhiệm vụ muốn ưu tiên, bật **Tự đổi nhiệm vụ khi hết job / lỗi**, chỉnh Delay (khuyên dùng `>= 15s`).
5. Bấm **`Bắt đầu`** trên thanh đầu trang. Trong lúc đang chạy bạn vẫn có thể bấm chọn/bỏ chọn nhiệm vụ, đổi nick FB hoặc bấm **Tạm dừng / Dừng** bất cứ lúc nào!

---

## ⌨️ HƯỚNG DẪN CHẠY BẢN TERMINAL CLI

Nếu muốn chạy trực tiếp trong terminal (nhẹ, hợp cho Termux / VPS không dùng trình duyệt):

```bash
py khoiYi_ttc_v2.py
```

**Phím nóng khi bản CLI đang chạy:**
- **`M`**: Mở menu đổi nhiệm vụ ngay lập tức.
- **`P`** hoặc **`Ctrl + C`**: Mở Menu điều khiển nhanh (đổi nhiệm vụ / đổi Delay / đổi nick FB / tiếp tục / thoát).
- **`Q`**: Thoát tool an toàn.

---

## 🔑 CHUẨN BỊ ACCESS TOKEN TTC, COOKIE FB & PROXY

### 1. Lấy Access_token TuongTacCheo
1. Đăng nhập [TuongTacCheo.com](https://tuongtaccheo.com).
2. Vào phần **Cài đặt / Thông tin tài khoản** để copy **Access_token**.
3. Vào mục **Cấu hình → Facebook** trên TTC để thêm sẵn ID các nick Facebook dùng đi làm nhiệm vụ.

### 2. Lấy Cookie Facebook
1. Đăng nhập Facebook trên Chrome / Edge / Cốc Cốc.
2. Dùng tiện ích *Cookie-Editor* hoặc *J2TEAM Cookies* copy chuỗi Cookie (**bắt buộc có `c_user=` và `xs=`**).
3. Dán vào file `cookie_fb.txt` (mỗi dòng 1 cookie) hoặc dán trực tiếp trên giao diện Web UI.

### 3. Định dạng Proxy (tùy chọn)
Lưu trong `proxy.txt` (mỗi dòng 1 proxy):
```text
103.152.112.50:8080
45.118.144.12:8080:username:password
```

---

## ❓ XỬ LÝ LỖI THƯỜNG GẶP (TROUBLESHOOTING)

| Lỗi Gặp Phải | Nguyên Nhân | Cách Khắc Phục |
| :--- | :--- | :--- |
| `Sai Access_token` | Dán sai token hoặc token đã được đổi mới trên TTC | Lấy lại Access_token trong cài đặt tài khoản TTC. |
| `Đặt nick cấu hình TTC thất bại` | Nick Facebook chưa được thêm vào mục Cấu hình của TTC | Lên web `tuongtaccheo.com/cauhinh/facebook.php` thêm ID nick FB rồi chạy lại. |
| `Tài khoản bị hạn chế (1404078)` | Facebook tạm chặn 1 thao tác (hay gặp ở GROUP/SUB) | Bật **Tự đổi nhiệm vụ**, tăng Delay lên `20–30s` hoặc đổi nick FB khác. |
| `Lỗi truy vấn` trên 1 vài bài | Bài viết trên TTC đã bị xóa hoặc đặt chế độ bạn bè | Bình thường — tool tự bỏ qua (`seen_jobs`) và chuyển sang bài/nhiệm vụ khác. |
| `PHÁT HIỆN CHECKPOINT` | Nick FB bị khóa tạm thời hoặc cookie hết hạn | Tool tự loại nick đó và chuyển sang nick LIVE tiếp theo. |
| Trình duyệt không thấy giao diện 3D mới | Cache trình duyệt còn lưu file CSS/JS cũ | Nhấn **`Ctrl + F5`** để tải lại toàn bộ giao diện mới. |

---

## ⚠️ TUYÊN BỐ MIỄN TRỪ TRÁCH NHIỆM

- Phần mềm được xây dựng phục vụ mục đích **học tập, nghiên cứu kỹ thuật tự động hóa và giao diện web realtime**.
- Người dùng tự chịu trách nhiệm đối với tài khoản và cách thức sử dụng công cụ.
- Các tệp nhạy cảm (`tokenttcfb.json`, `cookie_fb.txt`, `proxy.txt`, `web_ui/ui_config.json`) đã được cấu hình bỏ qua trong `.gitignore` để không bị đẩy lên GitHub.

---

## 👤 TÁC GIẢ & BẢN QUYỀN

- **Tác giả:** [khoiYi](https://github.com/khoist2001)
- **Phiên bản:** `v3.0 — 3D Web UI Studio`
- **Mã nguồn:** [https://github.com/khoist2001/tool_ttc](https://github.com/khoist2001/tool_ttc)
- **Copyright:** © 2026 khoiYi. All Rights Reserved.
