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
from datetime import datetime
import requests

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

def Delay(seconds):
    for i in range(seconds, -1, -1):
        print(f"\r{TIM}[Delay]{RESET} {VANG}Chờ lượt tiếp theo sau: {DO}{i} {VANG}giây...{RESET}   ", end="", flush=True)
        time.sleep(1)
    print("\r" + " " * 60 + "\r", end="", flush=True)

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
        return [line.strip() for line in f if line.strip()]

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
        self.is_live = False
        self._get_tokens()

    def _extract_user_id(self):
        match = re.search(r'c_user=(\d+)', self.cookie)
        return match.group(1) if match else ""

    def _get_tokens(self):
        # 1. Thử lấy từ m.facebook.com
        try:
            m_headers = self.headers.copy()
            m_headers['authority'] = 'm.facebook.com'
            m_headers['user-agent'] = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
            res = self.session.get("https://m.facebook.com/", headers=m_headers, timeout=15)
            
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

            # Tìm lsd
            lsd_m = re.findall(r'\["LSD",\[\],{"token":"([^"]+)"}', res.text) or re.findall(r'name="lsd" value="([^"]+)"', res.text)
            if lsd_m:
                self.lsd = lsd_m[0]

            if self.fb_dtsg:
                self.is_live = True
                return
        except Exception:
            pass

        # 2. Thử lấy từ www.facebook.com
        try:
            res_www = self.session.get("https://www.facebook.com/", headers=self.headers, timeout=15)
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
        except Exception:
            pass

    def info(self):
        if self.user_id:
            try:
                m_headers = self.headers.copy()
                m_headers['authority'] = 'm.facebook.com'
                m_headers['user-agent'] = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
                res = self.session.get(f"https://m.facebook.com/{self.user_id}", headers=m_headers, timeout=15)
                title_m = re.findall(r'<title>(.*?)</title>', res.text)
                if title_m and "Facebook" not in title_m[0] and "Error" not in title_m[0] and "Đăng nhập" not in title_m[0]:
                    self.name = html.unescape(title_m[0]).strip()
            except Exception:
                pass
        return {"id": self.user_id, "name": self.name, "is_live": self.is_live, "has_dtsg": bool(self.fb_dtsg)}

    def _find_page_feedback_id(self, post_id):
        try:
            res = self.session.get(f"https://www.facebook.com/{post_id}", headers=self.headers, timeout=10)
            fids = re.findall(r'"feedback":\{"id":"([^"]+)"', res.text)
            if fids:
                return fids[0]
        except Exception:
            pass
        return None

    def reaction(self, post_id, reaction_type="LIKE"):
        """
        1: LIKE, 2: LOVE, 16: CARE, 4: HAHA, 3: WOW, 7: SAD, 8: ANGRY
        """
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
        
        # Bóc tách clean_id
        clean_id = str(post_id).split('_')[-1] if '_' in str(post_id) else str(post_id)
        
        feedback_candidates = [
            base64.b64encode(f"feedback:{clean_id}".encode("utf-8")).decode("utf-8"),
        ]
        if '_' in str(post_id):
            feedback_candidates.append(base64.b64encode(f"feedback:{post_id}".encode("utf-8")).decode("utf-8"))

        headers = self.headers.copy()
        headers['content-type'] = 'application/x-www-form-urlencoded'

        if self.fb_dtsg:
            # 1. Thử các feedback_id đã encode
            for f_id in feedback_candidates:
                try:
                    payload = {
                        "av": self.user_id,
                        "__user": self.user_id,
                        "__a": "1",
                        "fb_dtsg": self.fb_dtsg,
                        "jazoest": self.jazoest,
                        "fb_api_caller_class": "RelayModern",
                        "fb_api_req_friendly_name": "CometUFIFeedbackReactMutation",
                        "variables": json.dumps({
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
                            "useDefaultActor": False
                        }),
                        "doc_id": "27646120298312844"
                    }
                    res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
                    if res.status_code == 200:
                        try:
                            res_json = res.json()
                            if "data" in res_json and res_json.get("data", {}).get("feedback_react"):
                                return True
                        except Exception:
                            if "feedback_react" in res.text:
                                return True
                except Exception:
                    pass

            # 2. Dự phòng: Quét feedback_id trực tiếp từ bài viết trên Facebook
            page_fid = self._find_page_feedback_id(clean_id)
            if page_fid and page_fid not in feedback_candidates:
                try:
                    payload = {
                        "av": self.user_id,
                        "__user": self.user_id,
                        "__a": "1",
                        "fb_dtsg": self.fb_dtsg,
                        "jazoest": self.jazoest,
                        "fb_api_caller_class": "RelayModern",
                        "fb_api_req_friendly_name": "CometUFIFeedbackReactMutation",
                        "variables": json.dumps({
                            "input": {
                                "actor_id": self.user_id,
                                "client_mutation_id": str(uuid.uuid4()),
                                "feedback_id": page_fid,
                                "feedback_reaction": reac_id,
                                "feedback_source": "OBJECT",
                                "is_tracking_encrypted": True,
                                "tracking": [],
                                "session_id": str(uuid.uuid4())
                            },
                            "useDefaultActor": False
                        }),
                        "doc_id": "27646120298312844"
                    }
                    res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
                    if res.status_code == 200 and "feedback_react" in res.text:
                        return True
                except Exception:
                    pass

        return False

    def reactioncmt(self, cmt_id, reaction_type="LIKE"):
        return self.reaction(cmt_id, reaction_type)

    def follow(self, target_id):
        clean_target = str(target_id).split('_')[-1] if '_' in str(target_id) else str(target_id)
        
        # Cách 1: GraphQL CometUserFollowMutation (Hỗ trợ theo dõi cả User cá nhân lẫn Page Profile Plus)
        if self.fb_dtsg:
            try:
                payload = {
                    "av": self.user_id,
                    "__user": self.user_id,
                    "fb_dtsg": self.fb_dtsg,
                    "jazoest": self.jazoest,
                    "lsd": getattr(self, "lsd", ""),
                    "fb_api_caller_class": "RelayModern",
                    "fb_api_req_friendly_name": "CometUserFollowMutation",
                    "variables": json.dumps({
                        "input": {
                            "subscribe_location": "PROFILE",
                            "subscribee_id": clean_target,
                            "actor_id": self.user_id,
                            "client_mutation_id": str(uuid.uuid4())
                        },
                        "scale": 1.5
                    }),
                    "server_timestamps": "true",
                    "doc_id": "4451435638222552"
                }
                headers = self.headers.copy()
                headers['content-type'] = 'application/x-www-form-urlencoded'
                headers['x-fb-friendly-name'] = 'CometUserFollowMutation'
                res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
                if res.status_code == 200:
                    try:
                        res_json = res.json()
                        sub_data = res_json.get("data", {}).get("actor_subscribe", {})
                        if sub_data and "errors" not in res_json:
                            return True
                    except Exception:
                        if "actor_subscribe" in res.text and '"errors":' not in res.text:
                            return True
            except Exception:
                pass

        # Cách 2: Ajax follow profile fallback (dành cho các dạng profile đặc thù)
        if self.fb_dtsg:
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
                if res.status_code == 200 and ('"__ar":1' in res.text and '"payload":null' not in res.text):
                    return True
            except Exception:
                pass

        return False

    def likepage(self, page_id):
        clean_page = str(page_id).split('_')[-1] if '_' in str(page_id) else str(page_id)
        return self.follow(clean_page)

    def comment(self, post_id, message):
        clean_id = str(post_id).split('_')[-1] if '_' in str(post_id) else str(post_id)
        # Làm sạch comment tránh bị định dạng ["..."] hoặc unicode escape
        clean_msg = clean_comment_text(message)

        if self.fb_dtsg:
            feedback_candidates = [
                base64.b64encode(f"feedback:{clean_id}".encode("utf-8")).decode("utf-8")
            ]
            if '_' in str(post_id):
                feedback_candidates.append(base64.b64encode(f"feedback:{post_id}".encode("utf-8")).decode("utf-8"))

            headers = self.headers.copy()
            headers['content-type'] = 'application/x-www-form-urlencoded'

            for f_id in feedback_candidates:
                try:
                    payload = {
                        "av": self.user_id,
                        "__user": self.user_id,
                        "__a": "1",
                        "fb_dtsg": self.fb_dtsg,
                        "jazoest": self.jazoest,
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
                        "doc_id": "40023273857271114"
                    }
                    res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
                    if res.status_code == 200:
                        try:
                            r_data = res.json()
                            if "data" in r_data and not r_data.get("errors"):
                                return True
                        except Exception:
                            if "feedback" in res.text or "comment" in res.text:
                                return True
                except Exception:
                    pass

            # Dự phòng: Quét feedback_id trực tiếp từ bài viết trên Facebook
            page_fid = self._find_page_feedback_id(clean_id)
            if page_fid and page_fid not in feedback_candidates:
                try:
                    payload = {
                        "av": self.user_id,
                        "__user": self.user_id,
                        "__a": "1",
                        "fb_dtsg": self.fb_dtsg,
                        "jazoest": self.jazoest,
                        "fb_api_caller_class": "RelayModern",
                        "fb_api_req_friendly_name": "useCometUFICreateCommentMutation",
                        "variables": json.dumps({
                            "input": {
                                "client_mutation_id": str(uuid.uuid4()),
                                "actor_id": self.user_id,
                                "feedback_id": page_fid,
                                "message": {"text": clean_msg}
                            }
                        }),
                        "doc_id": "40023273857271114"
                    }
                    res = self.session.post("https://www.facebook.com/api/graphql/", data=payload, headers=headers, timeout=15)
                    if res.status_code == 200 and ("comment" in res.text or "feedback" in res.text):
                        return True
                except Exception:
                    pass

        return False

    def share(self, post_id):
        if not self.fb_dtsg:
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
            "x-asbd-id": "359341",
        })

        for doc_id in ["26264075519853494", "25890641460638978"]:
            try:
                data = {
                    "av": self.user_id,
                    "__user": self.user_id,
                    "__a": "1",
                    "__hs": "20506.HCSV2:comet_pkg.2.1...0",
                    "dpr": "1",
                    "__ccg": "EXCELLENT",
                    "__rev": "1033852585",
                    "fb_dtsg": self.fb_dtsg,
                    "jazoest": self.jazoest,
                    "fb_api_caller_class": "RelayModern",
                    "fb_api_req_friendly_name": "ComposerStoryCreateMutation",
                    "variables": json.dumps(variables),
                    "server_timestamps": "true",
                    "doc_id": doc_id,
                }
                res = self.session.post("https://www.facebook.com/api/graphql/", headers=headers, data=data, timeout=15)
                if res.status_code == 200:
                    if "story_create" in res.text or "legacy_story_hideable_id" in res.text or '"id":"Uzpf' in res.text:
                        return True
                    try:
                        r_json = res.json()
                        if "data" in r_json and r_json.get("data") and not r_json.get("errors"):
                            return True
                    except Exception:
                        pass
            except Exception:
                pass
        return False

    def group(self, group_id):
        clean_gid = str(group_id).split('_')[-1] if '_' in str(group_id) else str(group_id)
        
        # Cách 1: Mobile endpoint group join với Mobile User-Agent (POST kèm xác nhận)
        try:
            m_headers = {
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'accept-language': 'vi-VN,vi;q=0.9',
                'cookie': self.cookie,
                'user-agent': 'Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
                'origin': 'https://m.facebook.com',
                'referer': f'https://m.facebook.com/groups/{clean_gid}/',
            }
            url = f"https://m.facebook.com/a/group/join/?group_id={clean_gid}"
            data = {
                "fb_dtsg": self.fb_dtsg,
                "jazoest": self.jazoest,
                "group_id": clean_gid,
                "confirm": "1",
            }
            res = self.session.post(url, data=data, headers=m_headers, timeout=15)
            if res.status_code == 200 and "checkpoint" not in res.url:
                if any(k in res.text for k in ['Đang chờ', 'pending', 'Thành viên', 'Member', 'joined', 'Đã gửi yêu cầu']):
                    return True
                if "error" not in res.url.lower():
                    return True
        except Exception:
            pass

        # Cách 2: GET join
        try:
            url_get = f"https://m.facebook.com/a/group/join/?group_id={clean_gid}&fb_dtsg={self.fb_dtsg}&jazoest={self.jazoest}&confirm=1"
            res_get = self.session.get(url_get, headers=m_headers, timeout=15)
            if res_get.status_code == 200 and "checkpoint" not in res_get.url:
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
        now = time.time()
        next_ok = self.endpoint_cooldowns.get(endpoint, 0)
        if now < next_ok:
            return []

        try:
            res = self.ss.get(
                f"{self.BASE_URL}{endpoint}",
                headers={"Referer": f"{self.BASE_URL}/kiemtien/"},
                timeout=15
            )
            data = res.json()
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                countdown = data.get("countdown")
                if countdown:
                    try:
                        # Lưu thời gian chờ tránh spam endpoint bị văng tài khoản
                        self.endpoint_cooldowns[endpoint] = time.time() + min(int(countdown), 300)
                    except Exception:
                        pass
                err = str(data.get("error") or "")
                # Nếu mất phiên đăng nhập và dùng access_token thì tự đăng nhập lại
                if not self.is_cookie_auth and any(k in err.lower() for k in ["đăng nhập", "login", "token"]):
                    self.login()
            return []
        except Exception:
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


