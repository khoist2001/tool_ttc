# -*- coding: utf-8 -*-
"""
TOOL TƯƠNG TÁC CHÉO (TTC) FACEBOOK - BẢN QUYỀN CHÍNH THỨC KHOIYI
Bản quyền thuộc về khoiYi - VIP PREMIUM
Tương thích hoàn toàn với Python 3.14+
"""

import os
import sys
import time
import re
import json
import base64
import uuid
import random
import html
import threading
import atexit
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import requests

if os.name == 'nt':
    import msvcrt
else:
    msvcrt = None
    try:
        import select
        import termios
        import tty
    except Exception:
        select = termios = tty = None

# Bật ANSI Color trên Windows
if os.name == 'nt':
    os.system('color')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# ==================== MÀU SẮC GIAO DIỆN ====================
class Colors:
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    DO      = '\033[91m'   # Đỏ
    LUC     = '\033[92m'   # Xanh lá
    VANG    = '\033[93m'   # Vàng
    XANH    = '\033[94m'   # Xanh dương
    TIM     = '\033[95m'   # Tím
    THANH   = '\033[96m'   # Xanh lục / Cyan
    TRANG   = '\033[97m'   # Trắng

DO = Colors.DO
LUC = Colors.LUC
VANG = Colors.VANG
XANH = Colors.XANH
TIM = Colors.TIM
TRANG = Colors.TRANG
THANH = Colors.THANH
RESET = Colors.RESET
BOLD = Colors.BOLD

thanhngang = f"{THANH}------------------------------------------------------------{RESET}"
table_line = f"{THANH}{'─' * 106}{RESET}"
SPINNER_FRAMES = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")

def _restore_cursor():
    try:
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()
    except Exception:
        pass

atexit.register(_restore_cursor)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    clear_screen()
    print(f"""{THANH}{BOLD}
   ██╗  ██╗██╗  ██╗ ██████╗ ██╗██╗   ██╗██╗
   ██║ ██╔╝██║  ██║██╔═══██╗██║╚██╗ ██╔╝██║
   █████╔╝ ███████║██║   ██║██║ ╚████╔╝ ██║
   ██╔═██╗ ██╔══██║██║   ██║██║  ╚██╔╝  ██║
   ██║  ██╗██║  ██║╚██████╔╝██║   ██║   ██║
   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝   ╚═╝   ╚═╝
             TOOL TƯƠNG TÁC CHÉO FACEBOOK V2
             Bản Quyền Chính Thức: khoiYi
{thanhngang}
  {VANG}[*] Tác giả:     {LUC}khoiYi{RESET}
  {VANG}[*] Bản quyền:   {LUC}Bản quyền thuộc về khoiYi - VIP PREMIUM{RESET}
  {VANG}[*] Phiên bản:   {THANH}Python {sys.version.split()[0]} Full Compatibility{RESET}
{thanhngang}""")

def _map_hotkey(ch):
    if not ch:
        return None
    c = ch.lower()
    if c == 'm':
        return 'switch_jobs'
    if c == 'p':
        return 'menu'
    if c == 'q':
        return 'quit'
    return None

def poll_hotkey():
    """Kiểm tra phím nóng không chặn (non-blocking): M=Đổi NV, P=Menu, Q=Thoát."""
    if os.name == 'nt' and msvcrt is not None:
        action = None
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                # Bỏ qua mã phím đặc biệt (mũi tên, F1-F12...)
                if msvcrt.kbhit():
                    msvcrt.getwch()
                continue
            mapped = _map_hotkey(ch)
            if mapped:
                action = mapped
        return action
    return None

def _hotkey_badge(action):
    if action == 'switch_jobs':
        return f" {VANG}[Sẽ đổi NV]{RESET}"
    if action == 'menu':
        return f" {VANG}[Sẽ mở Menu]{RESET}"
    if action == 'quit':
        return f" {DO}[Sẽ thoát]{RESET}"
    return ""

class LiveSpinner:
    """Trạng thái động xoay mượt trên 1 dòng khi gửi request (dùng ANSI \\033[2K chống giật/xuống dòng)."""
    def __init__(self, text, track_hotkey=True, clear_on_exit=True):
        self.text = text
        self.track_hotkey = track_hotkey
        self.clear_on_exit = clear_on_exit
        self._stop_event = threading.Event()
        self._thread = None
        self.pending_action = None

    def update(self, new_text):
        self.text = new_text

    def _run(self):
        idx = 0
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()
        while not self._stop_event.is_set():
            if self.track_hotkey and os.name == 'nt':
                act = poll_hotkey()
                if act:
                    self.pending_action = act
            frame = SPINNER_FRAMES[idx % len(SPINNER_FRAMES)]
            idx += 1
            badge = _hotkey_badge(self.pending_action)
            sys.stdout.write(f"\r\033[2K{THANH}{frame}{RESET} {TRANG}{self.text}{RESET}{badge}")
            sys.stdout.flush()
            self._stop_event.wait(0.08)

    def __enter__(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=0.5)
        if self.clear_on_exit or exc_type is not None:
            sys.stdout.write("\r\033[2K\033[?25h")
        else:
            sys.stdout.write("\033[?25h")
        sys.stdout.flush()

def Delay(seconds, label="Chờ lượt tiếp theo", allow_interrupt=True, clear_on_done=True):
    """Thanh tiến trình đếm ngược mượt ~12.5 FPS, dùng ANSI \\033[2K chống giật, hỗ trợ phím nóng tức thì."""
    if seconds <= 0:
        return poll_hotkey()

    action = None
    total = float(seconds)
    start_time = time.monotonic()
    end_time = start_time + total
    posix_fd = None
    old_settings = None
    bar_width = 16

    if os.name != 'nt' and select is not None and termios is not None and tty is not None:
        try:
            if sys.stdin.isatty():
                posix_fd = sys.stdin.fileno()
                old_settings = termios.tcgetattr(posix_fd)
                tty.setcbreak(posix_fd)
        except Exception:
            posix_fd = None
            old_settings = None

    frame_idx = 0
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()
    try:
        while True:
            now = time.monotonic()
            rem_float = end_time - now
            if rem_float <= 0:
                break

            progress = min(1.0, max(0.0, (now - start_time) / total))
            filled = int(progress * bar_width)
            bar = f"{LUC}{'━' * filled}{TIM}{'─' * (bar_width - filled)}{RESET}"
            frame = SPINNER_FRAMES[frame_idx % len(SPINNER_FRAMES)]
            frame_idx += 1

            if allow_interrupt:
                hint = f"{TRANG}| {THANH}[M]{TRANG} Đổi NV {THANH}[P]{TRANG} Menu {THANH}[Q]{TRANG} Thoát{RESET}"
            else:
                hint = _hotkey_badge(action) or f"{TRANG}| {TIM}Đang chờ nhận xu...{RESET}"

            sys.stdout.write(
                f"\r\033[2K{THANH}{frame}{RESET} {VANG}{label} {TRANG}[{bar}{TRANG}] {DO}{rem_float:4.1f}s {hint}"
            )
            sys.stdout.flush()

            step = min(0.08, max(0.01, rem_float))
            if os.name == 'nt':
                hk = poll_hotkey()
                if hk:
                    action = hk
                    if allow_interrupt:
                        break
                time.sleep(step)
            elif posix_fd is not None:
                rlist, _, _ = select.select([sys.stdin], [], [], step)
                if rlist:
                    ch = sys.stdin.read(1)
                    hk = _map_hotkey(ch)
                    if hk:
                        action = hk
                        if allow_interrupt:
                            break
            else:
                time.sleep(step)
    finally:
        if posix_fd is not None and old_settings is not None:
            try:
                termios.tcsetattr(posix_fd, termios.TCSADRAIN, old_settings)
            except Exception:
                pass
        if clear_on_done or action is not None:
            sys.stdout.write("\r\033[2K\033[?25h")
        else:
            sys.stdout.write("\033[?25h")
        sys.stdout.flush()

    return action

# ==================== PROXY HANDLING ====================
def format_proxy(proxy_str):
    if not proxy_str:
        return None
    proxy_str = proxy_str.strip()
    if proxy_str.startswith("http://") or proxy_str.startswith("https://") or proxy_str.startswith("socks5://"):
        return {"http": proxy_str, "https": proxy_str}
    parts = proxy_str.split(":")
    if len(parts) == 2:
        ip, port = parts
        formatted = f"http://{ip}:{port}"
        return {"http": formatted, "https": formatted}
    elif len(parts) == 4:
        ip, port, user, pwd = parts
        formatted = f"http://{user}:{pwd}@{ip}:{port}"
        return {"http": formatted, "https": formatted}
    return None

def check_proxy(proxies):
    if not proxies:
        return True, "No Proxy"
    try:
        res = requests.get("https://api.ipify.org?format=json", proxies=proxies, timeout=7)
        if res.status_code == 200:
            return True, res.json().get("ip", "Live")
    except Exception:
        pass
    return False, "Dead"

def load_proxies(file_path):
    if not os.path.exists(file_path):
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

def filter_live_proxies(raw_proxies, max_workers=10):
    """Kiểm tra song song danh sách proxy, chỉ giữ lại các proxy còn sống."""
    if not raw_proxies:
        return [], 0

    def _test_one(prx_str):
        formatted = format_proxy(prx_str)
        if not formatted:
            return prx_str, False, "Invalid"
        ok, ip = check_proxy(formatted)
        return prx_str, ok, ip

    live = []
    dead = 0
    workers = min(max_workers, len(raw_proxies))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for prx_str, ok, _ip in ex.map(_test_one, raw_proxies):
            if ok:
                live.append(prx_str)
            else:
                dead += 1
    return live, dead

def clean_comment_text(raw_msg):
    if not raw_msg:
        return "Tương tác nhé"
    msg = raw_msg
    if isinstance(msg, list) and len(msg) > 0:
        msg = random.choice(msg)
    msg = str(msg).strip()
    try:
        if (msg.startswith('[') and msg.endswith(']')) or (msg.startswith('{') and msg.endswith('}')):
            parsed = json.loads(msg)
            if isinstance(parsed, list) and len(parsed) > 0:
                msg = random.choice(parsed)
            elif isinstance(parsed, dict):
                msg = list(parsed.values())[0]
            elif isinstance(parsed, str):
                msg = parsed
    except Exception:
        pass

    if isinstance(msg, str):
        msg = msg.strip()
        if msg.startswith('[') and msg.endswith(']'):
            msg = msg[1:-1].strip()
        if (msg.startswith('"') and msg.endswith('"')) or (msg.startswith("'") and msg.endswith("'")):
            msg = msg[1:-1].strip()
        if '\\u' in msg:
            try:
                msg = msg.encode('utf-8').decode('unicode_escape')
            except Exception:
                pass

    return msg.strip() if msg.strip() else "Tương tác nhé"

