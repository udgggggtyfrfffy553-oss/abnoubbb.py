import html
import json
import os
import random
import re
import string
import threading
import time
import requests
import telebot
from telebot import types
import urllib3

# تعطيل تحذيرات شهادات SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ==============================================================================
# إعدادات البوت الأساسية (ضع الـ Telegram ID الخاص بك مكان 123456789)
# ==============================================================================
BOT_TOKEN = "8900488455:AAHT1JBfQ9JsWrJlfmPMOj2xF-a8OCGvqyU"
OWNER_ID = 8980518728  # الآيدي الخاص بصانع البوت فقط
DEV_URL = "https://t.me/YourUsername"  # رابط حسابك لزر DEV $

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

BASE_URL = "https://egy.app.spx-learning-square.com"
SUBJECT_ID = 7  # مادة الثقافة المالية

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
        " like Gecko) Chrome/156.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ar-EG,ar;q=0.9,en-US;q=0.8,en;q=0.7",
    "Content-Type": "application/json",
    "Origin": BASE_URL,
    "Referer": f"{BASE_URL}/subjects/{SUBJECT_ID}/curriculum",
}

CACHE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "known_answers.json"
)
DB_LOCK = threading.Lock()
USER_SESSIONS = {}

STOP_WORDS = {
    "في", "من", "على", "إلى", "عن", "مع", "هذا", "هذه", "ذلك", "تلك",
    "التي", "الذي", "هو", "هي", "هم", "هن", "نحن", "أنا", "أنت", "كان",
    "كانت", "يكون", "تكون", "أن", "إن", "ما", "ماذا", "هل", "أو", "أم",
    "ثم", "بل", "لكن", "كل", "بعض", "غير", "أي", "إذا", "لو", "وقد",
    "فقد", "بين", "حول", "عند", "لدى", "مثل",
}

SMART_FINANCIAL_KEYWORDS = [
    ("الاحتياجات ٥٠%", "الاحتياجات 50%", "ثلاثة إلى ستة أشهر", "قاعدة ٧٢", "قاعدة 72"),
    "ينضم فيها النمو من الفائدة", "تستثمر الأقساط", "بنك البنوك", "بنك الإصدار",
    "شركة الأوراق المالية", "شركة الائتمان تدفع للمتجر", "صندوق مشترك للجميع",
    "المصروفات الصغيرة بالمدخرات، والكبيرة بالتأمين", "إيجاب وقبول",
    "توثّق مضمون الوعد", "دوامة الدين", "خطة سداد قوية", "أصدقاء موثوقون",
    "يوصّل المال من أصحاب الفائض", "التمويل المباشر", "التمويل غير المباشر",
    "الدورة الحميدة", "أقرضت البنوك مبالغ كبيرة حتى لأشخاص ذوي قدرة سداد منخفضة",
    "لا يستطيع الحصول على حساب بنكي", "المساعدة الذاتية: صندوق طوارئ",
    "المساعدة العامة", "التعاضد", "تقسيم العمل الدولي", "الاستعانة بمصادر خارجية",
    "قسّم التخصيص بوعي", "طريقة تفكير تلتقط قيمة ما تنازلت عنه",
    "تضطر دائمًا للتخلّي عن شيء آخر", "فهم توازن الدخل والنفقات",
    "قبل الوصول لحائط مسدود، تواصل مع المُقرِض", "لا تُدخِل الرقم السري",
    "الادّخار لا يتقلّص أساسًا؛ الاستثمار ينمو", "دفعة واحدة الشهر القادم",
    "يُصدر عملة الدولة، ويدعم البنوك التجارية", "يُصدر عملة الدولة",
    "يحافظ على استقرار قيمة العملة", "تتوسّط في الأسهم والسندات",
    "تجمع أقساطًا وتستعد للخطر", "تستلم ودائع وتُقرض الشركات",
    "الأشخاص الذين لا يستطيعون الاقتراض من البنوك", "التمويل الجماعي",
    "تُصدر شركة أسهمًا أو سندات وتجمع المال مباشرة", "جمع البنك مال المودِع",
    "وسيط للتبادل ومقياس للقيمة", "مستودع للقيمة", "المسؤولية الاجتماعية للشركات",
    "سلسلة القيمة", "سلسلة التوريد", "النصاب والحول", "2.5%", "٢٫٥٪",
    "مصارف الزكاة الثمانية", "الفقراء والمساكين والغارمين", "التكافل الاجتماعي",
    "الاحتياجات مقابل الرغبات", "تخصيص الموارد المحدودة", "صندوق الطوارئ",
    "الفائدة المركبة", "الجدارة الائتمانية", "حقوق المستهلك المالي",
    "التكلفة البديلة", "المفاضلة", "ريادة أعمال اجتماعية", "شركة ناشئة",
    "حل مشكلة شخص ما", "المنتج الأولي القابل للتطبيق", "MVP",
    "نموذج العمل التجاري", "تنويع مصادر الإيرادات", "هامش الربح التشغيلي",
    "التدفق النقدي", "إعادة استثمار الأرباح في تطوير المشروع",
    "سياسة الاستمرار في إعادة استثمار الربح", "عدم وضع البيض كله في سلة واحدة",
    "تقليل المخاطر الإجمالية دون التضحية بالعائد", "توزيع الاستثمارات عبر أصول مختلفة",
    "فئات أصول متعددة", "مبادئ التنويع", "حصة ملكية في الشركة",
    "توزيعات الأرباح", "مكاسب رأسمالية",
    "تذبذب أسعار الأسهم وفق العرض والطلب وأداء الشركة",
    "حق التصويت في الجمعية العامة", "سندات: دين يقدم للمُصدِر بفائدة محددة",
    "استرداد القيمة الاسمية عند الاستحقاق", "صناديق المؤشرات المتداولة",
    "ETF", "إدارة محترفة بتكلفة منخفضة", "نسبة السعر إلى الأرباح",
    "P/E", "القيمة السوقية والقيمة الدفترية", "علاقة طردية بين المخاطرة والعائد",
    "الاستثمار طويل الأجل يتجاوز التقلبات المؤقتة", "أدوات الاستثمار المالية",
    "أتمتة المهام الروتينية المتكررة", "تحسين الكفاءة والإنتاجية وسرعة اتخاذ القرار",
    "تحليل البيانات الضخمة للتنبؤ باتجاهات السوق", "التكنولوجيا المالية",
    "FinTech", "المستشارون الآليون", "Robo-advisors",
    "كشف الاحتيال الفوري والأمن السيبراني", "المدفوعات الرقمية والمحافظ الإلكترونية",
    "تقييم الجدارة الائتمانية بالذكاء الاصطناعي", "التكامل بين الإنسان والآلة",
    "تطوير المهارات البشرية التكميلية كالإبداع والتفكير النقدي",
    "إعادة التأهيل المهني والتعلم المستمر", "التحقق من صحة المعلومات ومكافحة التزييف",
    "حماية البيانات والخصوصية والأمان الرقمي", "الاستخدام الأخلاقي المسؤول والشفاف للذكاء الاصطناعي",
]