# ==================== CHƯƠNG TRÌNH CHÍNH ====================
def main():
    ttc, acc_ttc = choose_ttc_account()
    
    banner()
    print(f"{LUC}[✓] Đăng nhập TTC thành công: {BOLD}{acc_ttc.get('user')}{RESET} | {VANG}Số dư: {acc_ttc.get('xu')} Xu{RESET}")
    print(thanhngang)

    # 1. Quản lý Proxy
    use_proxy = input(f"{VANG}[?] Bạn có muốn sử dụng Proxy không? (y/n, mặc định n): {RESET}").strip().lower()
    list_proxy = []
    if use_proxy == 'y':
        proxy_file = input(f"{VANG}[?] Nhập tên file proxy (mặc định: proxy.txt): {RESET}").strip() or "proxy.txt"
        list_proxy = load_proxies(proxy_file)
        print(f"{LUC}[✓] Đã tải {len(list_proxy)} proxy từ {proxy_file}{RESET}")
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
    print(f"{BOLD}{VANG}DANH SÁCH NHIỆM VỤ:{RESET}")
    for k, v in NV_CONFIG.items():
        print(f"  {THANH}[{k}]{RESET} {v['name']}")
    print(f"  {THANH}[ALL]{RESET} Chạy tất cả các nhiệm vụ có sẵn")
    print(thanhngang)

    choice_nv = input(f"{VANG}[?] Chọn nhiệm vụ (Ví dụ: 2,3 hoặc ALL): {RESET}").strip()
    selected_configs = []
    if choice_nv.upper() == "ALL":
        selected_configs = list(NV_CONFIG.values())
    else:
        keys = re.split(r'[,+\s]+', choice_nv)
        for k in keys:
            if k in NV_CONFIG:
                selected_configs.append(NV_CONFIG[k])

    if not selected_configs:
        selected_configs = [NV_CONFIG["2"], NV_CONFIG["5"]]
        print(f"{TIM}[!] Mặc định tự động chọn: Like VIP Rẻ & Cảm xúc VIP Rẻ{RESET}")

    names_str = " + ".join([c["name"] for c in selected_configs])
    print(f"{LUC}[✓] Đã chọn nhiệm vụ: {BOLD}{names_str}{RESET}")
    print(thanhngang)

    # 4. Cấu hình Delay & Chống Block
    delay_sec = input_int(f"{VANG}[?] Nhập Delay giữa các nhiệm vụ (khuyên dùng >= 15s): {RESET}", 15, min_val=1)
    run_per_acc = input_int(f"{VANG}[?] Làm bao nhiêu nhiệm vụ thì đổi nick FB (mặc định 10): {RESET}", 10, min_val=1)
    job_break_limit = input_int(f"{VANG}[?] Lỗi bao nhiêu lần liên tiếp thì đổi nick FB (mặc định 3): {RESET}", 3, min_val=1)
    print(thanhngang)

    clear_screen()
    banner()
    print(f"{LUC}[+] Bắt đầu chạy tool... Nhấn Ctrl+C để dừng an toàn.{RESET}")
    print(f"{BOLD}{THANH}{'STT':^5} | {'GIỜ':^8} | {'NICK FB':^18} | {'LOẠI':^10} | {'ID BÀI/POST':^16} | {'TRẠNG THÁI':^12} | {'XU CỘNG':^10} | {'TỔNG XU':^10}{RESET}")
    print(thanhngang)

    stt_total = 0
    fb_index = 0
    jobs_done_current_acc = 0
    fail_streak = 0
    configured_fb_id = None

    while True:
        try:
            current_fb = list_fb[fb_index]
            
            # Cấu hình nick FB lên TTC khi mới bắt đầu hoặc khi đổi nick
            if configured_fb_id != current_fb.user_id:
                cfg_res = ttc.cauhinh(current_fb.user_id)
                if cfg_res == "1":
                    configured_fb_id = current_fb.user_id
                    print(f"{LUC}[✓] Đã đặt nick cấu hình TTC: {current_fb.name} ({current_fb.user_id}){RESET}")
                else:
                    print(f"{DO}[!] Đặt nick cấu hình TTC thất bại cho ID {current_fb.user_id} (Phản hồi: {cfg_res or 'Trống'}). Hãy đảm bảo đã thêm nick FB này vào mục Cấu hình Facebook trên TTC!{RESET}")
                    configured_fb_id = current_fb.user_id

            # Xáo trộn thứ tự các loại nhiệm vụ đã chọn
            random.shuffle(selected_configs)
            found_any_job = False

            for cfg in selected_configs:
                jobs = ttc.getjob(cfg["get_url"])
                if not jobs:
                    continue

                found_any_job = True
                for job in jobs:
                    post_id = str(job.get("idpost") or job.get("id") or "").strip()
                    display_id = extract_post_id(job) or post_id
                    short_id = (display_id[:14] + "..") if len(display_id) > 16 else display_id
                    now_str = datetime.now().strftime("%H:%M:%S")
                    short_name = (current_fb.name[:16] + "..") if len(current_fb.name) > 18 else current_fb.name

                    # Thực hiện nhiệm vụ trên Facebook
                    success = do_job(current_fb, job, cfg["key"])
                    
                    if success:
                        # Đợi 5 giây trước khi gửi request nhận tiền (theo chuẩn quy định của TTC tránh lỗi Đợi 5s)
                        time.sleep(5)
                        loaicx_claim = job.get("loaicx") if cfg["key"] == "CX_CMT" else None
                        res_claim = ttc.nhanxu(cfg["claim_url"], post_id, loaicx=loaicx_claim)
                        stt_total += 1
                        
                        if res_claim.get("success") and res_claim.get("xu_them", 0) > 0:
                            jobs_done_current_acc += 1
                            fail_streak = 0
                            xu_plus = f"+{res_claim.get('xu_them')}"
                            xu_total_str = f"{res_claim.get('xu_tong', ttc.current_xu)}"
                            print(f"{LUC}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {LUC}{'SUCCESS':^12}{RESET} | {LUC}{xu_plus:^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")
                        else:
                            fail_streak += 1
                            err_msg = res_claim.get("error", "LỖI NHẬN XU")
                            short_err = (err_msg[:10] + "..") if len(err_msg) > 12 else err_msg
                            xu_total_str = f"{res_claim.get('xu_tong', ttc.current_xu)}"
                            print(f"{DO}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {DO}{short_err:^12}{RESET} | {DO}{'+0':^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")
                    else:
                        fail_streak += 1
                        stt_total += 1
                        xu_total_str = f"{getattr(ttc, 'current_xu', '')}"
                        print(f"{DO}{stt_total:^5}{RESET} | {TRANG}{now_str:^8}{RESET} | {THANH}{short_name:^18}{RESET} | {VANG}{cfg['key']:^10}{RESET} | {TRANG}{short_id:^16}{RESET} | {DO}{'FB FAILED':^12}{RESET} | {DO}{'-':^10}{RESET} | {VANG}{xu_total_str:^10}{RESET}")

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
                            Delay(30)
                            break

                    Delay(delay_sec)

                if configured_fb_id != list_fb[fb_index].user_id:
                    break

            if not found_any_job:
                print(f"\r{DO}[!] Các nhiệm vụ đã chọn hiện đang hết job hoặc đang chờ countdown. Chờ 15s kiểm tra lại...{RESET}   ", end="", flush=True)
                time.sleep(15)

        except KeyboardInterrupt:
            print(f"\n\n{VANG}[*] Đã nhận lệnh dừng từ bàn phím. Tạm biệt!{RESET}")
            break
        except Exception as e:
            print(f"\n{DO}[!] Lỗi hệ thống: {e}{RESET}")
            time.sleep(5)

if __name__ == "__main__":
    main()