# ==================== FACEBOOK AUTOMATION ====================
class Facebook:
    def __init__(self, cookie, proxy=None):
        # Làm sạch cookie, bỏ khoảng trắng và xuống dòng thừa
        self.cookie = "".join(cookie.split())
        self.proxies = format_proxy(proxy) if proxy else None
        self.session = requests.Session()
        if self.proxies:
            self.session.proxies = self.proxies

        self.headers = {
            'authority': 'www.facebook.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'accept-language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
            'cache-control': 'max-age=0',
            'cookie': self.cookie,
            'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

        self.user_id = self._extract_user_id()
        self.name = self.user_id
        self.fb_dtsg = ""
        self.jazoest = ""
        self.lsd = ""
        self.client_rev = "1060541790"
        self.haste_session = ""
        self.is_live = False
        self.is_checkpoint = False
        self.checkpoint_reason = ""
        self.last_error = ""
        self._doc_ids = {
            "CometUFIFeedbackReactMutation": "29394295053516066",
            "CometUserFollowMutation": "30118470977749795",
            "useCometUFICreateCommentMutation": "40023273857271114",
            "ComposerStoryCreateMutation": "40910295371951710",
            "GroupCometJoinForumMutation": "29431309663147825",
        }
        self._group_join_doc_id = self._doc_ids["GroupCometJoinForumMutation"]
        self._get_tokens()

    def _extract_user_id(self):
        match = re.search(r'c_user=(\d+)', self.cookie)
        return match.group(1) if match else ""

    def _mark_checkpoint(self, reason):
        self.is_checkpoint = True
        self.is_live = False
        self.checkpoint_reason = str(reason or "Checkpoint / hết phiên đăng nhập").strip()
        if not self.last_error:
            self.last_error = self.checkpoint_reason

    def _check_response_checkpoint(self, res, r_json=None):
        """Phát hiện nick bị checkpoint / hết phiên từ URL chuyển hướng hoặc lỗi GraphQL."""
        url_lower = str(getattr(res, "url", "") or "").lower()
        if "checkpoint" in url_lower:
            self._mark_checkpoint("Bị chuyển hướng tới trang Checkpoint")
            return True
        if "/login" in url_lower or "login.php" in url_lower:
            self._mark_checkpoint("Cookie đã hết hạn (chuyển hướng đăng nhập)")
            return True

        if isinstance(r_json, dict):
            # Trường hợp Facebook trả lỗi top-level error (ví dụ 1357001: chưa đăng nhập)
            top_err = r_json.get("error")
            if isinstance(top_err, int) and top_err in (190, 1357001, 1357045, 1357053):
                summary = str(r_json.get("errorSummary") or r_json.get("errorDescription") or f"Mã lỗi phiên {top_err}")
                self._mark_checkpoint(summary)
                return True

            errors = r_json.get("errors")
            if isinstance(errors, list) and errors:
                err0 = errors[0] if isinstance(errors[0], dict) else {}
                code = err0.get("code")
                combined = f"{err0.get('summary', '')} {err0.get('description', '')} {err0.get('message', '')}".lower()
                if err0.get("requires_reauth") is True or code in (190, 1357001, 1357045, 1357053):
                    reason = str(err0.get("summary") or err0.get("description") or f"Phiên đăng nhập không hợp lệ (code {code})")
                    self._mark_checkpoint(reason)
                    return True
                if any(k in combined for k in ("checkpoint", "đăng nhập lại", "not logged in", "account has been disabled", "vô hiệu hóa", "bị khóa")):
                    reason = str(err0.get("summary") or err0.get("description") or "Tài khoản bị khóa / Checkpoint")
                    self._mark_checkpoint(reason)
                    return True
        return False

    def _parse_graphql_response(self, res):
        """
        Phân tích phản hồi GraphQL chuẩn Facebook (hỗ trợ prefix 'for (;;);' và NDJSON nhiều dòng).
        Trả về: (r_json, is_stale_doc_id)
        """
        if res is None:
            self.last_error = "Không nhận được phản hồi từ Facebook"
            return None, False

        if self._check_response_checkpoint(res):
            return None, False

        if res.status_code != 200:
            self.last_error = f"HTTP {res.status_code}"
            return None, False

        text = (res.text or "").strip()
        if not text:
            self.last_error = "Phản hồi rỗng từ Facebook"
            return None, False

        clean_text = text[9:].lstrip() if text.startswith("for (;;);") else text
        first_line = clean_text.splitlines()[0] if clean_text else ""
        try:
            r_json = json.loads(first_line)
        except Exception:
            if "checkpoint" in text.lower():
                self._mark_checkpoint("Phát hiện Checkpoint trong phản hồi")
            else:
                self.last_error = "Phản hồi GraphQL không hợp lệ"
            return None, False

        if self._check_response_checkpoint(res, r_json):
            return r_json, False

        is_stale_doc = False
        if isinstance(r_json, dict) and r_json.get("errors"):
            errors = r_json["errors"]
            err0 = errors[0] if isinstance(errors, list) and errors and isinstance(errors[0], dict) else {}
            summary = str(err0.get("summary") or "").strip()
            desc = str(err0.get("description") or err0.get("message") or "").strip()
            self.last_error = f"{summary} - {desc}".strip(" -") or "Lỗi GraphQL không xác định"
            msg_lower = f"{err0.get('message', '')} {err0.get('code', '')}".lower()
            if any(k in msg_lower for k in ("query", "doc_id", "persisted", "not found", "1675012")):
                is_stale_doc = True
        elif isinstance(r_json, dict) and r_json.get("data"):
            self.last_error = ""
        return r_json, is_stale_doc

    def _refresh_doc_id(self, mutation_name, page_url="https://www.facebook.com/"):
        """Tự động quét doc_id mới nhất của mutation qua bootloader-endpoint hoặc trang Facebook."""
        op_pat = re.escape(mutation_name) + r'_facebookRelayOperation[^;]{0,200}?exports="(\d+)"'

        def _save_doc(new_id):
            self._doc_ids[mutation_name] = new_id
            if mutation_name == "GroupCometJoinForumMutation":
                self._group_join_doc_id = new_id
            return new_id

        # 0. Cách nhanh nhất: gọi trực tiếp bootloader-endpoint của Facebook cho module mutation
        try:
            if not self.haste_session:
                r_home = self.session.get("https://www.facebook.com/", headers=self.headers, timeout=15)
                if not self._check_response_checkpoint(r_home):
                    hs_m = re.search(r'"haste_session":"([^"]+)"', r_home.text)
                    if hs_m:
                        self.haste_session = hs_m.group(1)
                    rev_m = re.search(r'"client_revision":(\d+)', r_home.text)
                    if rev_m:
                        self.client_rev = rev_m.group(1)

            if self.haste_session:
                bl_url = (
                    f"https://www.facebook.com/ajax/bootloader-endpoint/"
                    f"?modules={mutation_name}&__a=1&__hs={self.haste_session}"
                    f"&__rev={self.client_rev}&__user={self.user_id}"
                )
                rb = self.session.get(bl_url, headers=self.headers, timeout=15)
                if rb.status_code == 200:
                    bl_urls = list(dict.fromkeys(
                        u.replace('\\/', '/')
                        for u in re.findall(r'https:\\?/\\?/static\.xx\.fbcdn\.net\\?/rsrc\.php\\?/[^"]+\.js[^"]*', rb.text)
                    ))
                    for js_url in bl_urls:
                        try:
                            jr = self.session.get(js_url, timeout=10)
                            dm = re.search(op_pat, jr.text)
                            if dm:
                                return _save_doc(dm.group(1))
                        except Exception:
                            continue
        except Exception:
            pass

        # 1. Dự phòng: quét trực tiếp từ trang đích
        try:
            res = self.session.get(page_url, headers=self.headers, timeout=15)
            if self._check_response_checkpoint(res):
                return None

            inline_m = re.search(op_pat, res.text)
            if inline_m:
                return _save_doc(inline_m.group(1))

            keys = []
            for m in re.finditer(
                r'"rds":\{"m":\[[^\]]*"' + re.escape(mutation_name) + r'"[^\]]*\],"r":\[([^\]]+)\]',
                res.text
            ):
                keys.extend(re.findall(r'"([^"]+)"', m.group(1)))

            seen_urls = set()
            for k in keys:
                um = re.search(r'"' + re.escape(k) + r'":\{"type":"js","src":"([^"]+)"', res.text)
                if not um:
                    continue
                js_url = um.group(1).replace('\\/', '/')
                if js_url in seen_urls:
                    continue
                seen_urls.add(js_url)
                try:
                    jr = self.session.get(js_url, timeout=10)
                    dm = re.search(op_pat, jr.text)
                    if dm:
                        return _save_doc(dm.group(1))
                except Exception:
                    continue
        except Exception:
            pass
        return None

    def _get_tokens(self):
        # 1. Thử lấy từ m.facebook.com
        try:
            m_headers = self.headers.copy()
            m_headers['authority'] = 'm.facebook.com'
            m_headers['user-agent'] = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
            res = self.session.get("https://m.facebook.com/", headers=m_headers, timeout=15)
            if self._check_response_checkpoint(res):
                return

            # Tìm fb_dtsg
            dtsg_m = re.findall(r'\["DTSGInitialData",\[\],{"token":"([^"]+)"}', res.text)
            if dtsg_m:
                self.fb_dtsg = dtsg_m[0]
            else:
                dtsg_m2 = re.findall(r'"token":"(AQ[^"]+)"', res.text)
                if dtsg_m2:
                    self.fb_dtsg = dtsg_m2[0]
                else:
                    dtsg_m3 = re.findall(r'name="fb_dtsg" value="([^"]+)"', res.text)
                    if dtsg_m3:
                        self.fb_dtsg = dtsg_m3[0]

            # Tìm jazoest
            jazoest_m = re.findall(r'name="jazoest" value="([^"]+)"', res.text)
            if jazoest_m:
                self.jazoest = jazoest_m[0]
            elif self.fb_dtsg:
                self.jazoest = "2" + str(sum(ord(c) for c in self.fb_dtsg))

            # Tìm lsd & client_revision
            lsd_m = re.findall(r'\["LSD",\[\],{"token":"([^"]+)"}', res.text) or re.findall(r'name="lsd" value="([^"]+)"', res.text)
            if lsd_m:
                self.lsd = lsd_m[0]
            rev_m = re.search(r'"client_revision":(\d+)', res.text)
            if rev_m:
                self.client_rev = rev_m.group(1)

            if self.fb_dtsg:
                self.is_live = True
                return
        except Exception:
            pass

        # 2. Thử lấy từ www.facebook.com
        try:
            res_www = self.session.get("https://www.facebook.com/", headers=self.headers, timeout=15)
            if self._check_response_checkpoint(res_www):
                return

            dtsg_w = re.findall(r'\["DTSGInitialData",\[\],{"token":"([^"]+)"}', res_www.text)
            if dtsg_w:
                self.fb_dtsg = dtsg_w[0]
            else:
                dtsg_w2 = re.findall(r'"DTSGInitData",\[\],{"token":"([^"]+)"}', res_www.text)
                if dtsg_w2:
                    self.fb_dtsg = dtsg_w2[0]

            if self.fb_dtsg:
                self.jazoest = "2" + str(sum(ord(c) for c in self.fb_dtsg))
                self.is_live = True

            lsd_w = re.findall(r'\["LSD",\[\],{"token":"([^"]+)"}', res_www.text) or re.findall(r'name="lsd" value="([^"]+)"', res_www.text)
            if lsd_w:
                self.lsd = lsd_w[0]
            rev_w = re.search(r'"client_revision":(\d+)', res_www.text)
            if rev_w:
                self.client_rev = rev_w.group(1)
            hs_w = re.search(r'"haste_session":"([^"]+)"', res_www.text)
            if hs_w:
                self.haste_session = hs_w.group(1)
            name_m = re.search(r'"NAME":"([^"]+)"', res_www.text)
            if name_m and self.name == self.user_id:
                try:
                    self.name = json.loads(f'"{name_m.group(1)}"').strip() or self.name
                except Exception:
                    pass
        except Exception:
            pass

    def info(self):
        if self.user_id and not self.is_checkpoint:
            try:
                m_headers = self.headers.copy()
                m_headers['authority'] = 'm.facebook.com'
                m_headers['user-agent'] = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
                res = self.session.get(f"https://m.facebook.com/{self.user_id}", headers=m_headers, timeout=15)
                if not self._check_response_checkpoint(res):
                    title_m = re.findall(r'<title>(.*?)</title>', res.text)
                    if title_m and "Facebook" not in title_m[0] and "Error" not in title_m[0] and "Đăng nhập" not in title_m[0]:
                        self.name = html.unescape(title_m[0]).strip()
            except Exception:
                pass
        return {
            "id": self.user_id,
            "name": self.name,
            "is_live": self.is_live,
            "is_checkpoint": self.is_checkpoint,
            "checkpoint_reason": self.checkpoint_reason,
            "has_dtsg": bool(self.fb_dtsg),
        }

    def _find_page_feedback_id(self, post_id):
        try:
            res = self.session.get(f"https://www.facebook.com/{post_id}", headers=self.headers, timeout=10)
            if self._check_response_checkpoint(res):
                return None
            fids = (
                re.findall(r'"feedback":\{"id":"([^"]+)"', res.text)
                or re.findall(r'"feedback_id":"(ZmVlZGJhY2s6[A-Za-z0-9+/=]+)"', res.text)
                or re.findall(r'"(ZmVlZGJhY2s6[A-Za-z0-9+/=]+)"', res.text)
            )
            if fids:
                return fids[0]
        except Exception:
            pass
        return None

    def _send_reaction(self, f_id, reac_id, clean_id, doc_id):
        headers = self.headers.copy()
        headers.update({
            'content-type': 'application/x-www-form-urlencoded',
            'x-fb-friendly-name': 'CometUFIFeedbackReactMutation',
            'x-fb-lsd': self.lsd,
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/{clean_id}',
        })
        payload = {
            "av": self.user_id,
            "__user": self.user_id,
            "__a": "1",
            "fb_dtsg": self.fb_dtsg,
            "jazoest": self.jazoest,
            "lsd": self.lsd,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "CometUFIFeedbackReactMutation",
            "variables": json.dumps({
                "canUseNicknameOnComet": False,
                "input": {
                    "actor_id": self.user_id,
                    "client_mutation_id": str(uuid.uuid4()),
                    "feedback_id": f_id,
                    "feedback_reaction": reac_id,
                    "feedback_source": "OBJECT",
                    "is_tracking_encrypted": True,
                    "tracking": [],
                    "session_id": str(uuid.uuid4())
                },
                "scale": 1,
                "useDefaultActor": False,
                "__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider": False
            }),
            "server_timestamps": "true",
            "doc_id": doc_id
        }
        res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
        r_json, is_stale = self._parse_graphql_response(res)
        if self.is_checkpoint:
            return False, False
        if isinstance(r_json, dict) and r_json.get("data", {}).get("feedback_react") and not r_json.get("errors"):
            return True, False
        if r_json is None and res.status_code == 200 and "feedback_react" in (res.text or "") and '"errors"' not in (res.text or ""):
            return True, False
        return False, is_stale

    def reaction(self, post_id, reaction_type="LIKE"):
        """
        1: LIKE, 2: LOVE, 16: CARE, 4: HAHA, 3: WOW, 7: SAD, 8: ANGRY
        """
        self.last_error = ""
        if self.is_checkpoint or not self.fb_dtsg:
            self.last_error = self.checkpoint_reason or "Thiếu fb_dtsg"
            return False

        reaction_map = {
            "LIKE": 1,
            "LOVE": 2,
            "CARE": 16,
            "HAHA": 4,
            "WOW": 3,
            "SAD": 7,
            "ANGRY": 8
        }
        reac_id = reaction_map.get(reaction_type.upper(), 1)
        clean_id = str(post_id).split('_')[-1] if '_' in str(post_id) else str(post_id)

        feedback_candidates = [
            base64.b64encode(f"feedback:{clean_id}".encode("utf-8")).decode("utf-8"),
        ]
        if '_' in str(post_id):
            feedback_candidates.append(base64.b64encode(f"feedback:{post_id}".encode("utf-8")).decode("utf-8"))

        mut = "CometUFIFeedbackReactMutation"
        doc_id = self._doc_ids.get(mut, "27646120298312844")
        refreshed = False

        # 1. Thử các feedback_id đã encode
        for f_id in feedback_candidates:
            try:
                ok, is_stale = self._send_reaction(f_id, reac_id, clean_id, doc_id)
                if ok:
                    return True
                if self.is_checkpoint:
                    return False
                if is_stale and not refreshed:
                    refreshed = True
                    new_doc = self._refresh_doc_id(mut, f"https://www.facebook.com/{clean_id}") or self._refresh_doc_id(mut)
                    if new_doc and new_doc != doc_id:
                        doc_id = new_doc
                        ok_r, _ = self._send_reaction(f_id, reac_id, clean_id, doc_id)
                        if ok_r:
                            return True
                        if self.is_checkpoint:
                            return False
            except Exception as e:
                self.last_error = str(e)

        # 2. Dự phòng: Quét feedback_id trực tiếp từ bài viết trên Facebook
        page_fid = self._find_page_feedback_id(clean_id)
        if page_fid and page_fid not in feedback_candidates and not self.is_checkpoint:
            try:
                ok, is_stale = self._send_reaction(page_fid, reac_id, clean_id, doc_id)
                if ok:
                    return True
                if is_stale and not refreshed:
                    new_doc = self._refresh_doc_id(mut, f"https://www.facebook.com/{clean_id}")
                    if new_doc and new_doc != doc_id:
                        ok_r, _ = self._send_reaction(page_fid, reac_id, clean_id, new_doc)
                        if ok_r:
                            return True
            except Exception as e:
                self.last_error = str(e)

        return False

    def reactioncmt(self, cmt_id, reaction_type="LIKE"):
        return self.reaction(cmt_id, reaction_type)

    def _send_follow(self, clean_target, doc_id):
        payload = {
            "av": self.user_id,
            "__user": self.user_id,
            "fb_dtsg": self.fb_dtsg,
            "jazoest": self.jazoest,
            "lsd": getattr(self, "lsd", ""),
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "CometUserFollowMutation",
            "variables": json.dumps({
                "action_render_location": "WWW_COMET_FRIEND_MENU",
                "input": {
                    "subscribe_location": "PROFILE",
                    "subscribee_id": clean_target,
                    "actor_id": self.user_id,
                    "client_mutation_id": str(uuid.uuid4())
                },
                "scale": 1.5
            }),
            "server_timestamps": "true",
            "doc_id": doc_id
        }
        headers = self.headers.copy()
        headers.update({
            'content-type': 'application/x-www-form-urlencoded',
            'x-fb-friendly-name': 'CometUserFollowMutation',
            'x-fb-lsd': self.lsd,
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/{clean_target}',
        })
        res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
        r_json, is_stale = self._parse_graphql_response(res)
        if self.is_checkpoint:
            return False, False
        if isinstance(r_json, dict) and r_json.get("data", {}).get("actor_subscribe") and not r_json.get("errors"):
            return True, False
        if r_json is None and res.status_code == 200 and "actor_subscribe" in (res.text or "") and '"errors":' not in (res.text or ""):
            return True, False
        return False, is_stale

    def follow(self, target_id):
        self.last_error = ""
        if self.is_checkpoint or not self.fb_dtsg:
            self.last_error = self.checkpoint_reason or "Thiếu fb_dtsg"
            return False

        clean_target = str(target_id).split('_')[-1] if '_' in str(target_id) else str(target_id)
        mut = "CometUserFollowMutation"
        doc_id = self._doc_ids.get(mut, "4451435638222552")

        # Cách 1: GraphQL CometUserFollowMutation (Hỗ trợ theo dõi cả User cá nhân lẫn Page Profile Plus)
        try:
            ok, is_stale = self._send_follow(clean_target, doc_id)
            if ok:
                return True
            if self.is_checkpoint:
                return False
            if is_stale:
                new_doc = self._refresh_doc_id(mut, f"https://www.facebook.com/{clean_target}") or self._refresh_doc_id(mut)
                if new_doc and new_doc != doc_id:
                    ok_r, _ = self._send_follow(clean_target, new_doc)
                    if ok_r:
                        return True
                    if self.is_checkpoint:
                        return False
        except Exception as e:
            self.last_error = str(e)

        # Cách 2: Ajax follow profile fallback (dành cho các dạng profile đặc thù)
        if not self.is_checkpoint:
            try:
                url_ajax = "https://www.facebook.com/ajax/follow/follow_profile.php"
                data_ajax = {
                    "profile_id": clean_target,
                    "location": "1",
                    "fb_dtsg": self.fb_dtsg,
                    "jazoest": self.jazoest,
                    "__user": self.user_id,
                    "__a": "1"
                }
                headers = self.headers.copy()
                headers['x-requested-with'] = 'XMLHttpRequest'
                headers['origin'] = 'https://www.facebook.com'
                headers['referer'] = f'https://www.facebook.com/{clean_target}'
                res = self.session.post(url_ajax, data=data_ajax, headers=headers, timeout=15)
                if self._check_response_checkpoint(res):
                    return False
                if res.status_code == 200 and ('"__ar":1' in res.text and '"payload":null' not in res.text and '"error":' not in res.text):
                    return True
            except Exception as e:
                if not self.last_error:
                    self.last_error = str(e)

        return False

    def likepage(self, page_id):
        clean_page = str(page_id).split('_')[-1] if '_' in str(page_id) else str(page_id)
        return self.follow(clean_page)

    def _send_comment(self, f_id, clean_msg, clean_id, doc_id):
        headers = self.headers.copy()
        headers.update({
            'content-type': 'application/x-www-form-urlencoded',
            'x-fb-friendly-name': 'useCometUFICreateCommentMutation',
            'x-fb-lsd': self.lsd,
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/{clean_id}',
        })
        payload = {
            "av": self.user_id,
            "__user": self.user_id,
            "__a": "1",
            "fb_dtsg": self.fb_dtsg,
            "jazoest": self.jazoest,
            "lsd": self.lsd,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "useCometUFICreateCommentMutation",
            "variables": json.dumps({
                "input": {
                    "client_mutation_id": str(uuid.uuid4()),
                    "actor_id": self.user_id,
                    "feedback_id": f_id,
                    "message": {"text": clean_msg}
                }
            }),
            "doc_id": doc_id
        }
        res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
        r_json, is_stale = self._parse_graphql_response(res)
        if self.is_checkpoint:
            return False, False
        if isinstance(r_json, dict) and r_json.get("data") and not r_json.get("errors"):
            return True, False
        if r_json is None and res.status_code == 200 and ("comment_create" in (res.text or "")) and '"errors"' not in (res.text or ""):
            return True, False
        return False, is_stale

    def comment(self, post_id, message):
        self.last_error = ""
        if self.is_checkpoint or not self.fb_dtsg:
            self.last_error = self.checkpoint_reason or "Thiếu fb_dtsg"
            return False

        clean_id = str(post_id).split('_')[-1] if '_' in str(post_id) else str(post_id)
        # Làm sạch comment tránh bị định dạng ["..."] hoặc unicode escape
        clean_msg = clean_comment_text(message)

        feedback_candidates = [
            base64.b64encode(f"feedback:{clean_id}".encode("utf-8")).decode("utf-8")
        ]
        if '_' in str(post_id):
            feedback_candidates.append(base64.b64encode(f"feedback:{post_id}".encode("utf-8")).decode("utf-8"))

        mut = "useCometUFICreateCommentMutation"
        doc_id = self._doc_ids.get(mut, "40023273857271114")
        refreshed = False

        for f_id in feedback_candidates:
            try:
                ok, is_stale = self._send_comment(f_id, clean_msg, clean_id, doc_id)
                if ok:
                    return True
                if self.is_checkpoint:
                    return False
                if is_stale and not refreshed:
                    refreshed = True
                    new_doc = self._refresh_doc_id(mut, f"https://www.facebook.com/{clean_id}") or self._refresh_doc_id(mut)
                    if new_doc and new_doc != doc_id:
                        doc_id = new_doc
                        ok_r, _ = self._send_comment(f_id, clean_msg, clean_id, doc_id)
                        if ok_r:
                            return True
                        if self.is_checkpoint:
                            return False
            except Exception as e:
                self.last_error = str(e)

        # Dự phòng: Quét feedback_id trực tiếp từ bài viết trên Facebook
        page_fid = self._find_page_feedback_id(clean_id)
        if page_fid and page_fid not in feedback_candidates and not self.is_checkpoint:
            try:
                ok, is_stale = self._send_comment(page_fid, clean_msg, clean_id, doc_id)
                if ok:
                    return True
                if is_stale and not refreshed:
                    new_doc = self._refresh_doc_id(mut, f"https://www.facebook.com/{clean_id}")
                    if new_doc and new_doc != doc_id:
                        ok_r, _ = self._send_comment(page_fid, clean_msg, clean_id, new_doc)
                        if ok_r:
                            return True
            except Exception as e:
                self.last_error = str(e)

        return False

    def share(self, post_id):
        self.last_error = ""
        if self.is_checkpoint or not self.fb_dtsg:
            self.last_error = self.checkpoint_reason or "Thiếu fb_dtsg"
            return False

        session_id = str(uuid.uuid4())
        idempotence_token = f"{uuid.uuid4()}_FEED"
        share_scrape_data = f'{{"share_type":22,"share_params":[{post_id}]}}'

        variables = {
            "input": {
                "composer_entry_point": "share_modal",
                "composer_source_surface": "feed_story",
                "composer_type": "share",
                "idempotence_token": idempotence_token,
                "source": "WWW",
                "attachments": [{"link": {"share_scrape_data": share_scrape_data}}],
                "reshare_original_post": "RESHARE_ORIGINAL_POST",
                "audience": {
                    "privacy": {
                        "allow": [],
                        "base_state": "EVERYONE",
                        "deny": [],
                        "tag_expansion_state": "UNSPECIFIED"
                    }
                },
                "is_tracking_encrypted": True,
                "tracking": [],
                "message": {"ranges": [], "text": ""},
                "logging": {"composer_session_id": session_id},
                "navigation_data": {
                    "attribution_id_v2": "CometHomeRoot.react,comet.home,logo,1771589928257,152156,4748854339,,"
                },
                "event_share_metadata": {"surface": "newsfeed"},
                "actor_id": self.user_id,
                "client_mutation_id": "2"
            },
            "feedLocation": "NEWSFEED",
            "feedbackSource": 1,
            "focusCommentID": None,
            "gridMediaWidth": None,
            "groupID": None,
            "scale": 1,
            "privacySelectorRenderLocation": "COMET_STREAM",
            "checkPhotosToReelsUpsellEligibility": False,
            "referringStoryRenderLocation": None,
            "renderLocation": "homepage_stream",
            "useDefaultActor": False,
            "inviteShortLinkKey": None,
            "isFeed": True,
            "isFundraiser": False,
            "isFunFactPost": False,
            "isGroup": False,
            "isEvent": False,
            "isTimeline": False,
            "isSocialLearning": False,
            "isPageNewsFeed": False,
            "isProfileReviews": False,
            "isWorkSharedDraft": False,
            "hashtag": None,
            "canUserManageOffers": False,
            "__relay_internal__pv__CometUFIShareActionMigrationrelayprovider": True,
            "__relay_internal__pv__GHLShouldChangeSponsoredDataFieldNamerelayprovider": True,
            "__relay_internal__pv__GHLShouldChangeAdIdFieldNamerelayprovider": True,
            "__relay_internal__pv__CometUFI_dedicated_comment_routable_dialog_gkrelayprovider": False,
            "__relay_internal__pv__CometUFICommentAvatarStickerAnimatedImagerelayprovider": False,
            "__relay_internal__pv__CometUFICommentActionLinksRewriteEnabledrelayprovider": False,
            "__relay_internal__pv__IsWorkUserrelayprovider": False,
            "__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider": False,
            "__relay_internal__pv__CometUFISingleLineUFIrelayprovider": False,
            "__relay_internal__pv__TestPilotShouldIncludeDemoAdUseCaserelayprovider": False,
            "__relay_internal__pv__FBReels_deprecate_short_form_video_context_gkrelayprovider": True,
            "__relay_internal__pv__FBReels_enable_view_dubbed_audio_type_gkrelayprovider": True,
            "__relay_internal__pv__CometImmersivePhotoCanUserDisable3DMotionrelayprovider": False,
            "__relay_internal__pv__WorkCometIsEmployeeGKProviderrelayprovider": False,
            "__relay_internal__pv__IsMergQAPollsrelayprovider": False,
            "__relay_internal__pv__FBReels_enable_meta_ai_label_gkrelayprovider": True,
            "__relay_internal__pv__FBReelsMediaFooter_comet_enable_reels_ads_gkrelayprovider": True,
            "__relay_internal__pv__StoriesArmadilloReplyEnabledrelayprovider": True,
            "__relay_internal__pv__FBReelsIFUTileContent_reelsIFUPlayOnHoverrelayprovider": True,
            "__relay_internal__pv__GroupsCometGYSJFeedItemHeightrelayprovider": 206,
            "__relay_internal__pv__ShouldEnableBakedInTextStoriesrelayprovider": False,
            "__relay_internal__pv__StoriesShouldIncludeFbNotesrelayprovider": False,
            "__relay_internal__pv__groups_comet_use_glvrelayprovider": True,
            "__relay_internal__pv__GHLShouldChangeSponsoredAuctionDistanceFieldNamerelayprovider": True,
            "__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV1relayprovider": False,
            "__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV2relayprovider": True,
        }

        headers = self.headers.copy()
        headers.update({
            "content-type": "application/x-www-form-urlencoded",
            "x-fb-friendly-name": "ComposerStoryCreateMutation",
            "x-fb-lsd": self.lsd,
            "x-asbd-id": "359341",
            "origin": "https://www.facebook.com",
            "referer": "https://www.facebook.com/",
        })

        mut = "ComposerStoryCreateMutation"
        primary_doc = self._doc_ids.get(mut, "26264075519853494")
        doc_candidates = list(dict.fromkeys([primary_doc, "26264075519853494", "25890641460638978"]))
        any_stale = False

        def _try_share(d_id):
            data = {
                "av": self.user_id,
                "__user": self.user_id,
                "__a": "1",
                "dpr": "1",
                "__ccg": "EXCELLENT",
                "__rev": self.client_rev,
                "fb_dtsg": self.fb_dtsg,
                "jazoest": self.jazoest,
                "lsd": self.lsd,
                "fb_api_caller_class": "RelayModern",
                "fb_api_req_friendly_name": mut,
                "variables": json.dumps(variables),
                "server_timestamps": "true",
                "doc_id": d_id,
            }
            res = self.session.post("https://www.facebook.com/api/graphql/", headers=headers, data=data, timeout=15)
            r_json, is_stale = self._parse_graphql_response(res)
            if self.is_checkpoint:
                return False, False
            text = res.text or ""
            if isinstance(r_json, dict) and r_json.get("data") and not r_json.get("errors"):
                return True, False
            if res.status_code == 200 and '"errors"' not in text and ("story_create" in text or "legacy_story_hideable_id" in text or '"id":"Uzpf' in text):
                return True, False
            return False, is_stale

        for doc_id in doc_candidates:
            try:
                ok, is_stale = _try_share(doc_id)
                if ok:
                    return True
                if self.is_checkpoint:
                    return False
                if is_stale:
                    any_stale = True
                elif self.last_error:
                    # Lỗi nghiệp vụ từ Facebook (bị chặn share, bài không cho share...) -> dừng ngay
                    return False
            except Exception as e:
                self.last_error = str(e)

        if any_stale and not self.is_checkpoint:
            new_doc = self._refresh_doc_id(mut, "https://www.facebook.com/")
            if new_doc and new_doc not in doc_candidates:
                try:
                    ok_r, _ = _try_share(new_doc)
                    if ok_r:
                        return True
                except Exception as e:
                    self.last_error = str(e)
        return False

    def _resolve_group_id(self, group_id):
        clean_gid = str(group_id).strip().rstrip('/')
        if '/' in clean_gid:
            m = re.search(r'/groups/([^/?#]+)', clean_gid)
            if m:
                clean_gid = m.group(1)
        if '_' in clean_gid:
            clean_gid = clean_gid.split('_')[-1]
        if clean_gid.isdigit():
            return clean_gid
        try:
            res = self.session.get(f"https://www.facebook.com/groups/{clean_gid}/", headers=self.headers, timeout=15)
            m = re.search(r'"groupID"\s*:\s*"(\d+)"', res.text)
            if m:
                return m.group(1)
        except Exception:
            pass
        return clean_gid

    def _refresh_group_join_doc_id(self, group_id):
        """Tự động cập nhật doc_id mới nhất của GroupCometJoinForumMutation nếu Facebook đổi phiên bản."""
        return self._refresh_doc_id("GroupCometJoinForumMutation", f"https://www.facebook.com/groups/{group_id}/")

    def _send_group_join(self, gid, doc_id):
        variables = {
            "feedType": "DISCUSSION",
            "groupID": gid,
            "input": {
                "action_source": "GROUP_MALL",
                "group_id": gid,
                "group_share_tracking_params": {
                    "app_id": "2220391788200892",
                    "expgroup_id": None,
                    "medium": None,
                    "source": None
                },
                "actor_id": self.user_id,
                "client_mutation_id": str(uuid.uuid4())
            },
            "inviteShortLinkKey": None,
            "isChainingRecommendationUnit": False,
            "renderLocation": "group_mall",
            "scale": 1,
            "source": "GROUP_MALL",
            "__relay_internal__pv__groups_comet_use_glvrelayprovider": True,
            "__relay_internal__pv__GroupsCometGYSJUnifiedUnitCardImageHeightrelayprovider": 132,
            "__relay_internal__pv__GroupsCometGroupChatLazyLoadLastMessageSnippetrelayprovider": False
        }
        payload = {
            "av": self.user_id,
            "__user": self.user_id,
            "__a": "1",
            "fb_dtsg": self.fb_dtsg,
            "jazoest": self.jazoest,
            "lsd": self.lsd,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "GroupCometJoinForumMutation",
            "variables": json.dumps(variables),
            "server_timestamps": "true",
            "doc_id": doc_id,
        }
        headers = self.headers.copy()
        headers.update({
            "content-type": "application/x-www-form-urlencoded",
            "x-fb-friendly-name": "GroupCometJoinForumMutation",
            "x-fb-lsd": self.lsd,
            "origin": "https://www.facebook.com",
            "referer": f"https://www.facebook.com/groups/{gid}/",
        })
        res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
        r_json, is_stale = self._parse_graphql_response(res)
        if self.is_checkpoint:
            return False
        if res.status_code != 200:
            return None

        text = res.text or ""
        # Kiểm tra chính xác trạng thái tham gia từ phản hồi GraphQL (tránh báo thành công giả)
        join_states = re.findall(r'"viewer_(?:forum_)?join_state"\s*:\s*"([^"]+)"', text)
        if any(st in ("MEMBER", "CAN_CANCEL", "REQUESTED") for st in join_states):
            return True
        if join_states and all(st in ("CAN_JOIN", "CANNOT_JOIN") for st in join_states):
            return False

        if isinstance(r_json, dict):
            if r_json.get("errors"):
                return None if is_stale else False
            if r_json.get("data", {}).get("group_request_to_join"):
                return True
        return None

    def group(self, group_id):
        self.last_error = ""
        if self.is_checkpoint or not self.fb_dtsg:
            self.last_error = self.checkpoint_reason or "Thiếu fb_dtsg"
            return False

        clean_gid = self._resolve_group_id(group_id)
        if not clean_gid:
            return False

        # Cách 1: Comet GraphQL GroupCometJoinForumMutation (chuẩn Facebook Web hiện tại)
        try:
            res = self._send_group_join(clean_gid, self._group_join_doc_id)
            if res is True:
                return True
            if res is False:
                return False

            # Nếu doc_id cũ bị lỗi/hết hạn, tự quét doc_id mới từ Facebook và thử lại 1 lần
            old_doc_id = self._group_join_doc_id
            new_doc_id = self._refresh_group_join_doc_id(clean_gid)
            if new_doc_id and new_doc_id != old_doc_id:
                res_retry = self._send_group_join(clean_gid, new_doc_id)
                if res_retry is True:
                    return True
        except Exception:
            pass

        return False


# ==================== TUONG TAC CHEO API ====================
NV_CONFIG = {
    "1": {
        "name": "LIKE VIP (BÀI VIẾT)",
        "key": "LIKE",
        "get_url": "/kiemtien/likepostvipcheo/getpost.php",
        "claim_url": "/kiemtien/likepostvipcheo/nhantien.php"
    },
    "2": {
        "name": "LIKE VIP RẺ (BÀI VIẾT)",
        "key": "LIKE_RE",
        "get_url": "/kiemtien/likepostvipre/getpost.php",
        "claim_url": "/kiemtien/likepostvipre/nhantien.php"
    },
    "3": {
        "name": "THEO DÕI (SUB)",
        "key": "SUB",
        "get_url": "/kiemtien/subcheo/getpost.php",
        "claim_url": "/kiemtien/subcheo/nhantien.php"
    },
    "4": {
        "name": "CẢM XÚC VIP (REACTION)",
        "key": "CX",
        "get_url": "/kiemtien/camxucvipcheo/getpost.php",
        "claim_url": "/kiemtien/camxucvipcheo/nhantien.php"
    },
    "5": {
        "name": "CẢM XÚC VIP RẺ",
        "key": "CX_RE",
        "get_url": "/kiemtien/camxucvipre/getpost.php",
        "claim_url": "/kiemtien/camxucvipre/nhantien.php"
    },
    "6": {
        "name": "BÌNH LUẬN (COMMENT)",
        "key": "CMT",
        "get_url": "/kiemtien/cmtcheo/getpost.php",
        "claim_url": "/kiemtien/cmtcheo/nhantien.php"
    },
    "7": {
        "name": "CHIA SẺ (SHARE)",
        "key": "SHARE",
        "get_url": "/kiemtien/sharecheo/getpost.php",
        "claim_url": "/kiemtien/sharecheo/nhantien.php"
    },
    "8": {
        "name": "LIKE FANPAGE (PAGE)",
        "key": "PAGE",
        "get_url": "/kiemtien/likepagecheo/getpost.php",
        "claim_url": "/kiemtien/likepagecheo/nhantien.php"
    },
    "9": {
        "name": "CẢM XÚC BÌNH LUẬN",
        "key": "CX_CMT",
        "get_url": "/kiemtien/camxuccheobinhluan/getpost.php",
        "claim_url": "/kiemtien/camxuccheobinhluan/nhantien.php"
    },
    "10": {
        "name": "THAM GIA NHÓM (GROUP)",
        "key": "GROUP",
        "get_url": "/kiemtien/thamgianhomcheo/getpost.php",
        "claim_url": "/kiemtien/thamgianhomcheo/nhantien.php"
    }
}

class TuongTacCheo:
    BASE_URL = "https://tuongtaccheo.com"

    def __init__(self, token_or_cookie):
        self.ss = requests.Session()
        self.ss.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': f'{self.BASE_URL}/kiemtien/'
        })
        self.token = token_or_cookie.strip()
        self.is_cookie_auth = "PHPSESSID=" in self.token
        if self.is_cookie_auth:
            self.ss.headers['Cookie'] = self.token
        self.user = ""
        self.current_xu = 0
        self.is_logged_in = False
        self.endpoint_cooldowns = {}

    @staticmethod
    def _parse_xu(val):
        digits = re.sub(r'[^\d-]', '', str(val))
        return int(digits) if digits and digits != '-' else 0

    def login(self):
        """Đăng nhập TTC chuẩn bằng POST /logintoken.php với access_token (hoặc kiểm tra PHPSESSID nếu dùng cookie)."""
        if self.is_cookie_auth:
            return self._fetch_home_info()

        try:
            # Xóa Cookie header thủ công nếu có để Session tự lưu PHPSESSID từ logintoken.php
            self.ss.headers.pop('Cookie', None)
            self.ss.cookies.clear()
            res = self.ss.post(
                f"{self.BASE_URL}/logintoken.php",
                data={"access_token": self.token},
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Origin": self.BASE_URL,
                    "Referer": f"{self.BASE_URL}/"
                },
                timeout=15
            )
            try:
                res_json = res.json()
            except Exception:
                return {"status": "error", "msg": f"Phản hồi không hợp lệ từ TTC (HTTP {res.status_code})"}

            if isinstance(res_json, dict) and res_json.get("status") == "success":
                data = res_json.get("data") or {}
                user = str(data.get("user") or "").strip()
                clean_xu = self._parse_xu(data.get("sodu", 0))
                if not user:
                    return {"status": "error", "msg": "Không lấy được tên tài khoản từ TTC"}
                self.user = user
                self.current_xu = clean_xu
                self.is_logged_in = True
                return {"status": "success", "user": self.user, "xu": str(self.current_xu)}

            err_msg = res_json.get("mess") or res_json.get("error") or "Sai Access_token hoặc đăng nhập thất bại"
            self.is_logged_in = False
            return {"status": "error", "msg": str(err_msg)}
        except Exception as e:
            self.is_logged_in = False
            return {"status": "error", "msg": str(e)}

    def _fetch_home_info(self):
        try:
            res = self.ss.get(f"{self.BASE_URL}/home.php", timeout=15)
            xu_match = re.findall(r'id="soduchinh"[^>]*>([^<]+)<', res.text)
            if not xu_match:
                self.is_logged_in = False
                return {"status": "error", "msg": "Phiên đăng nhập đã hết hạn hoặc Cookie/Token không hợp lệ"}

            user_match = (
                re.findall(r'var\s+username\s*=\s*["\']([^"\']+)["\']', res.text)
                or re.findall(r'Chào mừng\s*<i>([^<]+)</i>', res.text)
                or re.findall(r'class="username"[^>]*>([^<]+)<', res.text)
            )
            user = user_match[0].strip() if user_match else (self.user or "User")
            clean_xu = self._parse_xu(xu_match[0])
            self.user = user
            self.current_xu = clean_xu
            self.is_logged_in = True
            return {"status": "success", "user": self.user, "xu": str(self.current_xu)}
        except Exception as e:
            return {"status": "error", "msg": str(e)}

    def info(self):
        if not self.is_logged_in:
            return self.login()

        home_info = self._fetch_home_info()
        if home_info.get("status") == "success":
            return home_info

        # Tự động đăng nhập lại bằng access_token nếu phiên PHPSESSID bị hết hạn
        if not self.is_cookie_auth:
            return self.login()
        return home_info

    def cauhinh(self, fb_id):
        try:
            url = f"{self.BASE_URL}/cauhinh/datnick.php"
            data = {"iddat[]": str(fb_id), "loai": "fb"}
            res = self.ss.post(
                url,
                data=data,
                headers={"Referer": f"{self.BASE_URL}/cauhinh/facebook.php"},
                timeout=15
            )
            return res.text.strip()
        except Exception:
            return ""

    def getjob(self, endpoint):
        """Lấy danh sách job. Trạng thái lưu ở self.last_job_status: ok / empty / countdown / error."""
        self.last_job_status = "empty"
        self.last_job_msg = ""
        now = time.time()
        next_ok = self.endpoint_cooldowns.get(endpoint, 0)
        if now < next_ok:
            self.last_job_status = "countdown"
            self.last_job_msg = f"Chờ {int(next_ok - now)}s"
            return []

        try:
            res = self.ss.get(
                f"{self.BASE_URL}{endpoint}",
                headers={"Referer": f"{self.BASE_URL}/kiemtien/"},
                timeout=15
            )
            data = res.json()
            if isinstance(data, list):
                self.last_job_status = "ok" if data else "empty"
                return data
            if isinstance(data, dict):
                countdown = data.get("countdown")
                err = str(data.get("error") or "")
                self.last_job_msg = err
                if countdown:
                    self.last_job_status = "countdown"
                    try:
                        # Lưu thời gian chờ tránh spam endpoint bị văng tài khoản
                        self.endpoint_cooldowns[endpoint] = time.time() + min(int(countdown), 300)
                    except Exception:
                        pass
                elif err:
                    self.last_job_status = "empty" if "hết job" in err.lower() else "error"
                    # Endpoint báo lỗi: tạm nghỉ 30s tránh gọi liên tục
                    self.endpoint_cooldowns[endpoint] = time.time() + 30
                # Nếu mất phiên đăng nhập và dùng access_token thì tự đăng nhập lại
                if not self.is_cookie_auth and any(k in err.lower() for k in ["đăng nhập", "login", "token"]):
                    self.login()
            return []
        except Exception as e:
            self.last_job_status = "error"
            self.last_job_msg = str(e)
            return []

    def nhanxu(self, endpoint, post_id, loaicx=None):
        try:
            data = {"id": post_id}
            if loaicx:
                data["loaicx"] = str(loaicx).upper()
            res = self.ss.post(
                f"{self.BASE_URL}{endpoint}",
                data=data,
                headers={"Referer": f"{self.BASE_URL}/kiemtien/"},
                timeout=15
            )

            try:
                res_data = res.json()
            except Exception:
                res_data = {}

            # 1. Báo lỗi từ phía TTC
            if isinstance(res_data, dict):
                err = res_data.get("error") or res_data.get("error2")
                if err:
                    return {
                        "success": False,
                        "error": str(err),
                        "xu_them": 0,
                        "xu_tong": self.current_xu,
                        "raw": res.text
                    }

                # 2. Báo thành công từ phía TTC (có trường mess)
                mess = res_data.get("mess")
                if mess:
                    xu_truoc = self.current_xu
                    xu_them = 0
                    # Ưu tiên lấy số xu cộng trực tiếp từ thông báo TTC (ví dụ: "Thành công, bạn được cộng 700 xu")
                    xu_from_mess = re.findall(r'cộng\s+([0-9.,]+)\s*xu', str(mess), re.IGNORECASE)
                    if xu_from_mess:
                        try:
                            xu_them = int(xu_from_mess[0].replace(",", "").replace(".", "").strip())
                        except Exception:
                            pass
                    
                    if xu_them <= 0 and xu_truoc > 0:
                        info_now = self.info()
                        if info_now.get("status") == "success":
                            xu_sau = int(str(info_now.get("xu", "0")).replace(",", "").replace(".", ""))
                            xu_them = xu_sau - xu_truoc

                    if xu_them <= 0:
                        sotien_val = res_data.get("sotien")
                        if sotien_val:
                            try:
                                xu_them = int(str(sotien_val).replace("+", "").replace(",", "").strip())
                            except Exception:
                                xu_them = 500
                        else:
                            xu_them = 500

                    if self.current_xu > 0:
                        self.current_xu += xu_them
                    else:
                        info_now = self.info()
                        if info_now.get("status") == "success":
                            self.current_xu = int(str(info_now.get("xu", "0")).replace(",", "").replace(".", ""))
                        else:
                            self.current_xu = xu_them

                    return {
                        "success": True,
                        "xu_them": xu_them,
                        "xu_tong": self.current_xu,
                        "mess": str(mess)
                    }

            # 3. Fallback kiểm tra xem số dư có tăng không
            xu_truoc = self.current_xu
            info_after = self.info()
            if info_after.get("status") == "success":
                xu_sau = int(str(info_after.get("xu", "0")).replace(",", "").replace(".", ""))
                xu_them = xu_sau - xu_truoc
                self.current_xu = xu_sau
                if xu_them > 0:
                    return {
                        "success": True,
                        "xu_them": xu_them,
                        "xu_tong": self.current_xu
                    }

            return {
                "success": False,
                "error": "TTC không cộng xu (chưa tương tác hoặc lỗi)",
                "xu_them": 0,
                "xu_tong": self.current_xu
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "xu_them": 0,
                "xu_tong": self.current_xu
            }