# ==============================================================================
# إدارة الملف الموحد known_answers.json (الإجابات + الأعضاء + الأكواد)
# ==============================================================================
def load_all_data():
    with DB_LOCK:
        default_data = {
            "by_id": {},
            "by_text": {},
            "users": {},
            "promos": {},
            "admins": [OWNER_ID],
            "settings": {"maintenance": False},
        }
        if not os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(default_data, f, ensure_ascii=False, indent=2)
            return default_data
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    return default_data
                if "by_id" not in data:
                    by_id, by_text = {}, {}
                    for k, v in data.items():
                        if str(k).isdigit():
                            by_id[str(k)] = v
                        else:
                            by_text[str(k)] = str(v)
                    data = {
                        "by_id": by_id,
                        "by_text": by_text,
                        "users": {},
                        "promos": {},
                        "admins": [OWNER_ID],
                        "settings": {"maintenance": False},
                    }
                for k, v in default_data.items():
                    if k not in data:
                        data[k] = v
                if OWNER_ID not in data["admins"]:
                    data["admins"].append(OWNER_ID)
                return data
        except Exception:
            return default_data


def save_all_data(data):
    with DB_LOCK:
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


def is_owner(user_id: int) -> bool:
    return user_id == OWNER_ID


def is_admin(user_id: int) -> bool:
    data = load_all_data()
    return user_id == OWNER_ID or user_id in data.get("admins", [])


def get_user(user_id: int, full_name: str = ""):
    data = load_all_data()
    uid = str(user_id)
    if uid not in data["users"]:
        data["users"][uid] = {
            "name": full_name or "مستخدم",
            "points": 0,  # لا يمكن الحل لأي شخص إلا بعد تفعيل برومو كود
            "banned": False,
            "solved_chapters": 0,
            "solved_accounts": 0,
            "used_promos": [],
        }
        save_all_data(data)
    elif full_name and data["users"][uid].get("name") != full_name:
        data["users"][uid]["name"] = full_name
        save_all_data(data)
    return data["users"][uid]


def check_access(user_id: int):
    data = load_all_data()
    user = get_user(user_id)
    if user.get("banned") and not is_admin(user_id):
        return False, "🚫 <b>تم حظرك من استخدام البوت من قِبل الإدارة.</b>"
    if data["settings"].get("maintenance", False) and not is_admin(user_id):
        return (
            False,
            "🛠️ <b>البوت في وضع الصيانة حالياً، يرجى المحاولة لاحقاً.</b>",
        )
    return True, ""


def quote(text: str) -> str:
    return f"<blockquote>{text}</blockquote>"

def check_network_diagnostics():
    """فحص الاتصال بالإنترنت وعنوان IP الحالي وتشخيص الوصول للمنصة."""
    info = []
    try:
        ip_res = requests.get("https://api.ipify.org?format=json", timeout=8)
        if ip_res.status_code == 200:
            info.append(f"🌐 IP الخارجي: <code>{html.escape(str(ip_res.json().get('ip', '')))}</code>")
    except Exception as e:
        info.append(f"⚠️ تعذر معرفة الـ IP الخارجي: <code>{html.escape(str(e)[:120])}</code>")

    try:
        ping_res = requests.get(BASE_URL, headers={"User-Agent": HEADERS["User-Agent"]}, timeout=10, verify=False)
        info.append(f"📡 حالة الوصول للمنصة ({BASE_URL}): <b>{ping_res.status_code}</b>")
        body_snippet = ping_res.text.strip()[:200]
        if any(k in body_snippet.lower() for k in ["cloudflare", "captcha", "access denied", "attention required"]):
            info.append("🛡️ تنبيه: يبدو أن هناك حماية/تحقق من الشبكة أو الـ IP في رد المنصة.")
    except Exception as e:
        info.append(f"❌ فشل الوصول للمنصة: <code>{html.escape(str(e)[:150])}</code>")
    return "\n".join(info)



