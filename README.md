<div align="center">

# 🚀 TOOL TƯƠNG TÁC CHÉO (TTC) FACEBOOK AUTO V2
### 💎 Bản Quyền Chính Thức: **khoiYi - VIP PREMIUM**

[![Python Version](https://img.shields.io/badge/Python-3.8%20%7C%203.10%20%7C%203.14%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20MacOS%20%7C%20Termux-brightgreen?style=for-the-badge)](https://github.com/khoist2001/tool_ttc)
[![License](https://img.shields.io/badge/License-VIP%20PREMIUM-orange?style=for-the-badge)](https://github.com/khoist2001/tool_ttc)
[![Status](https://img.shields.io/badge/Status-Active%20%26%20Updated-success?style=for-the-badge)](https://github.com/khoist2001/tool_ttc)

*Hệ thống tự động hóa tương tác Facebook và cày xu TuongTacCheo đỉnh cao, tích hợp GraphQL Comet Modern, cơ chế xoay vòng tài khoản và bảo vệ nick chống checkpoint toàn diện.*

---

</div>

## 📖 MỤC LỤC
- [Giới Thiệu](#-giới-thiệu)
- [Công Nghệ Sử Dụng (Tech Stack)](#-công-nghệ-sử-dụng-tech-stack)
- [Tính Năng Nổi Bật](#-tính-năng-nổi-bật)
- [Danh Sách Nhiệm Vụ Hỗ Trợ](#-danh-sách-nhiệm-vụ-hỗ-trợ)
- [Cấu Trúc Thư Mục](#-cấu-trúc-thư-mục)
- [Hướng Dẫn Cài Đặt Chi Tiết](#-hướng-dẫn-cài-đặt-chi-tiết)
  - [1. Windows](#1-windows)
  - [2. Linux / VPS Ubuntu](#2-linux--vps-ubuntu)
  - [3. MacOS](#3-macos)
  - [4. Android (Termux)](#4-android-termux)
- [Hướng Dẫn Cấu Hình & Sử Dụng](#-hướng-dẫn-cấu-hình--sử-dụng)
  - [Bước 1: Chuẩn bị Cookie Facebook](#bước-1-chuẩn-bị-cookie-facebook)
  - [Bước 2: Chuẩn bị Cookie/Token TuongTacCheo](#bước-2-chuẩn-bị-cookietoken-tuongtaccheo)
  - [Bước 3: Cấu hình Proxy (Tùy chọn)](#bước-3-cấu-hình-proxy-tùy-chọn)
  - [Bước 4: Khởi chạy và vận hành](#bước-4-khởi-chạy-và-vận-hành)
- [Cơ Chế Chống Checkpoint & Bảo Mật](#-cơ-chế-chống-checkpoint--bảo-mật)
- [Xử Lý Lỗi Thường Gặp (Troubleshooting)](#-xử-lý-lỗi-thường-gặp-troubleshooting)
- [Tuyên Bố Miễn Trừ Trách Nhiệm (Disclaimer)](#-tuyên-bố-miễn-trừ-trách-nhiệm-disclaimer)
- [Tác Giả & Bản Quyền](#-tác-giả--bản-quyền)

---

## 🌟 GIỚI THIỆU

**Tool Tương Tác Chéo (TTC) Facebook Auto V2** là phần mềm tự động hóa tương tác Facebook thế hệ mới được phát triển bởi tác giả **khoiYi**. 

Tool được xây dựng nhằm mục đích tối ưu hóa hiệu suất làm nhiệm vụ kiếm xu trên hệ thống `tuongtaccheo.com`, hoạt động độc lập không cần trình duyệt cồng kềnh (Headless Request-based), tiêu thụ cực ít tài nguyên RAM/CPU, tốc độ cao và độ ổn định vượt trội.

---

## 🛠️ CÔNG NGHỆ SỬ DỤNG (TECH STACK)

Dự án áp dụng các kỹ thuật reverse engineering web hiện đại và kiến trúc lập trình tối ưu:

| Thành Phần | Công Nghệ / Giải Pháp | Chi Tiết Kỹ Thuật |
| :--- | :--- | :--- |
| **Ngôn ngữ cốt lõi** | `Python 3.8+` -> `Python 3.14+` | Tối ưu hóa chu trình vòng lặp, xử lý chuỗi và tương thích hoàn toàn các bản phân phối Python mới nhất. |
| **HTTP Engine** | `requests.Session` | Quản lý kết nối TCP/HTTP Keep-Alive, duy trì Cookie jar, tùy biến Headers giả lập trình duyệt Chrome Modern. |
| **Facebook Reverse API** | `Facebook Comet GraphQL` | Trực tiếp gửi payload RelayModern: `CometUFIFeedbackReactMutation`, `CometUserFollowMutation`, `useCometUFICreateCommentMutation`, `ComposerStoryCreateMutation`. |
| **Security Token Scraper** | `Regex & DOM Parser Engine` | Tự động bóc tách các token bảo mật thời gian thực từ Facebook: `fb_dtsg`, `jazoest`, `lsd`, `c_user` qua cả gateway Desktop và Mobile. |
| **TTC Integration** | `TuongTacCheo REST Client` | Tương thích cả `PHPSESSID` lẫn `access_token`, cơ chế xử lý delay 5s chuẩn quy định để tránh lỗi phạt từ server TTC. |
| **Proxy Router** | `HTTP / HTTPS / SOCKS5` | Hỗ trợ Proxy xoay IP định dạng `IP:Port` hoặc `IP:Port:User:Pass` cho từng tài khoản Facebook riêng biệt. |
| **Giao diện Terminal** | `ANSI True Color Terminal UI` | Bảng điều khiển màu sắc sắc nét, thống kê chi tiết từng tác vụ: Thời gian, Nick FB, ID Post, Trạng thái, Xu nhận và Tổng xu. |

---

## ✨ TÍNH NĂNG NỔI BẬT

- ✅ **Giao Thức GraphQL Hiện Đại**: Không phụ thuộc vào mbasic hay selenium/playwright chậm chạp, gửi trực tiếp GraphQL mutations giống hành vi người dùng thật trên web www.facebook.com.
- ✅ **Đa Tài Khoản Facebook (Multi-Cookie)**: Nhập cookie trực tiếp trên console hoặc nạp hàng loạt từ file `cookie_fb.txt`.
- ✅ **Cơ Chế Đổi Nick Thông Minh (Smart Account Rotation)**:
  - Tự động đổi nick FB khi làm đủ hạn mức (Quota) đã đặt ra.
  - Tự động đổi sang nick khác nếu gặp chuỗi lỗi liên tiếp (Fail Streak Limit) để bảo toàn tài khoản.
- ✅ **Hỗ Trợ Proxy Chuyên Nghiệp**: Tích hợp danh sách proxy để gán IP riêng cho từng cookie FB, ngăn chặn checkpoint diện rộng.
- ✅ **Lưu Trữ Tài Khoản TTC Tự Động**: Lưu thông tin đăng nhập TTC vào file cấu hình `tokenttcfb.json`, dễ dàng chuyển đổi qua lại mà không cần nhập lại.
- ✅ **Bộ Xử Lý Comment Thông Minh**: Tự động giải mã Unicode Escape (`\u...`), bóc tách chuỗi JSON mảng từ server TTC để bình luận tự nhiên và chuẩn xác.
- ✅ **Xáo Trộn Nhiệm Vụ (Job Shuffling)**: Tự động đảo ngẫu nhiên danh sách các loại nhiệm vụ nhằm mô phỏng hành vi tự nhiên nhất.

---

## 🎯 DANH SÁCH NHIỆM VỤ HỖ TRỢ

Hệ thống hỗ trợ đầy đủ 8 loại nhiệm vụ kiếm xu phổ biến nhất trên TTC:

| Phím Chọn | Loại Nhiệm Vụ | Mã Tool | Mô Tả & Cơ Chế |
| :---: | :--- | :---: | :--- |
| `1` | **LIKE BÀI VIẾT** | `LIKE` | Tự động thả like bài viết chỉ định |
| `2` | **THEO DÕI (SUB)** | `SUB` | Follow trang cá nhân hoặc Page Profile Plus |
| `3` | **CẢM XÚC VIP (REACTION)** | `CX` | Thả cảm xúc chính xác: LIKE, LOVE, CARE, HAHA, WOW, SAD, ANGRY |
| `4` | **BÌNH LUẬN (COMMENT)** | `CMT` | Gửi bình luận theo nội dung chỉ định từ hệ thống TTC |
| `5` | **CHIA SẺ (SHARE)** | `SHARE` | Chia sẻ bài viết về Newsfeed trang cá nhân ở chế độ Công khai |
| `6` | **LIKE FANPAGE (PAGE)** | `PAGE` | Like / Follow Fanpage Facebook |
| `7` | **CẢM XÚC BÌNH LUẬN** | `CX_CMT` | Thả cảm xúc trực tiếp vào bình luận mục tiêu |
| `8` | **THAM GIA NHÓM (GROUP)** | `GROUP` | Tự động gửi yêu cầu tham gia nhóm Facebook |
| `ALL` | **TẤT CẢ NHIỆM VỤ** | `ALL` | Chạy đồng thời và xáo trộn tất cả các nhiệm vụ trên |

---

## 📂 CẤU TRÚC THƯ MỤC

```text
tool_ttc/
├── khoiYi_ttc_v2.py          # Mã nguồn chính của Tool (khoiYi VIP PREMIUM)
├── requirements.txt          # Danh sách thư viện Python cần cài đặt
├── cookie_fb.example.txt     # File mẫu cấu hình Cookie Facebook
├── proxy.example.txt         # File mẫu cấu hình danh sách Proxy
├── .gitignore                # Cấu hình bỏ qua các tệp bảo mật khi đẩy lên Git
└── README.md                 # Tài liệu hướng dẫn sử dụng và giới thiệu công nghệ
```

---

## 💻 HƯỚNG DẪN CÀI ĐẶT CHI TIẾT

### 1. Windows

**Yêu cầu:** Máy tính đã cài đặt Python 3.8 trở lên ([Tải tại python.org](https://www.python.org/downloads/)) - *Lưu ý tích chọn "Add Python to PATH" khi cài đặt*.

Mở **PowerShell** hoặc **Command Prompt (CMD)** và chạy các lệnh sau:

```powershell
# 1. Tải source code từ GitHub
git clone https://github.com/khoist2001/tool_ttc.git
cd tool_ttc

# 2. Cài đặt các thư viện cần thiết
pip install -r requirements.txt

# 3. Khởi chạy tool
python khoiYi_ttc_v2.py
```

---

### 2. Linux / VPS Ubuntu

```bash
# 1. Cập nhật hệ thống và cài đặt Python, Git
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip git

# 2. Clone mã nguồn
git clone https://github.com/khoist2001/tool_ttc.git
cd tool_ttc

# 3. Cài đặt thư viện
pip3 install -r requirements.txt

# 4. Chạy tool
python3 khoiYi_ttc_v2.py
```

*(Mẹo: Bạn có thể sử dụng `screen` hoặc `tmux` để treo tool chạy 24/7 trên VPS)*:
```bash
screen -S tool_ttc
python3 khoiYi_ttc_v2.py
# Nhấn Ctrl + A + D để ẩn tiến trình ra màn hình nền
```

---

### 3. MacOS

Mở **Terminal** và chạy:

```bash
# 1. Clone repository
git clone https://github.com/khoist2001/tool_ttc.git
cd tool_ttc

# 2. Cài đặt thư viện
pip3 install -r requirements.txt

# 3. Khởi chạy
python3 khoiYi_ttc_v2.py
```

---

### 4. Android (Termux)

Mở ứng dụng **Termux** trên điện thoại:

```bash
# 1. Cập nhật các gói gói của Termux
pkg update -y && pkg upgrade -y
pkg install -y python git

# 2. Clone repository
git clone https://github.com/khoist2001/tool_ttc.git
cd tool_ttc

# 3. Cài đặt thư viện
pip install -r requirements.txt

# 4. Chạy tool
python khoiYi_ttc_v2.py
```

---

## 🚀 HƯỚNG DẪN CẤU HÌNH & SỬ DỤNG

### Bước 1: Chuẩn bị Cookie Facebook
Để tool hoạt động, bạn cần lấy Cookie của các nick Facebook dùng để làm nhiệm vụ:
1. Đăng nhập nick Facebook trên trình duyệt máy tính (Chrome, Cốc Cốc, Edge).
2. Nhấn phím `F12` (hoặc chuột phải chọn `Kiểm tra`).
3. Chuyển sang tab **Application** (Ứng dụng) -> **Cookies** -> `https://www.facebook.com`.
4. Tìm và gom chuỗi Cookie, hoặc dùng tiện ích mở rộng (Extension) uy tín như *J2TEAM Cookies* hoặc *Cookie-Editor* để copy toàn bộ Cookie.
5. **Điều kiện bắt buộc**: Chuỗi Cookie bắt buộc phải chứa `c_user` (ID nick) và `xs` (Mã phiên).

> 💡 **Khuyên Dùng**: Tạo một file có tên `cookie_fb.txt` trong cùng thư mục với tool, dán mỗi Cookie vào một dòng. Chọn tùy chọn `[2]` khi tool khởi động để tự động nạp mà không bị đứt dòng.

### Bước 2: Chuẩn bị Cookie/Token TuongTacCheo
1. Đăng nhập vào trang web [TuongTacCheo.com](https://tuongtaccheo.com).
2. Lấy **Cookie trang web** (chứa `PHPSESSID=...`) hoặc lấy **Access Token TTC** trong mục *Cài đặt thông tin tài khoản*.
3. Lần đầu tiên chạy tool, tool sẽ hỏi và lưu tự động vào `tokenttcfb.json`. Các lần sau bạn chỉ cần chọn tài khoản theo số thứ tự mà không cần nhập lại.

### Bước 3: Cấu hình Proxy (Tùy chọn)
Nếu bạn chạy nhiều tài khoản cùng lúc trên 1 máy, hãy chuẩn bị file `proxy.txt` (mỗi dòng 1 proxy, xem mẫu tại `proxy.example.txt`):
```text
103.152.112.50:8080
45.118.144.12:8080:username:password
```

### Bước 4: Khởi chạy và vận hành
Chạy lệnh:
```bash
python khoiYi_ttc_v2.py
```
Tiến hành cài đặt theo menu hướng dẫn hiển thị trên màn hình:
1. **Chọn tài khoản TTC**: Chọn tài khoản có sẵn hoặc nhập Cookie/Token TTC mới.
2. **Proxy**: Nhập `y` nếu muốn dùng Proxy, `n` nếu dùng mạng gốc.
3. **Cookie FB**: Chọn `2` để đọc từ file `cookie_fb.txt` hoặc `1` để dán trực tiếp.
4. **Chọn nhiệm vụ**: Nhập số tương ứng (ví dụ: `2,3` để chạy Sub & Cảm xúc, hoặc gõ `ALL`).
5. **Thời gian Delay**: Khuyên dùng từ **15 - 30 giây** để đảm bảo nick an toàn.
6. **Số nhiệm vụ đổi nick**: Nhập số lượng job mỗi nick trước khi tự động đổi tài khoản (Ví dụ: `10`).
7. **Giới hạn lỗi (Fail streak)**: Số lần lỗi liên tiếp để đổi nick (Mặc định: `3`).

---

## 🛡️ CƠ CHẾ CHỐNG CHECKPOINT & BẢO MẬT

Để giữ cho tài khoản Facebook bền bỉ và không bị quét:
1. **Tuân thủ Delay 5 giây nhận tiền**: Server TTC yêu cầu tối thiểu 5 giây sau khi làm job trên FB mới được bấm nhận tiền. Tool đã tích hợp sẵn delay này.
2. **Cơ chế Fallback thông minh**: Khi GraphQL Desktop không trích xuất được `doc_id`, tool tự động chuyển hướng qua Mobile Web endpoint và AJAX để hoàn thành tác vụ.
3. **Bảo mật tuyệt đối**: File `.gitignore` mặc định bỏ qua `cookie_fb.txt`, `tokenttcfb.json` và `proxy.txt` để không bao giờ vô tình đẩy thông tin cá nhân của bạn lên GitHub.

---

## ❓ XỬ LÝ LỖI THƯỜNG GẶP (TROUBLESHOOTING)

| Lỗi Gặp Phải | Nguyên Nhân | Cách Khắc Phục |
| :--- | :--- | :--- |
| `THIẾU 'xs=': Cookie bị thiếu...` | Copy thiếu trường dữ liệu trong Cookie | Lấy lại Cookie bằng tiện ích *Cookie-Editor* và đảm bảo copy đầy đủ. |
| `FB FAILED` | Nick bị hạn chế thao tác, bị checkpoint hoặc bài viết bị xóa | Kiểm tra nick trên trình duyệt, tăng thời gian delay hoặc đổi nick khác. |
| `LỖI NHẬN XU / Đợi 5s` | Gửi yêu cầu nhận xu quá nhanh | Tool đã tích hợp chờ 5s. Nếu vẫn lỗi, tăng thời gian Delay chung lên 20-30s. |
| `Hết job trên web` | Trên hệ thống TTC tạm thời chưa có người mua tương tác | Chờ một vài phút để hệ thống cập nhật thêm nhiệm vụ mới. |

---

## ⚠️ TUYÊN BỐ MIỄN TRỪ TRÁCH NHIỆM (DISCLAIMER)

- Phần mềm được phát triển phục vụ mục đích **học tập, nghiên cứu kỹ thuật tự động hóa mạng và kiểm thử giao thức**.
- Tác giả **không chịu bất kỳ trách nhiệm** nào đối với việc sử dụng công cụ vào mục đích spam hoặc các hoạt động vi phạm chính sách của bên thứ ba.
- Người dùng tự chịu mọi trách nhiệm liên quan đến tài khoản và cách thức sử dụng phần mềm.

---

## 👤 TÁC GIẢ & BẢN QUYỀN

- **Tác giả:** [khoiYi](https://github.com/khoist2001)
- **Phiên bản:** `v2.0 - VIP PREMIUM`
- **Mã nguồn:** [https://github.com/khoist2001/tool_ttc.git](https://github.com/khoist2001/tool_ttc.git)
- **Copyright:** © 2026 khoiYi. All Rights Reserved.