# ==================== THỰC THI NHIỆM VỤ ====================
def extract_post_id(job):
    # Ưu tiên trường idfb (các job VIP của TTC dùng idpost dạng mã hóa và để ID Facebook thật trong idfb / link)
    idfb = str(job.get("idfb") or "").strip()
    if idfb and not idfb.startswith("http") and "facebook.com" not in idfb:
        return idfb

    raw_id = str(job.get("idpost") or job.get("id") or "").strip()
    link = str(job.get("link") or "").strip()

    # Chỉ dùng trực tiếp raw_id nếu nó là ID số Facebook thực (vd: 123456 hoặc 123_456)
    if raw_id and re.fullmatch(r'\d+(?:_\d+)?', raw_id):
        return raw_id

    target_str = link if (link and ("http" in link or "facebook.com" in link)) else raw_id
    if target_str:
        m1 = re.findall(r'story_fbid=(\d+)', target_str)
        if m1:
            return m1[0]
        m2 = re.findall(r'posts/(\d+)', target_str)
        if m2:
            return m2[0]
        m3 = re.findall(r'(?:videos|reel|photos|album)/(\d+)', target_str)
        if m3:
            return m3[0]
        m4 = re.findall(r'fbid=(\d+)', target_str)
        if m4:
            return m4[0]
        m5 = re.findall(r'[?&]id=(\d+)', target_str)
        if m5:
            return m5[0]
        m6 = re.findall(r'facebook\.com/(\d+)', target_str)
        if m6:
            return m6[0]

    return raw_id