# ==============================================================================
# محرك الحل التلقائي للثقافة المالية (AutoSolver) - يقرأ ويحفظ في known_answers.json
# ==============================================================================
class AutoSolver:
    def __init__(
        self,
        login_id,
        password,
        chat_id,
        user_id,
        mode="all",
        max_items=None,
        target_chapter=None,
    ):
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update(HEADERS)
        self.login_id = login_id
        self.password = password
        self.chat_id = chat_id
        self.user_id = user_id
        self.subject_id = SUBJECT_ID
        self.mode = mode
        self.max_items = max_items
        self.target_chapter = target_chapter

        db = load_all_data()
        self.known_answers = dict(db.get("by_id", {}))
        self.text_answers = dict(db.get("by_text", {}))
        self.wrong_attempts = {}

    def send_log(self, text):
        try:
            bot.send_message(self.chat_id, quote(text), parse_mode="HTML")
        except Exception:
            pass

    def save_known_answer(self, q_id, opt_id):
        self.known_answers[str(q_id)] = opt_id
        db = load_all_data()
        db["by_id"][str(q_id)] = opt_id
        save_all_data(db)

    def save_text_answer(self, q_text, opt_text):
        if q_text and opt_text:
            clean_q = (
                html.unescape(q_text)
                .replace("\n", " ")
                .replace("  ", " ")
                .strip()[:80]
            )
            clean_opt = html.unescape(opt_text).replace("\n", " ").strip()
            self.text_answers[clean_q] = clean_opt
            db = load_all_data()
            db["by_text"][clean_q] = clean_opt
            save_all_data(db)

    def login(self):
        login_url = f"{BASE_URL}/api/v1/auth/login"
        payload = {"login_id": self.login_id, "password": self.password}
        try:
            res = self.session.post(login_url, json=payload, timeout=15)
            if res.status_code == 200 and res.json().get("success"):
                user_name = res.json().get("data", {}).get("name", "")
                self.send_log(
                    f"✅ تم تسجيل الدخول بنجاح:\n👤 الاسم: {html.escape(user_name)}\n🆔"
                    f" الحساب: <code>{self.login_id}</code>"
                )
                self.session.get(f"{BASE_URL}/api/v1/auth/me", timeout=15)
                return True
            err_body = html.escape((res.text or "").strip()[:300])
            diag = check_network_diagnostics()
            self.send_log(
                f"❌ فشل تسجيل الدخول! (رمز الحالة: <b>{res.status_code}</b>)\n"
                f"📩 رد السيرفر: <code>{err_body or 'بدون نص'}</code>\n"
                f"{diag}"
            )
        except Exception as e:
            diag = check_network_diagnostics()
            self.send_log(
                f"❌ خطأ في الاتصال بالمنصة: <code>{html.escape(str(e)[:200])}</code>\n"
                f"{diag}"
            )
        return False

    def get_curriculum(self):
        url = f"{BASE_URL}/api/v1/subjects/{self.subject_id}/curriculum"
        try:
            res = self.session.get(url, timeout=15)
            if res.status_code == 200:
                return res.json().get("data", [])
        except Exception:
            pass
        return []

    def predict_best_options(
        self, question_id, question_text, options, context_text="", hint=""
    ):
        str_qid = str(question_id) if question_id else ""

        if str_qid and str_qid in self.known_answers:
            cached_opt_id = self.known_answers[str_qid]
            for opt in options:
                if opt["id"] == cached_opt_id:
                    return [opt] + [o for o in options if o["id"] != cached_opt_id]

        clean_q = (
            html.unescape(question_text or "")
            .replace("\n", " ")
            .replace("  ", " ")
            .strip()[:80]
        )
        if clean_q in self.text_answers:
            target_text = self.text_answers[clean_q]
            for opt in options:
                opt_t = html.unescape(opt.get("text", "")).replace("\n", " ").strip()
                if opt_t == target_text:
                    return [opt] + [o for o in options if o["id"] != opt["id"]]

        for saved_q, saved_ans in self.text_answers.items():
            if len(saved_q) > 20 and (saved_q in clean_q or clean_q in saved_q):
                for opt in options:
                    opt_t = html.unescape(opt.get("text", "")).replace("\n", " ").strip()
                    if opt_t == saved_ans or saved_ans in opt_t:
                        return [opt] + [o for o in options if o["id"] != opt["id"]]

        bad_options = self.wrong_attempts.get(str_qid, set())
        clean_hint = html.unescape(hint or "")
        hint_words = [
            w
            for w in re.findall(r"[\w]+", clean_hint)
            if len(w) > 2 and w not in STOP_WORDS
        ]
        context_clean = html.unescape(context_text or "")

        scored_options = []
        for opt in options:
            opt_id = opt["id"]
            if opt_id in bad_options:
                scored_options.append((-999999, opt))
                continue

            opt_text = html.unescape(opt.get("text", "")).strip()
            opt_words = [
                w
                for w in re.findall(r"[\w]+", opt_text)
                if len(w) > 2 and w not in STOP_WORDS
            ]
            score = 0

            for kw in SMART_FINANCIAL_KEYWORDS:
                if isinstance(kw, str) and kw in opt_text:
                    score += 450
                elif isinstance(kw, tuple) and any(k in opt_text for k in kw):
                    score += 450

            if clean_hint:
                for n in [3, 2]:
                    for idx in range(len(opt_words) - n + 1):
                        phrase = " ".join(opt_words[idx : idx + n])
                        if phrase in clean_hint:
                            score += 180 * n
                common_hint = set(hint_words) & set(opt_words)
                score += len(common_hint) * 50

            if context_clean:
                for n in [4, 3, 2]:
                    for idx in range(len(opt_words) - n + 1):
                        phrase = " ".join(opt_words[idx : idx + n])
                        if phrase in context_clean:
                            score += (n**2) * 30
                for w in set(opt_words):
                    if w in context_clean:
                        score += min(context_clean.count(w), 5) * 5

            scored_options.append((score, opt))

        scored_options.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_options]

    def solve_chapter(self, chapter_id, chapter_title=""):
        blocks_url = f"{BASE_URL}/api/v1/chapters/{chapter_id}/blocks"
        res = self.session.get(blocks_url, timeout=15)
        if res.status_code != 200:
            return False

        data = res.json().get("data", {})
        chapter_info = data.get("chapter", {})
        if chapter_info.get("is_completed"):
            return True

        cleared_ids = set(chapter_info.get("cleared_block_ids", []))
        blocks = data.get("blocks", [])
        question_blocks = [
            b
            for b in blocks
            if b.get("type") == "question" and b.get("id") not in cleared_ids
        ]

        for block in question_blocks:
            block_id = block["id"]
            question = block.get("question", {})
            q_text = html.unescape(question.get("question_text", "سؤال"))
            hint_text = html.unescape(question.get("hint1", "") or "")
            options = block.get("options", [])

            b_idx = next(
                (i for i, b in enumerate(blocks) if b.get("id") == block_id), -1
            )
            local_context = ""
            if b_idx != -1:
                start_i = max(0, b_idx - 15)
                end_i = min(len(blocks), b_idx + 8)
                local_context = " ".join(
                    html.unescape(b.get("content", "") or "")
                    for b in blocks[start_i:end_i]
                    if b.get("type") == "dialogue"
                )

            ranked_options = self.predict_best_options(
                question_id=question.get("id"),
                question_text=q_text,
                options=options,
                context_text=local_context,
                hint=hint_text,
            )

            for opt in ranked_options:
                opt_id = opt["id"]
                opt_text = html.unescape(opt.get("text", ""))
                answer_url = f"{BASE_URL}/api/v1/chapters/{chapter_id}/answer"
                payload = {
                    "block_id": block_id,
                    "selected_option_id": opt_id,
                    "hint_used": 0,
                }

                ans_res = self.session.post(answer_url, json=payload, timeout=15)
                if (
                    ans_res.status_code == 200
                    and ans_res.json().get("data", {}).get("is_correct")
                ):
                    if question.get("id"):
                        self.save_known_answer(question["id"], opt_id)
                    self.save_text_answer(q_text, opt_text)
                    break

        complete_url = f"{BASE_URL}/api/v1/chapters/{chapter_id}/complete"
        comp_res = self.session.post(complete_url, json={}, timeout=15)
        if comp_res.status_code == 200 and comp_res.json().get("success"):
            star_score = comp_res.json().get("data", {}).get("star_score", 5)
            self.send_log(
                f"✔️ اكتمل شابتر: {html.escape(chapter_title)} ({star_score}★)"
            )
            self.session.post(
                f"{BASE_URL}/api/v1/subjects/{self.subject_id}/achievements/unlock",
                json={},
                timeout=10,
            )
            return True
        return False

    def complete_review(self, review_id, review_title=""):
        self.session.get(
            f"{BASE_URL}/api/v1/reviews/{review_id}/items", timeout=15
        )
        complete_url = f"{BASE_URL}/api/v1/reviews/{review_id}/complete"
        res = self.session.post(complete_url, json={}, timeout=15)
        if res.status_code == 200 and res.json().get("success"):
            self.send_log(f"✔️ اكتملت مراجعة: {html.escape(review_title)}")
            return True
        return False

    def solve_test(self, test_id, test_title="", passing_score=80):
        max_attempts = 15
        for _ in range(1, max_attempts + 1):
            start_url = f"{BASE_URL}/api/v1/tests/{test_id}/start"
            res = self.session.post(start_url, json={}, timeout=15)
            if res.status_code != 200:
                return False

            data = res.json().get("data", {})
            test_questions = data.get("test_questions", [])
            questions = data.get("questions", {})
            options_dict = data.get("options", {})

            current_choices = {}
            for tq in test_questions:
                tq_id = tq["id"]
                q_id = str(tq["question_id"])
                q_obj = questions.get(q_id, {})
                q_text = q_obj.get("question_text", "سؤال")
                opts = options_dict.get(q_id, [])

                ranked = self.predict_best_options(q_id, q_text, opts)
                selected_opt_id = ranked[0]["id"] if ranked else opts[0]["id"]
                selected_opt_text = next(
                    (o["text"] for o in opts if o["id"] == selected_opt_id), ""
                )
                current_choices[tq_id] = (
                    q_id,
                    selected_opt_id,
                    q_text,
                    selected_opt_text,
                )

                ans_url = f"{BASE_URL}/api/v1/tests/{test_id}/questions/{tq_id}/answer"
                self.session.put(
                    ans_url, json={"selected_option_id": selected_opt_id}, timeout=15
                )

            submit_url = f"{BASE_URL}/api/v1/tests/{test_id}/submit"
            sub_res = self.session.post(submit_url, json={}, timeout=15)

            if sub_res.status_code == 200 and sub_res.json().get("success"):
                sub_data = sub_res.json().get("data", {})
                resp_info = sub_data.get("response", {})
                score = resp_info.get("total_score", 0)
                passed = resp_info.get("passed", False)

                for qr in sub_data.get("question_responses", []):
                    tq_id = qr.get("test_question_id")
                    is_correct = qr.get("is_correct")
                    if tq_id in current_choices:
                        q_id, chosen_opt, q_text, opt_text = current_choices[tq_id]
                        if is_correct:
                            self.save_known_answer(q_id, chosen_opt)
                            self.save_text_answer(q_text, opt_text)
                        else:
                            if q_id not in self.wrong_attempts:
                                self.wrong_attempts[q_id] = set()
                            self.wrong_attempts[q_id].add(chosen_opt)

                if score == 100 or passed:
                    self.send_log(
                        f"🏆 تم اجتياز اختبار: {html.escape(test_title)} بنجاح"
                        f" ({score}%)!"
                    )
                    return True
            else:
                return False
        return False

    def finish_and_charge(self, processed_count: int):
        if processed_count > 0:
            db = load_all_data()
            uid = str(self.user_id)
            if uid in db["users"]:
                if not is_owner(self.user_id):
                    db["users"][uid]["points"] = max(0, db["users"][uid]["points"] - 1)
                db["users"][uid]["solved_chapters"] += processed_count
                db["users"][uid]["solved_accounts"] += 1
                save_all_data(db)

    def run_auto(self):
        if not self.login():
            return

        if self.mode == "one" and self.target_chapter is not None:
            curriculum = self.get_curriculum()
            all_chapters = [
                item
                for unit in curriculum
                for item in unit.get("items", [])
                if item.get("item_type") == "chapter"
            ]
            if 1 <= self.target_chapter <= len(all_chapters):
                ch = all_chapters[self.target_chapter - 1]
                ok = self.solve_chapter(ch["id"], ch.get("title", ""))
                if ok:
                    self.finish_and_charge(1)
                    self.send_log(f"🎉 تم إنجاز الفصل رقم ({self.target_chapter}) بنجاح!")
                else:
                    self.send_log(
                        f"⚠️ تعذر حل الفصل {self.target_chapter} (تأكد من إكمال الفصول"
                        " السابقة أولاً)."
                    )
            else:
                self.send_log("❌ رقم الفصل خارج النطاق (1 - 58).")
            return

        processed_count = 0
        while self.max_items is None or processed_count < self.max_items:
            curriculum = self.get_curriculum()
            next_item = None
            for unit in curriculum:
                for item in unit.get("items", []):
                    if item.get("is_unlocked") and not item.get("is_completed"):
                        next_item = item
                        break
                if next_item:
                    break

            if not next_item:
                self.send_log(
                    "🎉 مبروك! تم الانتهاء من جميع الشباتر والمراجعات والاختبارات"
                    f" المفتوحة بالكامل! (الإجمالي: {processed_count})"
                )
                break

            item_id = next_item["id"]
            item_type = next_item.get("item_type")
            title = next_item.get("title", "")

            if item_type == "chapter":
                success = self.solve_chapter(item_id, title)
            elif item_type == "review":
                success = self.complete_review(item_id, title)
            elif item_type == "test":
                passing = next_item.get("passing_score", 80)
                success = self.solve_test(item_id, title, passing_score=passing)
            else:
                break

            if not success:
                self.send_log(f"⚠️ توقف الحل عند: {html.escape(title)}")
                break

            processed_count += 1

        if self.max_items is not None and processed_count >= self.max_items:
            self.send_log(
                f"🎉 تم إنجاز العدد المطلوب بنجاح! (الإجمالي: {processed_count})"
            )

        self.finish_and_charge(processed_count)


# ==============================================================================
# لوحات الأزرار (نفس التصميم: اختيار الصف -> ثقافة مالية -> اليوزر -> الباسورد)
# ==============================================================================
def persistent_reply_kb(user_id: int):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if is_owner(user_id):
        markup.row(
            types.KeyboardButton("start"), types.KeyboardButton("⚙️ لوحة الأدمن")
        )
    else:
        markup.row(types.KeyboardButton("start"))
    return markup


def main_menu_kb(user_id: int):
    kb = types.InlineKeyboardMarkup()
    kb.row(types.InlineKeyboardButton("📚 تانية ثانوي", callback_data="grade_2"))
    kb.row(
        types.InlineKeyboardButton("📊 إحصائياتي", callback_data="my_stats"),
        types.InlineKeyboardButton(
            "🎟️ تفعيل برومو كود", callback_data="redeem_promo"
        ),
    )
    kb.row(types.InlineKeyboardButton("DEV 💲", url=DEV_URL))
    if is_owner(user_id):
        kb.row(
            types.InlineKeyboardButton("⚙️ لوحة الأدمن", callback_data="admin_panel")
        )
    return kb


def subject_menu_kb():
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton(
            "💼 الثقافة المالية (58 فصل)", callback_data="subj_finance"
        )
    )
    kb.row(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
    return kb


def solve_mode_kb():
    kb = types.InlineKeyboardMarkup()
    kb.row(types.InlineKeyboardButton("📚 فصل واحد", callback_data="mode_one"))
    kb.row(
        types.InlineKeyboardButton("📦 عدة فصول", callback_data="mode_range"),
        types.InlineKeyboardButton("🏁 كل الفصول", callback_data="mode_all"),
    )
    kb.row(types.InlineKeyboardButton("🔙 رجوع", callback_data="subj_finance"))
    return kb


def confirm_solve_kb():
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton(
            "🚀 بدء الحل التلقائي", callback_data="confirm_start"
        )
    )
    kb.row(types.InlineKeyboardButton("🛑 إلغاء", callback_data="back_main"))
    return kb