def do_job(fb, job, job_key):
    post_id = extract_post_id(job)
    if not post_id:
        return False

    if job_key in ("LIKE", "LIKE_RE"):
        return fb.reaction(post_id, "LIKE")
    elif job_key == "SUB":
        return fb.follow(post_id)
    elif job_key in ("CX", "CX_RE"):
        loaicx = job.get("loaicx", "LIKE").upper()
        return fb.reaction(post_id, loaicx)
    elif job_key == "CMT":
        msg = job.get("nd") or job.get("msg") or "Tương tác nhé"
        return fb.comment(post_id, clean_comment_text(msg))
    elif job_key == "SHARE":
        return fb.share(post_id)
    elif job_key == "PAGE":
        return fb.likepage(post_id)
    elif job_key == "CX_CMT":
        loaicx = job.get("loaicx", "LIKE").upper()
        return fb.reactioncmt(post_id, loaicx)
    elif job_key == "GROUP":
        return fb.group(post_id)
    return False


# ==================== QUẢN LÝ TÀI KHOẢN TTC ====================
TOKEN_FILE = "tokenttcfb.json"

def load_saved_tokens():
    if os.path.exists(TOKEN_FILE):
        try:
            with open(TOKEN_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_tokens(tokens):
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(tokens, f, ensure_ascii=False, indent=2)

def input_int(prompt, default, min_val=1):
    while True:
        raw = input(prompt).strip()
        if not raw:
            return default
        if raw.isdigit() and int(raw) >= min_val:
            return int(raw)
        print(f"{DO}[!] Vui lòng nhập số nguyên >= {min_val}!{RESET}")

def choose_ttc_account():
    tokens = load_saved_tokens()
    while True:
        banner()
        print(f"{VANG}[*] QUẢN LÝ TÀI KHOẢN TUONGTACCHEO (Đăng nhập bằng Access_token):{RESET}")
        if tokens:
            for i, acc in enumerate(tokens, 1):
                tok_preview = str(acc.get('token', ''))[:25]
                print(f"  {THANH}[{i}]{RESET} Tài khoản: {LUC}{acc.get('user', 'User')}{RESET} | Xu: {VANG}{acc.get('xu', '0')}{RESET} | Token: {TRANG}{tok_preview}...{RESET}")
            print(f"  {THANH}[{len(tokens) + 1}]{RESET} {VANG}Thêm Access_token TTC mới{RESET}")
            print(f"  {THANH}[{len(tokens) + 2}]{RESET} {DO}Xóa tài khoản đã lưu{RESET}")
            print(thanhngang)
            choice = input(f"{VANG}[?] Nhập lựa chọn (1-{len(tokens) + 2}): {RESET}").strip()

            if choice.isdigit():
                c_idx = int(choice)
                if 1 <= c_idx <= len(tokens):
                    selected = tokens[c_idx - 1]
                    ttc = TuongTacCheo(selected["token"])
                    info = ttc.login()
                    if info.get("status") == "success":
                        selected["user"] = info.get("user")
                        selected["xu"] = info.get("xu")
                        save_tokens(tokens)
                        return ttc, selected
                    else:
                        print(f"{DO}[!] Đăng nhập thất bại: {info.get('msg', 'Token đã hết hạn')}{RESET}")
                        time.sleep(2)
                        continue
                elif c_idx == len(tokens) + 1:
                    new_token = input(f"\n{VANG}[?] Nhập Access_token TTC mới: {RESET}").strip()
                    if new_token:
                        ttc = TuongTacCheo(new_token)
                        info = ttc.login()
                        if info.get("status") == "success":
                            entry = {"user": info.get("user"), "token": new_token, "xu": info.get("xu")}
                            tokens.append(entry)
                            save_tokens(tokens)
                            return ttc, tokens[-1]
                        else:
                            print(f"{DO}[!] Đăng nhập thất bại: {info.get('msg', 'Vui lòng kiểm tra lại Access_token!')}{RESET}")
                            time.sleep(2)
                elif c_idx == len(tokens) + 2:
                    del_idx = input(f"{DO}[?] Nhập số thứ tự tài khoản muốn xóa (1-{len(tokens)}): {RESET}").strip()
                    if del_idx.isdigit() and 1 <= int(del_idx) <= len(tokens):
                        tokens.pop(int(del_idx) - 1)
                        save_tokens(tokens)
                        print(f"{LUC}[✓] Đã xóa thành công!{RESET}")
                        time.sleep(1)
        else:
            print(f"{TIM}[!] Chưa có tài khoản TTC nào được lưu trong máy.{RESET}")
            new_token = input(f"{VANG}[?] Nhập Access_token TuongTacCheo: {RESET}").strip()
            if not new_token:
                continue
            ttc = TuongTacCheo(new_token)
            info = ttc.login()
            if info.get("status") == "success":
                entry = {"user": info.get("user"), "token": new_token, "xu": info.get("xu")}
                save_tokens([entry])
                return ttc, entry
            else:
                print(f"{DO}[!] Đăng nhập thất bại: {info.get('msg', 'Kiểm tra lại Access_token!')}{RESET}")
                time.sleep(2)


# ==================== MENU NHIỆM VỤ & ĐIỀU KHIỂN LINH HOẠT ====================
def select_jobs(current_configs=None):
    """Chọn danh sách nhiệm vụ (hỗ trợ cả lúc khởi chạy và đổi trực tiếp khi đang chạy)."""
    active_keys = {c["key"] for c in current_configs} if current_configs else set()

    print(f"\n{thanhngang}")
    print(f"{BOLD}{VANG}DANH SÁCH NHIỆM VỤ:{RESET}")
    for k, v in NV_CONFIG.items():
        mark = f" {LUC}[Đang chạy ✓]{RESET}" if v["key"] in active_keys else ""
        print(f"  {THANH}[{k:>2}]{RESET} {v['name']}{mark}")
    print(f"  {THANH}[ALL]{RESET} Chạy tất cả các nhiệm vụ có sẵn")
    print(thanhngang)

    if current_configs:
        prompt = f"{VANG}[?] Chọn nhiệm vụ mới (VD: 1,3,5 hoặc ALL | Enter để giữ nguyên): {RESET}"
    else:
        prompt = f"{VANG}[?] Chọn nhiệm vụ (Ví dụ: 2,5 hoặc ALL): {RESET}"

    choice_nv = input(prompt).strip()
    if not choice_nv:
        if current_configs:
            print(f"{TIM}[*] Giữ nguyên danh sách nhiệm vụ hiện tại.{RESET}")
            return current_configs
        selected = [NV_CONFIG["2"], NV_CONFIG["5"]]
        print(f"{TIM}[!] Mặc định tự động chọn: Like VIP Rẻ & Cảm xúc VIP Rẻ{RESET}")
        return selected

    selected_configs = []
    if choice_nv.upper() == "ALL":
        selected_configs = list(NV_CONFIG.values())
    else:
        seen = set()
        for k in re.split(r'[,+\s]+', choice_nv):
            if k in NV_CONFIG and k not in seen:
                seen.add(k)
                selected_configs.append(NV_CONFIG[k])

    if not selected_configs:
        if current_configs:
            print(f"{DO}[!] Lựa chọn không hợp lệ, giữ nguyên nhiệm vụ cũ.{RESET}")
            return current_configs
        selected_configs = [NV_CONFIG["2"], NV_CONFIG["5"]]
        print(f"{TIM}[!] Mặc định tự động chọn: Like VIP Rẻ & Cảm xúc VIP Rẻ{RESET}")

    names_str = " + ".join([c["name"] for c in selected_configs])
    print(f"{LUC}[✓] Đã chọn nhiệm vụ: {BOLD}{names_str}{RESET}")
    return selected_configs

def print_run_header(selected_configs, delay_sec, auto_switch=None):
    names_str = " + ".join([c["key"] for c in selected_configs])
    auto_str = ""
    if auto_switch is not None:
        auto_str = f" | {THANH}Tự đổi NV: {LUC + 'BẬT' if auto_switch else DO + 'TẮT'}{RESET}"
    print(f"{LUC}[+] Đang chạy: {BOLD}{names_str}{RESET} | {VANG}Delay: {delay_sec}s{RESET}{auto_str}")
    print(f"{TIM}[*] Phím nóng khi đang chạy: {THANH}[M]{TIM} Đổi nhiệm vụ ngay  |  {THANH}[P]{TIM} / {THANH}[Ctrl+C]{TIM} Menu nhanh  |  {THANH}[Q]{TIM} Thoát{RESET}")
    print(f"{BOLD}{THANH}{'STT':^5} | {'GIỜ':^8} | {'NICK FB':^18} | {'LOẠI':^10} | {'ID BÀI/POST':^16} | {'TRẠNG THÁI':^12} | {'XU CỘNG':^10} | {'TỔNG XU':^10}{RESET}")
    print(table_line)

def live_control_menu(selected_configs, delay_sec, list_fb, fb_index):
    """Menu tạm dừng điều khiển nhanh khi đang chạy tool."""
    print(f"\n{thanhngang}")
    print(f"{BOLD}{VANG}[*] MENU ĐIỀU KHIỂN NHANH (ĐANG TẠM DỪNG):{RESET}")
    print(f"  {THANH}[1]{RESET} Đổi nhiệm vụ đang chạy ({LUC}{', '.join(c['key'] for c in selected_configs)}{RESET})")
    print(f"  {THANH}[2]{RESET} Đổi thời gian Delay (hiện tại: {VANG}{delay_sec}s{RESET})")
    print(f"  {THANH}[3]{RESET} Đổi nick Facebook đang chạy (hiện tại: {THANH}{list_fb[fb_index].name}{RESET})")
    print(f"  {THANH}[4]{RESET} Tiếp tục chạy")
    print(f"  {THANH}[0]{RESET} {DO}Thoát tool an toàn{RESET}")
    print(thanhngang)

    try:
        opt = input(f"{VANG}[?] Nhập lựa chọn (0-4, mặc định 4): {RESET}").strip() or "4"
    except KeyboardInterrupt:
        return selected_configs, delay_sec, fb_index, True, False

    if opt == "1":
        new_configs = select_jobs(selected_configs)
        return new_configs, delay_sec, fb_index, False, True
    elif opt == "2":
        new_delay = input_int(f"{VANG}[?] Nhập Delay mới (khuyên dùng >= 15s, Enter giữ {delay_sec}s): {RESET}", delay_sec, min_val=1)
        print(f"{LUC}[✓] Đã cập nhật Delay: {new_delay}s{RESET}")
        return selected_configs, new_delay, fb_index, False, True
    elif opt == "3":
        if len(list_fb) <= 1:
            print(f"{TIM}[!] Hiện chỉ có 1 nick Facebook trong danh sách.{RESET}")
            return selected_configs, delay_sec, fb_index, False, False
        print(f"\n{VANG}[*] CHỌN NICK FACEBOOK:{RESET}")
        for idx, fb_item in enumerate(list_fb, 1):
            cur_mark = f" {LUC}[Đang dùng]{RESET}" if (idx - 1) == fb_index else ""
            print(f"  {THANH}[{idx}]{RESET} {fb_item.name} (ID: {fb_item.user_id}){cur_mark}")
        pick = input(f"{VANG}[?] Chọn nick (1-{len(list_fb)}): {RESET}").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(list_fb):
            fb_index = int(pick) - 1
            print(f"{LUC}[✓] Đã chuyển sang nick: {list_fb[fb_index].name}{RESET}")
            return selected_configs, delay_sec, fb_index, False, True
        return selected_configs, delay_sec, fb_index, False, False
    elif opt == "0":
        return selected_configs, delay_sec, fb_index, True, False

    return selected_configs, delay_sec, fb_index, False, False


# ==================== CHƯƠNG TRÌNH CHÍNH ====================
def main():
    ttc, acc_ttc = choose_ttc_account()
    
    banner()
    print(f"{LUC}[✓] Đăng nhập TTC thành công: {BOLD}{acc_ttc.get('user')}{RESET} | {VANG}Số dư: {acc_ttc.get('xu')} Xu{RESET}")
    print(thanhngang)

    # 1. Quản lý Proxy (tự lọc proxy sống/chết trước khi chạy)
    use_proxy = input(f"{VANG}[?] Bạn có muốn sử dụng Proxy không? (y/n, mặc định n): {RESET}").strip().lower()
    list_proxy = []
    if use_proxy == 'y':
        proxy_file = input(f"{VANG}[?] Nhập tên file proxy (mặc định: proxy.txt): {RESET}").strip() or "proxy.txt"
        raw_proxies = load_proxies(proxy_file)
        print(f"{THANH}[*] Đã đọc {len(raw_proxies)} proxy từ {proxy_file}.{RESET}")
        if raw_proxies:
            with LiveSpinner(f"Đang kiểm tra trạng thái {len(raw_proxies)} proxy...", track_hotkey=False):
                list_proxy, dead_count = filter_live_proxies(raw_proxies)
            if list_proxy:
                print(f"{LUC}[✓] Proxy LIVE: {len(list_proxy)}/{len(raw_proxies)} (đã loại {dead_count} proxy chết){RESET}")
            else:
                print(f"{DO}[!] Tất cả {len(raw_proxies)} proxy đều không kết nối được (Dead)!{RESET}")
                cont = input(f"{VANG}[?] Tiếp tục chạy không dùng Proxy? (y/n, mặc định y): {RESET}").strip().lower()
                if cont == 'n':
                    return
    print(thanhngang)

    # 2. Quản lý danh sách Cookie Facebook (Hỗ trợ nhập tay hoặc file cookie_fb.txt)
    print(f"{VANG}[*] NHẬP COOKIE FACEBOOK:{RESET}")
    print(f"  {THANH}[1]{RESET} Nhập/dán Cookie trực tiếp")
    print(f"  {THANH}[2]{RESET} Đọc từ file {LUC}cookie_fb.txt{RESET} (Khuyên dùng để tránh lỗi đứt dòng)")
    ck_choice = input(f"{VANG}[?] Chọn (1 hoặc 2, mặc định 1): {RESET}").strip() or "1"
    
    list_cookie_raw = []
    if ck_choice == "2":
        ck_file = "cookie_fb.txt"
        if not os.path.exists(ck_file):
            with open(ck_file, "w", encoding="utf-8") as f:
                f.write("# Dán cookie Facebook vào đây, mỗi cookie 1 dòng\n")
            print(f"{VANG}[*] Đã tạo file {ck_file}. Hãy mở file và dán cookie vào, sau đó nhấn Enter!{RESET}")
            input()
        with open(ck_file, "r", encoding="utf-8") as f:
            list_cookie_raw = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        print(f"{LUC}[✓] Đã đọc {len(list_cookie_raw)} cookie từ file {ck_file}{RESET}")
    else:
        print(f"{TIM}    (Mỗi dòng 1 Cookie, nhấn ENTER ở dòng trống khi đã nhập xong){RESET}")
        stt_input = 1
        while True:
            c_in = input(f" {THANH}[{stt_input}]{RESET} Cookie FB: ").strip()
            if not c_in:
                break
            list_cookie_raw.append(c_in)
            stt_input += 1

    if not list_cookie_raw:
        print(f"{DO}[!] Bạn chưa nhập Cookie Facebook nào!{RESET}")
        return

    print(f"\n{THANH}[*] Đang kiểm tra trạng thái các Cookie Facebook...{RESET}")
    list_fb = []
    for idx, c_raw in enumerate(list_cookie_raw, 1):
        # Làm sạch cookie
        clean_cookie = "".join(c_raw.split())
        
        # Kiểm tra điều kiện tiên quyết của Facebook cookie: c_user và xs
        has_cuser = "c_user=" in clean_cookie
        has_xs = "xs=" in clean_cookie
        
        prx = list_proxy[(idx - 1) % len(list_proxy)] if list_proxy else None
        fb_obj = Facebook(clean_cookie, proxy=prx)
        info = fb_obj.info()

        if not has_xs:
            print(f"  {DO}[{idx}] THIẾU 'xs=': Cookie bị thiếu Session Secret Token! Hãy lấy đầy đủ Cookie trong F12 -> Application -> Cookies.{RESET}")
        elif info.get("is_checkpoint"):
            print(f"  {DO}[{idx}] CHECKPOINT / HẾT PHIÊN: {info.get('name')} (ID: {info.get('id')}) | {info.get('checkpoint_reason')}{RESET}")
        elif info.get("has_dtsg"):
            print(f"  {LUC}[{idx}] LIVE: {info.get('name')} (ID: {info.get('id')}) | DTSG: OK{RESET}")
            list_fb.append(fb_obj)
        elif info.get("id"):
            print(f"  {VANG}[{idx}] CẢNH BÁO: {info.get('name')} (ID: {info.get('id')}) | Không trích xuất được fb_dtsg (Có thể bị hạn chế thao tác){RESET}")
            list_fb.append(fb_obj)
        else:
            print(f"  {DO}[{idx}] CHECKPOINT HOẶC COOKIE HẾT HẠN (ID: {info.get('id')}){RESET}")

    if not list_fb:
        print(f"\n{DO}[!] Không có Cookie Facebook nào hợp lệ. Vui lòng lấy lại Cookie (nhớ copy đủ cả c_user và xs)!{RESET}")
        return

    print(thanhngang)

    # 3. Chọn nhiệm vụ
    selected_configs = select_jobs()
    print(thanhngang)

    # 4. Cấu hình Delay & Chống Block
    delay_sec = input_int(f"{VANG}[?] Nhập Delay giữa các nhiệm vụ (khuyên dùng >= 15s): {RESET}", 15, min_val=1)
    run_per_acc = input_int(f"{VANG}[?] Làm bao nhiêu nhiệm vụ thì đổi nick FB (mặc định 10): {RESET}", 10, min_val=1)
    job_break_limit = input_int(f"{VANG}[?] Lỗi bao nhiêu lần liên tiếp thì đổi nick FB (mặc định 3): {RESET}", 3, min_val=1)
    auto_in = input(f"{VANG}[?] Tự động chuyển sang nhiệm vụ khác khi hết job / bị lỗi? (y/n, mặc định y): {RESET}").strip().lower()
    auto_switch = auto_in != 'n'
    print(thanhngang)

    clear_screen()
    banner()
    print_run_header(selected_configs, delay_sec, auto_switch)

    stt_total = 0
    fb_index = 0
    jobs_done_current_acc = 0
    fail_streak = 0
    configured_fb_id = None

    # Quản lý lỗi theo từng loại nhiệm vụ: lỗi liên tiếp quá TASK_FAIL_LIMIT lần -> tạm bỏ qua TASK_COOLDOWN_SEC giây
    TASK_FAIL_LIMIT = 2
    TASK_COOLDOWN_SEC = 300
    task_fail = {}
    task_cooldown = {}

    # Bộ nhớ chống làm trùng job đã làm / đã lỗi trong phiên (giới hạn 2000 mục tránh tốn RAM)
    MAX_SEEN_JOBS = 2000
    seen_jobs = {}

    def _job_seen_keys(fb_uid, job_key, job_obj):
        pid = str(job_obj.get("idpost") or job_obj.get("id") or "").strip()
        tid = extract_post_id(job_obj) or pid
        keys = []
        if pid:
            keys.append((fb_uid, job_key, pid))
        if tid and tid != pid:
            keys.append((fb_uid, job_key, tid))
        return keys

    def is_job_seen(fb_uid, job_key, job_obj):
        return any(k in seen_jobs for k in _job_seen_keys(fb_uid, job_key, job_obj))

    def mark_job_seen(fb_uid, job_key, job_obj):
        for k in _job_seen_keys(fb_uid, job_key, job_obj):
            seen_jobs[k] = True
            if len(seen_jobs) > MAX_SEEN_JOBS:
                seen_jobs.pop(next(iter(seen_jobs)))

    def task_available(cfg):
        return time.time() >= task_cooldown.get(cfg["key"], 0)

    def handle_action(action):
        nonlocal selected_configs, delay_sec, fb_index, jobs_done_current_acc, fail_streak
        sys.stdout.write("\r\033[2K\033[?25h")
        sys.stdout.flush()
        if action == 'quit':
            print(f"\n{VANG}[*] Đã nhận lệnh thoát. Tạm biệt!{RESET}")
            return 'quit'
        if action == 'switch_jobs':
            selected_configs = select_jobs(selected_configs)
            task_fail.clear()
            task_cooldown.clear()
            print_run_header(selected_configs, delay_sec, auto_switch)
            return 'restart_loop'
        if action == 'menu':
            old_fb = fb_index
            selected_configs, delay_sec, fb_index, should_quit, changed = live_control_menu(
                selected_configs, delay_sec, list_fb, fb_index
            )
            if should_quit:
                print(f"\n{VANG}[*] Đã dừng tool an toàn. Tạm biệt!{RESET}")
                return 'quit'
            if fb_index != old_fb:
                jobs_done_current_acc = 0
                fail_streak = 0
            if changed:
                task_fail.clear()
                task_cooldown.clear()
                print_run_header(selected_configs, delay_sec, auto_switch)
                return 'restart_loop'
            print(f"{LUC}[+] Tiếp tục chạy...{RESET}")
            return 'continue'
        return None

    while True:
        try:
            if not list_fb:
                print(f"\n{DO}[!] Không còn nick Facebook nào hoạt động. Dừng tool an toàn!{RESET}")
                break
            fb_index %= len(list_fb)
            current_fb = list_fb[fb_index]
            
            # Cấu hình nick FB lên TTC khi mới bắt đầu hoặc khi đổi nick
            if configured_fb_id != current_fb.user_id:
                with LiveSpinner(f"Đang cấu hình nick TTC ({current_fb.user_id})..."):
                    cfg_res = ttc.cauhinh(current_fb.user_id)
                if cfg_res == "1":
                    configured_fb_id = current_fb.user_id
                    print(f"{LUC}[✓] Đã đặt nick cấu hình TTC: {current_fb.name} ({current_fb.user_id}){RESET}")
                else:
                    print(f"{DO}[!] Đặt nick cấu hình TTC thất bại cho ID {current_fb.user_id} (Phản hồi: {cfg_res or 'Trống'}). Hãy đảm bảo đã thêm nick FB này vào mục Cấu hình Facebook trên TTC!{RESET}")
                    configured_fb_id = current_fb.user_id

            # Danh sách ưu tiên: nhiệm vụ đã chọn (bỏ qua loại đang bị tạm khóa do lỗi)
            primary = [c for c in selected_configs if task_available(c)]
            random.shuffle(primary)
            run_list = [(c, False) for c in primary]
            # Dự phòng: các nhiệm vụ còn lại, chỉ quét khi nhiệm vụ đã chọn hết job / lỗi
            if auto_switch:
                selected_keys = {c["key"] for c in selected_configs}
                fallback = [c for c in NV_CONFIG.values() if c["key"] not in selected_keys and task_available(c)]
                random.shuffle(fallback)
                run_list += [(c, True) for c in fallback]

            found_any_job = False
            fallback_announced = False
            need_restart_loop = False
            should_exit = False

            for cfg, is_fallback in run_list:
                # Đã có job ở nhiệm vụ ưu tiên thì không cần quét sang nhiệm vụ dự phòng
                if is_fallback and found_any_job:
                    break
                if is_fallback and not fallback_announced:
                    fallback_announced = True
                    sys.stdout.write("\r\033[2K")
                    print(f"{TIM}[↻] Nhiệm vụ đã chọn đang hết job / lỗi → đang quét các nhiệm vụ khác còn job...{RESET}")

                hk = poll_hotkey()
                if hk:
                    res_act = handle_action(hk)
                    if res_act == 'quit':
                        should_exit = True
                        break
                    if res_act == 'restart_loop':
                        need_restart_loop = True
                        break

                with LiveSpinner(f"Đang tải nhiệm vụ [{cfg['key']}]...", clear_on_exit=False) as sp:
                    jobs = ttc.getjob(cfg["get_url"])
                    queued_act = sp.pending_action

                if queued_act:
                    sys.stdout.write("\r\033[2K")
                    sys.stdout.flush()
                    res_act = handle_action(queued_act)
                    if res_act == 'quit':
                        should_exit = True
                        break
                    if res_act == 'restart_loop':
                        need_restart_loop = True
                        break

                if not jobs:
                    continue

                # Lọc bỏ các job đã từng làm / đã lỗi trong phiên (chống làm trùng)
                fresh_jobs = [j for j in jobs if not is_job_seen(current_fb.user_id, cfg["key"], j)]
                if not fresh_jobs:
                    continue

                found_any_job = True
                if is_fallback:
                    print(f"{LUC}[→] Tìm thấy {len(fresh_jobs)} job mới ở nhiệm vụ {BOLD}{cfg['name']}{RESET}{LUC}, chuyển sang làm...{RESET}")
                for job in fresh_jobs:
                    switch_task = False
                    hk = poll_hotkey()
                    if hk:
                        sys.stdout.write("\r\033[2K")
                        sys.stdout.flush()
                        res_act = handle_action(hk)
                        if res_act == 'quit':
                            should_exit = True
                            break
                        if res_act == 'restart_loop':
                            need_restart_loop = True
                            break

                    post_id = str(job.get("idpost") or job.get("id") or "").strip()
                    display_id = extract_post_id(job) or post_id
                    short_id = (display_id[:14] + "..") if len(display_id) > 16 else display_id
                    now_str = datetime.now().strftime("%H:%M:%S")
                    short_name = (current_fb.name[:16] + "..") if len(current_fb.name) > 18 else current_fb.name
                    queued_act = None

                    # Đánh dấu job đã xử lý để tránh làm trùng nếu TTC trả lại
                    mark_job_seen(current_fb.user_id, cfg["key"], job)

                    # Thực hiện nhiệm vụ trên Facebook với spinner xoay mượt
                    with LiveSpinner(f"Đang làm [{cfg['key']}] ID {short_id}...", clear_on_exit=False) as sp:
                        success = do_job(current_fb, job, cfg["key"])
                        if sp.pending_action:
                            queued_act = sp.pending_action

                    if success:
                        # Đếm ngược 5 giây mượt trước khi nhận xu (giữ nguyên phím nóng nếu người dùng đã bấm)
                        claim_hk = Delay(5, label=f"Xác nhận [{cfg['key']}]", allow_interrupt=False, clear_on_done=False)
                        if claim_hk:
                            queued_act = claim_hk

                        loaicx_claim = job.get("loaicx") if cfg["key"] == "CX_CMT" else None
                        with LiveSpinner(f"Đang nhận xu [{cfg['key']}] ID {short_id}...", clear_on_exit=True) as sp:
                            res_claim = ttc.nhanxu(cfg["claim_url"], post_id, loaicx=loaicx_claim)
                            if sp.pending_action:
                                queued_act = sp.pending_action
                        stt_total += 1
                        
                        if res_claim.get("success") and res_claim.get("xu_them", 0) > 0:
                            jobs_done_current_acc += 1
                            fail_streak = 0
                            task_fail[cfg["key"]] = 0
                            xu_plus = f"+{res_claim.get('xu_them')}"
                            xu_total_str = f"{res_claim.get('xu_tong', ttc.current_xu)}"
                            print(f"{LUC}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {LUC}{'SUCCESS':^12}{RESET} | {LUC}{xu_plus:^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")
                        else:
                            fail_streak += 1
                            switch_task = True
                            err_msg = res_claim.get("error", "LỖI NHẬN XU")
                            short_err = (err_msg[:10] + "..") if len(err_msg) > 12 else err_msg
                            xu_total_str = f"{res_claim.get('xu_tong', ttc.current_xu)}"
                            print(f"{DO}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {DO}{short_err:^12}{RESET} | {DO}{'+0':^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")
                    else:
                        sys.stdout.write("\r\033[2K")
                        sys.stdout.flush()
                        fail_streak += 1
                        switch_task = True
                        stt_total += 1
                        xu_total_str = f"{getattr(ttc, 'current_xu', '')}"
                        print(f"{DO}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {DO}{'FB FAILED':^12}{RESET} | {DO}{'-':^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")
                        if getattr(current_fb, "last_error", ""):
                            print(f"      {VANG}↳ Facebook: {current_fb.last_error}{RESET}")

                        # Tự phát hiện nick bị Checkpoint / hết phiên giữa lúc chạy -> loại khỏi vòng xoay
                        if getattr(current_fb, "is_checkpoint", False):
                            reason = getattr(current_fb, "checkpoint_reason", "") or current_fb.last_error or "Checkpoint / hết phiên"
                            print(f"\n{DO}[!] PHÁT HIỆN CHECKPOINT / HẾT PHIÊN: {current_fb.name} ({current_fb.user_id}) — {reason}{RESET}")
                            list_fb.pop(fb_index)
                            jobs_done_current_acc = 0
                            fail_streak = 0
                            configured_fb_id = None
                            task_fail.clear()
                            task_cooldown.clear()
                            if not list_fb:
                                print(f"{DO}[!] Đã hết nick Facebook sống trong danh sách. Dừng tool an toàn!{RESET}")
                                should_exit = True
                            else:
                                fb_index %= len(list_fb)
                                print(f"{LUC}[→] Đã loại nick chết, tự chuyển sang: {list_fb[fb_index].name} (còn {len(list_fb)} nick live){RESET}\n")
                                need_restart_loop = True
                            break

                    # Nhiệm vụ bị lỗi -> đếm lỗi theo loại, lỗi liên tiếp thì tạm khóa loại này và chuyển nhiệm vụ khác
                    if switch_task and auto_switch:
                        task_fail[cfg["key"]] = task_fail.get(cfg["key"], 0) + 1
                        if task_fail[cfg["key"]] >= TASK_FAIL_LIMIT:
                            task_cooldown[cfg["key"]] = time.time() + TASK_COOLDOWN_SEC
                            task_fail[cfg["key"]] = 0
                            print(f"{VANG}[↻] [{cfg['key']}] lỗi {TASK_FAIL_LIMIT} lần liên tiếp → tạm bỏ qua {TASK_COOLDOWN_SEC // 60} phút, chuyển sang nhiệm vụ khác.{RESET}")
                        else:
                            print(f"{VANG}[↻] [{cfg['key']}] bị lỗi → chuyển sang nhiệm vụ khác.{RESET}")

                    # Nếu người dùng bấm phím nóng trong lúc đang làm job/nhận xu thì xử lý ngay sau khi xong job
                    if queued_act:
                        res_act = handle_action(queued_act)
                        if res_act == 'quit':
                            should_exit = True
                            break
                        if res_act == 'restart_loop':
                            need_restart_loop = True
                            break

                    # Đổi nick khi làm đủ quota hoặc lỗi liên tiếp
                    if jobs_done_current_acc >= run_per_acc or fail_streak >= job_break_limit:
                        hit_fail = fail_streak >= job_break_limit
                        jobs_done_current_acc = 0
                        fail_streak = 0
                        if len(list_fb) > 1:
                            fb_index = (fb_index + 1) % len(list_fb)
                            print(f"\n{TIM}[*] Chuyển sang Cookie FB tiếp theo ({list_fb[fb_index].name})...{RESET}\n")
                            break
                        elif hit_fail:
                            print(f"\n{VANG}[!] Lỗi {job_break_limit} lần liên tiếp. Tạm nghỉ 30s bảo vệ nick...{RESET}\n")
                            act = Delay(30, label="Tạm nghỉ bảo vệ nick", clear_on_done=False)
                            if act:
                                res_act = handle_action(act)
                                if res_act == 'quit':
                                    should_exit = True
                                elif res_act == 'restart_loop':
                                    need_restart_loop = True
                            break

                    act = Delay(delay_sec, clear_on_done=False)
                    if act:
                        res_act = handle_action(act)
                        if res_act == 'quit':
                            should_exit = True
                            break
                        if res_act == 'restart_loop':
                            need_restart_loop = True
                            break

                    # Sau delay, nếu nhiệm vụ này lỗi thì rời danh sách job hiện tại để sang nhiệm vụ khác
                    if switch_task and auto_switch:
                        break

                if should_exit or need_restart_loop or configured_fb_id != list_fb[fb_index].user_id:
                    break

            if should_exit:
                break
            if need_restart_loop:
                continue

            if not found_any_job:
                label = "Tất cả nhiệm vụ đều hết job / chờ countdown" if auto_switch else "Hết job / chờ countdown"
                act = Delay(15, label=label, clear_on_done=False)
                if act:
                    res_act = handle_action(act)
                    if res_act == 'quit':
                        break

        except KeyboardInterrupt:
            res_act = handle_action('menu')
            if res_act == 'quit':
                break
        except Exception as e:
            sys.stdout.write("\r\033[2K\033[?25h")
            sys.stdout.flush()
            print(f"{DO}[!] Lỗi hệ thống: {e}{RESET}")
            act = Delay(5, label="Thử lại sau lỗi", clear_on_done=False)
            if act:
                res_act = handle_action(act)
                if res_act == 'quit':
                    break

if __name__ == "__main__":
    main()