def admin_panel_kb():
    db = load_all_data()
    maint = db["settings"].get("maintenance", False)
    maint_btn = "🟢 إيقاف الصيانة" if maint else "🔴 تفعيل الصيانة"

    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("✅ فك حظر عضو", callback_data="adm_unban"),
        types.InlineKeyboardButton("🚫 حظر عضو", callback_data="adm_ban"),
    )
    kb.row(
        types.InlineKeyboardButton("🔍 فحص عضو", callback_data="adm_check_user"),
        types.InlineKeyboardButton(
            "💰 تعديل نقاط عضو", callback_data="adm_edit_pts"
        ),
    )
    kb.row(
        types.InlineKeyboardButton("🔄 تصفير عضو", callback_data="adm_reset_user"),
        types.InlineKeyboardButton("💬 رسالة لعضو", callback_data="adm_msg_user"),
    )
    kb.row(
        types.InlineKeyboardButton(
            "🗑️ حذف كود برومو", callback_data="adm_del_promo"
        ),
        types.InlineKeyboardButton(
            "🎟️ إنشاء كود برومو", callback_data="adm_create_promo"
        ),
    )
    kb.row(
        types.InlineKeyboardButton("📢 إذاعة للكل", callback_data="adm_broadcast"),
        types.InlineKeyboardButton("🎁 هدية للكل", callback_data="adm_gift_all"),
    )
    kb.row(
        types.InlineKeyboardButton(
            "🧹 حذف المحظورين", callback_data="adm_clear_banned"
        ),
        types.InlineKeyboardButton("🏆 المتصدرين", callback_data="adm_top"),
    )
    kb.row(
        types.InlineKeyboardButton(
            "🗑️ إزالة أدمن", callback_data="adm_del_admin"
        ),
        types.InlineKeyboardButton("👑 إضافة أدمن", callback_data="adm_add_admin"),
    )
    kb.row(
        types.InlineKeyboardButton("💾 نسخة احتياطية", callback_data="adm_backup"),
        types.InlineKeyboardButton(maint_btn, callback_data="adm_maint"),
    )
    kb.row(
        types.InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="back_main"),
        types.InlineKeyboardButton("🔄 تحديث القائمة", callback_data="admin_panel"),
    )
    return kb


def back_admin_kb():
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton(
            "🔙 رجوع للوحة الأدمن", callback_data="admin_panel"
        )
    )
    return kb


# ==============================================================================
# أوامر البداية والقوائم
# ==============================================================================
@bot.message_handler(commands=["start"])
@bot.message_handler(func=lambda m: m.text and m.text.strip().lower() == "start")
def cmd_start(message):
    uid = message.from_user.id
    USER_SESSIONS.pop(uid, None)
    get_user(uid, message.from_user.full_name)

    allowed, msg = check_access(uid)
    if not allowed:
        return bot.send_message(message.chat.id, msg)

    bot.send_message(message.chat.id, "⚡", reply_markup=persistent_reply_kb(uid))
    bot.send_message(
        message.chat.id,
        quote("👑 أهلاً بك!\n\nاختر الصف الدراسي للبدء:"),
        reply_markup=main_menu_kb(uid),
    )


@bot.message_handler(func=lambda m: m.text == "⚙️ لوحة الأدمن")
def msg_open_admin(message):
    uid = message.from_user.id
    if not is_owner(uid):
        return bot.send_message(message.chat.id, "⛔ هذه اللوحة لصانع البوت فقط!")
    USER_SESSIONS.pop(uid, None)
    db = load_all_data()
    header = (
        "⚙️ <b>لوحة تحكم صانع البوت</b>\n"
        f"👥 الأعضاء: <b>{len(db['users'])}</b> | "
        f"🎟️ الأكواد: <b>{len(db['promos'])}</b> | "
        f"🚫 المحظورين: <b>{sum(1 for u in db['users'].values() if u.get('banned'))}</b>"
    )
    bot.send_message(
        message.chat.id, quote(header), reply_markup=admin_panel_kb()
    )


# ==============================================================================
# معالجة ضغطات الأزرار (Callback Queries)
# ==============================================================================
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid = call.from_user.id
    cid = call.message.chat.id
    mid = call.message.message_id
    data = call.data

    if data == "back_main":
        USER_SESSIONS.pop(uid, None)
        bot.edit_message_text(
            quote("👑 أهلاً بك!\n\nاختر الصف الدراسي للبدء:"),
            cid,
            mid,
            reply_markup=main_menu_kb(uid),
        )
        return bot.answer_callback_query(call.id)

    if data == "grade_2":
        USER_SESSIONS[uid] = {"grade": "تانية ثانوي"}
        bot.edit_message_text(
            quote("✅ اخترت: تانية ثانوي\n\nاختر المادة:"),
            cid,
            mid,
            reply_markup=subject_menu_kb(),
        )
        return bot.answer_callback_query(call.id)

    if data == "subj_finance":
        allowed, _ = check_access(uid)
        if not allowed:
            return bot.answer_callback_query(call.id, "غير مسموح.", show_alert=True)
        user = get_user(uid)
        if user.get("points", 0) <= 0 and not is_owner(uid):
            return bot.answer_callback_query(
                call.id,
                "🔒 يجب تفعيل برومو كود أولاً للحصول على صلاحية الحل!",
                show_alert=True,
            )
        sess = USER_SESSIONS.setdefault(uid, {})
        sess["subject"] = "الثقافة المالية"
        sess["step"] = "waiting_student_id"
        bot.edit_message_text(
            quote(
                "✅ اخترت مادة: الثقافة المالية (58 فصل)\n\n📝 أرسل اليوزر (كود الحساب) الآن:"
            ),
            cid,
            mid,
        )
        return bot.answer_callback_query(call.id)

    if data == "mode_all":
        sess = USER_SESSIONS.setdefault(uid, {})
        sess.update({"mode": "all", "chapters_label": "1-58", "max_items": None})
        show_confirmation(cid, mid, uid, edit=True)
        return bot.answer_callback_query(call.id)

    if data == "mode_one":
        USER_SESSIONS.setdefault(uid, {})["step"] = "waiting_chapter_num"
        bot.edit_message_text(
            quote("📚 أرسل رقم الفصل الذي تريد حله (من 1 إلى 58):"), cid, mid
        )
        return bot.answer_callback_query(call.id)

    if data == "mode_range":
        USER_SESSIONS.setdefault(uid, {})["step"] = "waiting_chapter_range"
        bot.edit_message_text(
            quote("📦 أرسل عدد الفصول التي تريد حلها الآن (مثال: 10):"), cid, mid
        )
        return bot.answer_callback_query(call.id)

    if data == "confirm_start":
        allowed, _ = check_access(uid)
        if not allowed:
            return bot.answer_callback_query(call.id, "غير مسموح.", show_alert=True)
        user = get_user(uid)
        if user.get("points", 0) <= 0 and not is_owner(uid):
            return bot.answer_callback_query(
                call.id, "🔒 رصيدك 0! فعّل برومو كود أولاً.", show_alert=True
            )

        sess = USER_SESSIONS.pop(uid, {})
        diag_preview = check_network_diagnostics()
        bot.edit_message_text(
            quote(
                "⚡ جاري الاتصال بالمنصة وحل الثقافة المالية من ملف الإجابات تلقائياً...\n"
                f"{diag_preview}\n"
                "⏳ ستصلك التحديثات أولاً بأول هنا..."
            ),
            cid,
            mid,
        )
        bot.answer_callback_query(call.id)

        solver = AutoSolver(
            login_id=sess.get("student_id", ""),
            password=sess.get("password", ""),
            chat_id=cid,
            user_id=uid,
            mode=sess.get("mode", "all"),
            max_items=sess.get("max_items"),
            target_chapter=sess.get("target_chapter"),
        )
        threading.Thread(target=solver.run_auto, daemon=True).start()
        return

    if data == "my_stats":
        user = get_user(uid, call.from_user.full_name)
        txt = (
            "📊 <b>إحصائيات حسابك</b>\n\n"
            f"🆔 الآيدي: <code>{uid}</code>\n"
            f"💎 الرصيد المتاح: <b>{user.get('points', 0)}</b> محاولة\n"
            f"📚 الفصول المنجزة: <b>{user.get('solved_chapters', 0)}</b>\n"
            f"👤 الحسابات المحلولة: <b>{user.get('solved_accounts', 0)}</b>"
        )
        kb = types.InlineKeyboardMarkup()
        kb.row(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text(quote(txt), cid, mid, reply_markup=kb)
        return bot.answer_callback_query(call.id)

    if data == "redeem_promo":
        USER_SESSIONS[uid] = {"step": "waiting_promo_code"}
        bot.edit_message_text(
            quote("🎟️ أرسل كود البرومو الآن لتفعيل رصيد الحل:"), cid, mid
        )
        return bot.answer_callback_query(call.id)

    # ============================================================================
    # أزرار لوحة تحكم صانع البوت (OWNER_ID فقط)
    # ============================================================================
    if data == "admin_panel":
        if not is_owner(uid):
            return bot.answer_callback_query(
                call.id, "⛔ هذه اللوحة لصانع البوت فقط!", show_alert=True
            )
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        header = (
            "⚙️ <b>لوحة تحكم صانع البوت</b>\n"
            f"👥 الأعضاء: <b>{len(db['users'])}</b> | "
            f"🎟️ الأكواد: <b>{len(db['promos'])}</b> | "
            f"🚫 المحظورين: <b>{sum(1 for u in db['users'].values() if u.get('banned'))}</b>"
        )
        bot.edit_message_text(
            quote(header), cid, mid, reply_markup=admin_panel_kb()
        )
        return bot.answer_callback_query(call.id)

    if data.startswith("adm_"):
        if not is_owner(uid):
            return bot.answer_callback_query(
                call.id, "⛔ لصانع البوت فقط!", show_alert=True
            )

        if data == "adm_ban":
            USER_SESSIONS[uid] = {"step": "adm_ban"}
            bot.edit_message_text(
                quote("🚫 أرسل ID العضو الذي تريد حظره:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_unban":
            USER_SESSIONS[uid] = {"step": "adm_unban"}
            bot.edit_message_text(
                quote("✅ أرسل ID العضو لفك الحظر عنه:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_edit_pts":
            USER_SESSIONS[uid] = {"step": "adm_edit_pts"}
            bot.edit_message_text(
                quote(
                    "💰 أرسل ID العضو وعدد النقاط:\nمثال: <code>8980518728 5</code>"
                ),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_check_user":
            USER_SESSIONS[uid] = {"step": "adm_check_user"}
            bot.edit_message_text(
                quote("🔍 أرسل ID العضو لفحص بياناته:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_reset_user":
            USER_SESSIONS[uid] = {"step": "adm_reset_user"}
            bot.edit_message_text(
                quote("🔄 <b>تصفير بيانات عضو</b>\n\n✍️ أرسل ID العضو لتصفير نقاطه:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_msg_user":
            USER_SESSIONS[uid] = {"step": "adm_msg_user"}
            bot.edit_message_text(
                quote(
                    "💬 أرسل ID العضو ثم نص الرسالة:\nمثال: <code>8980518728 أهلاً"
                    " بك</code>"
                ),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_create_promo":
            USER_SESSIONS[uid] = {"step": "adm_create_promo"}
            bot.edit_message_text(
                quote(
                    "🎟️ <b>إنشاء كود برومو</b>\n\n"
                    "أرسل: <code>الكود النقاط عدد_الأشخاص</code>\n"
                    "• لشخص: <code>VIP1 1 1</code>\n"
                    "• لشخصين: <code>VIP2 1 2</code>\n"
                    "• لـ 100 شخص: <code>TEAM100 1 100</code>\n"
                    "• عشوائي: <code>AUTO 1 50</code>"
                ),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_del_promo":
            db = load_all_data()
            promos = db.get("promos", {})
            if not promos:
                return bot.answer_callback_query(
                    call.id, "📭 لا توجد أكواد حالياً.", show_alert=True
                )
            lines = ["🗑️ <b>أرسل اسم الكود لحذفه:</b>\n"] + [
                f"• <code>{c}</code> ({i['points']} نقطة | متبقي: {i['uses_left']})"
                for c, i in promos.items()
            ]
            USER_SESSIONS[uid] = {"step": "adm_del_promo"}
            bot.edit_message_text(
                quote("\n".join(lines)), cid, mid, reply_markup=back_admin_kb()
            )
        elif data == "adm_gift_all":
            USER_SESSIONS[uid] = {"step": "adm_gift_all"}
            bot.edit_message_text(
                quote("🎁 أرسل عدد النقاط للإهداء للجميع:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_broadcast":
            USER_SESSIONS[uid] = {"step": "adm_broadcast"}
            bot.edit_message_text(
                quote("📢 أرسل نص الإذاعة للكل:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_top":
            db = load_all_data()
            top = sorted(
                db["users"].items(),
                key=lambda x: x[1].get("solved_chapters", 0),
                reverse=True,
            )[:10]
            txt = (
                "🏆 <b>المتصدرين:</b>\n\n"
                + "\n".join(
                    f"{i}. {html.escape(u.get('name', ''))} (<code>{u_id}</code>) —"
                    f" <b>{u.get('solved_chapters', 0)}</b> فصل"
                    for i, (u_id, u) in enumerate(top, 1)
                )
                if top
                else "📭 لا يوجد أعضاء."
            )
            bot.edit_message_text(quote(txt), cid, mid, reply_markup=admin_panel_kb())
        elif data == "adm_clear_banned":
            db = load_all_data()
            banned = [u_id for u_id, u in db["users"].items() if u.get("banned")]
            for u_id in banned:
                del db["users"][u_id]
            save_all_data(db)
            return bot.answer_callback_query(
                call.id, f"🧹 تم حذف {len(banned)} عضو محظور.", show_alert=True
            )
        elif data == "adm_add_admin":
            USER_SESSIONS[uid] = {"step": "adm_add_admin"}
            bot.edit_message_text(
                quote("👑 أرسل ID العضو لإضافته:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_del_admin":
            USER_SESSIONS[uid] = {"step": "adm_del_admin"}
            bot.edit_message_text(
                quote("🗑️ أرسل ID الأدمن لإزالته:"),
                cid,
                mid,
                reply_markup=back_admin_kb(),
            )
        elif data == "adm_maint":
            db = load_all_data()
            db["settings"]["maintenance"] = not db["settings"].get(
                "maintenance", False
            )
            save_all_data(db)
            bot.edit_message_reply_markup(cid, mid, reply_markup=admin_panel_kb())
            return bot.answer_callback_query(
                call.id, "تم تحديث وضع الصيانة!", show_alert=True
            )
        elif data == "adm_backup":
            save_all_data(load_all_data())
            with open(CACHE_FILE, "rb") as doc:
                bot.send_document(
                    cid,
                    doc,
                    caption=(
                        "💾 نسخة احتياطية شاملة (الإجابات + الأعضاء + البرومو كود)."
                    ),
                )
        return bot.answer_callback_query(call.id)


def show_confirmation(cid, mid, uid, edit=True):
    sess = USER_SESSIONS.get(uid, {})
    summary = quote(
        "📝 راجع ثم أكد\n\n"
        f"👤 اليوزر: <code>{sess.get('student_id', '')}</code>\n"
        "🔑 كلمة المرور: ••••••••\n"
        "📚 المادة: الثقافة المالية\n"
        f"🎯 الفصول المطلوبة: {sess.get('chapters_label', '1-58')}"
    )
    if edit:
        bot.edit_message_text(summary, cid, mid, reply_markup=confirm_solve_kb())
    else:
        bot.send_message(cid, summary, reply_markup=confirm_solve_kb())


# ==============================================================================
# استقبال الرسائل النصية حسب الخطوة الحالية
# ==============================================================================
@bot.message_handler(func=lambda m: True)
def handle_text_steps(message):
    uid = message.from_user.id
    cid = message.chat.id
    text = (message.text or "").strip()
    sess = USER_SESSIONS.get(uid)

    if not sess or "step" not in sess:
        return

    step = sess["step"]

    # --- خطوات المستخدم (اليوزر -> كلمة المرور -> اختيار الحل) ---
    if step == "waiting_student_id":
        sess["student_id"] = text
        sess["step"] = "waiting_password"
        return bot.send_message(cid, quote("🔑 أرسل كلمة المرور:"))

    if step == "waiting_password":
        sess["password"] = text
        sess["step"] = None
        return bot.send_message(
            cid,
            quote(
                "✅ تم حفظ اليوزر وكلمة المرور لمادة الثقافة المالية!\n\nماذا تريد أن أحل؟"
            ),
            reply_markup=solve_mode_kb(),
        )

    if step == "waiting_chapter_num":
        if not text.isdigit():
            return bot.send_message(cid, "❌ أرسل رقماً صحيحاً فقط (مثال: 5).")
        num = int(text)
        sess.update({
            "mode": "one",
            "chapters_label": f"فصل {num}",
            "target_chapter": num,
            "max_items": 1,
            "step": None,
        })
        return show_confirmation(cid, None, uid, edit=False)

    if step == "waiting_chapter_range":
        if not text.isdigit():
            return bot.send_message(
                cid, "❌ أرسل رقماً صحيحاً لعدد الفصول (مثال: 10)."
            )
        count = int(text)
        sess.update({
            "mode": "range",
            "chapters_label": f"{count} فصول",
            "max_items": count,
            "step": None,
        })
        return show_confirmation(cid, None, uid, edit=False)

    if step == "waiting_promo_code":
        code = text.upper()
        db = load_all_data()
        user = get_user(uid)
        USER_SESSIONS.pop(uid, None)

        promo = db["promos"].get(code)
        if not promo:
            return bot.send_message(
                cid,
                quote("❌ كود البرومو غير صحيح أو تم حذفه!"),
                reply_markup=main_menu_kb(uid),
            )
        if code in user.get("used_promos", []):
            return bot.send_message(
                cid,
                quote("⚠️ لقد استخدمت هذا الكود من قبل!"),
                reply_markup=main_menu_kb(uid),
            )
        if promo["uses_left"] <= 0:
            return bot.send_message(
                cid,
                quote("❌ انتهى الحد الأقصى لعدد مستخدمي هذا الكود!"),
                reply_markup=main_menu_kb(uid),
            )

        reward = promo["points"]
        db["promos"][code]["uses_left"] -= 1
        db["users"][str(uid)]["points"] += reward
        db["users"][str(uid)]["used_promos"].append(code)
        save_all_data(db)

        return bot.send_message(
            cid,
            quote(
                f"🎉 تم تفعيل الكود <code>{code}</code> بنجاح!\n"
                f"➕ حصلت على <b>{reward}</b> محاولة حل."
            ),
            reply_markup=main_menu_kb(uid),
        )

    # --- خطوات صانع البوت ---
    if not is_owner(uid):
        return

    if step == "adm_ban":
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        if text not in db["users"] and text.isdigit():
            get_user(int(text))
            db = load_all_data()
        if text in db["users"]:
            db["users"][text]["banned"] = True
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"🚫 تم حظر العضو <code>{text}</code> بنجاح."),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_unban":
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        if text in db["users"]:
            db["users"][text]["banned"] = False
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"✅ تم فك الحظر عن العضو <code>{text}</code>."),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_edit_pts":
        parts = text.split()
        if len(parts) != 2 or not parts[1].lstrip("-").isdigit():
            return bot.send_message(cid, "❌ أرسل: <code>ID النقاط</code>")
        USER_SESSIONS.pop(uid, None)
        t_id, delta = parts[0], int(parts[1])
        db = load_all_data()
        if t_id not in db["users"] and t_id.isdigit():
            get_user(int(t_id))
            db = load_all_data()
        if t_id in db["users"]:
            db["users"][t_id]["points"] = max(0, db["users"][t_id]["points"] + delta)
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(
                f"✅ تم تعديل نقاط العضو <code>{t_id}</code> بمقدار <b>{delta}</b>."
            ),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_check_user":
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        u = db["users"].get(text)
        if not u:
            return bot.send_message(
                cid, quote("❌ العضو غير مسجل."), reply_markup=admin_panel_kb()
            )
        info = (
            "🔍 <b>بيانات العضو</b>\n\n"
            f"👤 الاسم: <b>{html.escape(u.get('name', ''))}</b>\n"
            f"🆔 الآيدي: <code>{text}</code>\n"
            f"💰 النقاط: <b>{u.get('points', 0)}</b>\n"
            f"🚫 الحالة: <b>{'محظور' if u.get('banned') else 'نشط'}</b>\n"
            f"📚 الفصول المحلولة: <b>{u.get('solved_chapters', 0)}</b>\n"
            f"🎟️ الأكواد: <code>{', '.join(u.get('used_promos', [])) or 'لا يوجد'}</code>"
        )
        return bot.send_message(cid, quote(info), reply_markup=admin_panel_kb())

    if step == "adm_reset_user":
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        if text in db["users"]:
            db["users"][text].update({
                "points": 0,
                "solved_chapters": 0,
                "solved_accounts": 0,
                "used_promos": [],
            })
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"✅ تم تصفير بيانات العضو <code>{text}</code> بنجاح."),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_msg_user":
        parts = text.split(maxsplit=1)
        if len(parts) < 2 or not parts[0].isdigit():
            return bot.send_message(cid, "❌ أرسل: <code>ID الرسالة</code>")
        USER_SESSIONS.pop(uid, None)
        try:
            bot.send_message(
                int(parts[0]),
                quote(f"📩 <b>رسالة من الإدارة:</b>\n\n{html.escape(parts[1])}"),
            )
            res_txt = f"✅ تم الإرسال إلى <code>{parts[0]}</code>."
        except Exception:
            res_txt = f"❌ تعذر الإرسال إلى <code>{parts[0]}</code>."
        return bot.send_message(cid, quote(res_txt), reply_markup=admin_panel_kb())

    if step == "adm_create_promo":
        parts = text.split()
        if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
            return bot.send_message(
                cid, "❌ الصيغة: <code>الكود النقاط العدد</code>"
            )
        USER_SESSIONS.pop(uid, None)
        code = parts[0].upper()
        if code == "AUTO":
            code = "ABN-" + "".join(
                random.choices(string.ascii_uppercase + string.digits, k=6)
            )
        pts, max_users = int(parts[1]), int(parts[2])
        db = load_all_data()
        db["promos"][code] = {"points": pts, "uses_left": max_users}
        save_all_data(db)
        return bot.send_message(
            cid,
            f"🎟️ الكود (اضغط للنسخ):\n<code>{code}</code>\n"
            f"💎 المحاولات: <b>{pts}</b> | 👥 العدد: <b>{max_users}</b>",
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_del_promo":
        USER_SESSIONS.pop(uid, None)
        code = text.upper()
        db = load_all_data()
        if code in db["promos"]:
            del db["promos"][code]
            save_all_data(db)
            txt = f"🗑️ تم حذف <code>{code}</code>."
        else:
            txt = "❌ الكود غير موجود."
        return bot.send_message(cid, quote(txt), reply_markup=admin_panel_kb())

    if step == "adm_gift_all":
        if not text.isdigit():
            return bot.send_message(cid, "❌ أرسل رقماً صحيحاً.")
        USER_SESSIONS.pop(uid, None)
        pts = int(text)
        db = load_all_data()
        for u_id in db["users"]:
            db["users"][u_id]["points"] += pts
        save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"🎁 تم توزيع <b>{pts}</b> نقطة للجميع!"),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_broadcast":
        USER_SESSIONS.pop(uid, None)
        db = load_all_data()
        sent = 0
        for u_id in list(db["users"].keys()):
            try:
                bot.send_message(int(u_id), quote(html.escape(text)))
                sent += 1
                time.sleep(0.05)
            except Exception:
                pass
        return bot.send_message(
            cid,
            quote(f"📢 تم الإرسال إلى <b>{sent}</b> عضو."),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_add_admin":
        if not text.isdigit():
            return bot.send_message(cid, "❌ أرسل ID صحيح.")
        USER_SESSIONS.pop(uid, None)
        new_adm = int(text)
        db = load_all_data()
        if new_adm not in db["admins"]:
            db["admins"].append(new_adm)
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"👑 تم إضافة <code>{new_adm}</code>."),
            reply_markup=admin_panel_kb(),
        )

    if step == "adm_del_admin":
        if not text.isdigit():
            return bot.send_message(cid, "❌ أرسل ID صحيح.")
        USER_SESSIONS.pop(uid, None)
        rem = int(text)
        db = load_all_data()
        if rem in db["admins"] and rem != OWNER_ID:
            db["admins"].remove(rem)
            save_all_data(db)
        return bot.send_message(
            cid,
            quote(f"🗑️ تم إزالة <code>{rem}</code>."),
            reply_markup=admin_panel_kb(),
        )


if __name__ == "__main__":
    print("🚀 البوت يعمل الآن بنجاح...")
    bot.infinity_polling(skip_pending=True)
