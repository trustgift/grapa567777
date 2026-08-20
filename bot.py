import asyncio
import concurrent.futures
import html
import json
import logging
import os
import re
import sys
import time
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Dict, List, Optional, Set

from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramRetryAfter
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    PasswordHashInvalidError,
    PhoneCodeExpiredError,
    PhoneCodeInvalidError,
    PhoneNumberInvalidError,
    SessionPasswordNeededError,
    AuthKeyUnregisteredError,
)

from telethon.tl import functions
from telethon.tl.types import PeerUser
import uuid
import traceback
import pymorphy3
from deepface import DeepFace

morph = pymorphy3.MorphAnalyzer()

# ============================================================
# CONFIG
# ============================================================


API_ID = 20734425
API_HASH = "f72fa8d1d63a8f984e47a115c76df123"
BOT_TOKEN = "8891161528:AAGCFbJmvonDHVU6fQ2SbYA1V7tDs6O3YGY"
ADMIN_ID = 8986358602
TARGET_CHAT_ID = 0

SESSION_NAME = "data/telethon_market_userbot"
SESSION_NAME = "data/telethon_market_userbot"

# Добавьте эти две строки:
import os
os.makedirs("data", exist_ok=True)

user_client = TelegramClient(SESSION_NAME, API_ID, API_HASH)


MONITOR_INTERVAL = 5

MONITOR_PAGE_LIMIT = 10

REQUEST_CONCURRENCY = 1

MONITOR_API_DELAY = 1.10

MONITOR_SEND_DELAY = 3.1

DEEPFACE_ENABLED = True
DEEPFACE_MAX_WORKERS = 1
DEEPFACE_SLOT_WAIT = 0.15
DEEPFACE_ACCESS_FILE = "data/deepface_access.json"

DEFAULT_MIN_PRICE = 0
DEFAULT_MAX_PRICE = 0

DEFAULT_USERNAME_MODE = "any"

SEND_EXISTING_ON_FIRST_SCAN = True

GIFTS_PER_PAGE = 8
REQUEST_PAGE_LIMIT = 50
MAX_MANUAL_PAGES = 30
MAX_MANUAL_PROFILE_CHECKS = 60
MAX_MANUAL_SEARCH_SECONDS = 180

OWNER_CACHE_FILE = "owner_cache.json"
SENT_GIFTS_FILE = "sent_gifts.json"
OWNER_CACHE_TTL = 7 * 24 * 60 * 60
PROFILE_SIGNAL_VERSION = 5

FEM_EMOJIS = {"💅", "🌸", "🎀", "💄", "👗", "🪞", "✨", "🧚‍♀️", "🧜‍♀️"}
FEM_PATTERNS = re.compile(r"\b(она|её|ей|she/her|she|her|студентка|мама|мамочка|девушка|жена|дочь|дочка|сестра|леди|girl|woman|female|lady|wife|mom|mommy)\b", re.IGNORECASE)
MALE_PATTERNS = re.compile(r"\b(он|его|ему|he/him|he|him|студент|папа|муж|парень|брат|boy|man|male|husband|dad)\b", re.IGNORECASE)

FEM_RU_NAMES = {
    "агата", "агаша", "алевтина", "альбина", "анфиса", "арина", "аринка",
    "белла", "богдана", "бронислава", "варвара", "василиса", "вася", "вера", "верочка",
    "вероника", "ника", "вика", "викуся", "виталина", "владислава",
    "галина", "галя", "глафира", "глория",
    "дарья", "даша", "дашенька", "дария", "даринка",
    "диана", "дина", "диночка", "доминика", "евгения", "женя", "женечка",
    "евдокия", "дуся", "екатерина", "катя", "катюша", "катенька", "катерина",
    "елена", "лена", "леночка", "алёна", "алена", "елена", "елизавета", "лиза", "лизавета", "бета",
    "ефросинья", "фросья", "жанна", "зинина", "зоя", "зайка", "злата",
    "ида", "изольда", "илона", "инга", "инна", "инночка", "ира", "ирина", "иришка",
    "исkra", "ия", "йолка",
    "кира", "кирочка", "кристина", "кристина", "крестина", "ксюша", "ксения", "ксю", "ксюша",
    "лада", "лариса", "ляля", "лари", "леся", "лидия", "лида", "лидка",
    "лилиана", "лилия", "лилия", "лили", "лиль", "любовь", "люба", "любаша", "любочка",
    "людмила", "люда", "людка", "майя", "маргарита", "рита", "марго", "риточка",
    "марина", "маришка", "мария", "маша", "машенька", "марья", "марьяна",
    "марта", "мелания", "милана", "мила", "милена", "мирослава",
    "надежда", "надя", "настюша", "наталья", "наташа", "натали", "ната", "натка",
    "нелли", "нива", "нина", "нинка", "нонна",
    "оксана", "ксюша", "олеся", "алесия", "оливия", "ольга", "оля", "оленька",
    "пелагея", "полина", "поля", "полинка", "прасковья", "пася",
    "раиса", "рима", "римма", "руслана", "русалина",
    "саломе", "светлана", "света", "светочка", "лана", "серафима", "сима",
    "слава", "снежана", "софья", "софия", "соня", "софийка", "софи", "стелла",
    "степанида", "стефа", "стеша", "таисия", "тая", "тама", "тамара", "тома",
    "татьяна", "таня", "танюша", "тата", "ульяна", "уля", "устинья", "устина",
    "фаина", "февронья", "федосья", "фея", "фатима", "хава", "хельга",
    "эвелина", "элина", "эля", "элла", "элеонора", "эмилия", "эстер", "эх",
    "яна", "янка", "ярослава", "ясмина", "ясминка"
}

# ==========================================
# 2. ЛАТИНИЦА, ТРАНСЛИТ И ЗАПАДНЫЕ ИМЕНА
# ==========================================
FEM_EN_NAMES = {
    "agata", "agafya", "alevtina", "albina", "anfisa", "arina", "arinka",
    "bella", "bogdana", "bronislava", "varvara", "vasilisa", "vera", "veronika", "nika", "vika",
    "vitalina", "vladislava", "galina", "galya", "glafira", "gloria",
    "darya", "dasha", "dariya", "darinka", "diana", "dina", "dominika",
    "evgeniya", "evgenia", "zhenya", "evdokiya",
    "ekaterina", "kate", "kati", "katy", "katya", "katerina", "catherine", "cathy", "katie",
    "elena", "lena", "alena", "alyona", "helen", "helena", "ellen",
    "elizaveta", "elizabeth", "elisabeth", "liza", "liz", "lizzy", "beth",
    "zhanna", "jeanne", "zoya", "zoyka", "zlata",
    "ida", "ilona", "inga", "inna", "ira", "irina", "irene",
    "kira", "kristina", "christina", "kristi", "ksyu", "ksenia", "ksenija", "kseniya", "xenia", "ksyusha",
    "lada", "larisa", "larissa", "lesya", "lidia", "lidiya", "lida",
    "liliana", "lilia", "liliya", "lili", "lily", "lyubov", "lyuba",
    "lyudmila", "lyuda", "maya", "margarita", "rita", "margo", "margot",
    "marina", "marisha", "mary", "maria", "mariya", "mariia", "marya", "masha", "mariana", "marianna",
    "melania", "milana", "mila", "milena", "miroslava",
    "nadezhda", "nadya", "nastya", "anastasiia", "anastasia", "stasy", "stasia", "nastya",
    "natalia", "natalya", "natasha", "nata", "natali", "nataly",
    "nelly", "nina", "ninok", "nonna",
    "oksana", "olesya", "olivia", "olya", "olga",
    "pelageya", "polina", "pauline", "polly", "paulina",
    "raisa", "rimma", "ruslana", "roxana",
    "salome", "svetlana", "sveta", "lana", "serafima", "snezhana",
    "sofia", "sophia", "sonya", "sofi", "sophie", "sofiya", "sofya", "stella",
    "stefaniya", "stephani", "stefi",
    "taisya", "taya", "tamara", "toma", "tanya", "tatiana", "tatyana", "tati", "taty",
    "uliana", "ulyana", "ulja", "ustinya",
    "faina", "fatima", "khava", "helga",
    "evelina", "elina", "elya", "ella", "eleonora", "emilia", "ester",
    "yana", "yaroslava", "yasmina", "yulia", "julia", "yuliya", "julie", "yulya",

    "emma", "mia", "chloe", "sara", "sarah", "anna", "anya", "ann", "annie", "jane",
    "alice", "alisa", "alicia", "alina", "alissa",
    "eva", "eve", "evelyn", "evangeline",
    "victoria", "viktoria", "viktorija", "tory", "tori",
    "daria", "dasha", "nina", "nadia", "nadya", "vera",
    "eva", "dina", "lana", "sara", "emma", "olivia", "mia", "chloe",
    "jessica", "jennifer", "amanda", "ashley", "nicole", "rachel", "laura", "megan",
    "brittany", "danielle", "amber", "stephanie", "rebecca", "sharon", "cynthia",
    "kathleen", "angela", "angelica", "angelina", "dorothy", "lisa", "michelle",
    "karen", "betty", "sandra", "donna", "carol", "ruth", "kimberly", "deborah",
    "shirley", "pamela", "melissa", "judith", "catherine", "patricia", "linda",
    "susan", "margaret", "nancy", "helen", "diane", "diana", "debra", "kathy",
    "theresa", "denise", "janet", "carolyn", "maria", "frances", "ann", "gloria",
    "teresa", "janice", "joyce", "rose", "marie", "kelly", "heather", "christine",
    "debbie", "doris", "angela", "martha", "brenda", "lori", "madison", "tiffany",
    "paula", "alexandra", "alexis", "kayla", "hannah", "abigail", "samantha",
    "isabella", "natalie", "grace", "sydney", "morgan", "jasmine", "chloe",
    "victoria", "riley", "skye", "sierra", "taylor", "hailey", "kennedy",

    "aigul", "aiza", "amina", "dilyara", "zarina", "zarema", "kamila", "kamilia",
    "leyla", "leila", "leysan", "madina", "maryam", "nailya", "nigina", "patimat",
    "ralina", "samira", "sumaya", "yasmina", "yasmila"
}

# ==========================================
# 3. УНИСЕКС ИМЕНА (Требуют особой логики)
# ==========================================
UNISEX_NAMES = {
    "саша", "аша", "шура", "alex", "sasha", "alexandra", "aleksandra", "aleks",
    "женя", "zhenya", "evgeny", "eugene",
    "валя", "валентина", "valya", "valentina", "val",
    "нива", "ника", "nika",
    "стася", "stasy", "stasia", "stanislav", "stanislava",
    "женя", "zhenya", "zheka",
    "саня", "sanya"
}

# ==========================================
# ИТОГОВЫЙ СЕТ ДЛЯ БЫСТРОГО ПОИСКА (O(1))
# ==========================================
FEMALE_NAMES_SET = FEM_RU_NAMES | FEM_EN_NAMES

FEM_USERNAME_PARTS = [
    "girl", "miss", "lady", "queen", "princess", "babe", "baby",
    "anya", "dasha", "nastya", "katya", "kati", "kate", "vika",
    "maria", "masha", "liza", "lizzy", "olya", "lena", "yulya",
    "tanya", "ira", "sveta", "ksyu", "polina", "alina", "alisa",
    "sonya", "sofia", "natasha", "diana", "margo", "nika"
]
EXPLICIT_FEMININE_PATTERNS = (
    r"(?<!\w)she\s*/\s*her(?!\w)",
    r"(?<!\w)она\s*/\s*(?:её|ее)(?!\w)",
    r"(?<!\w)(?:девушка|женщина|девочка|мама|мамочка|жена|сестра|дочь|дочка|леди)(?!\w)",
    r"(?<!\w)(?:girl|woman|female|lady|wife|mom|mommy|mother|sister|daughter|miss|mrs)(?!\w)",
)

# ============================================================
# LOGGING / GLOBALS
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("gift-parser")

def validate_config() -> None:
    errors = []
    if not isinstance(API_ID, int) or API_ID <= 0:
        errors.append("API_ID")
    if not API_HASH or API_HASH.startswith("ВСТАВЬ_"):
        errors.append("API_HASH")
    if not BOT_TOKEN or BOT_TOKEN.startswith("ВСТАВЬ_"):
        errors.append("BOT_TOKEN")
    if not isinstance(ADMIN_ID, int) or ADMIN_ID <= 0:
        errors.append("ADMIN_ID")
    if errors:
        raise SystemExit(
            "\nНе заполнены настройки: " + ", ".join(errors) +
            "\nЗаполни эти значения в локальном файле .env."
        )

validate_config()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
user_client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

BASE_GIFTS: List["BaseGift"] = []
BASE_GIFTS_BY_ID: Dict[int, "BaseGift"] = {}

USER_BLACKLISTS: Dict[int, Dict[str, str]] = {}
OWNER_CACHE: Dict[str, Dict[str, Any]] = {}

SENT_GIFTS: Dict[str, Dict[str, Any]] = {}

MONITOR_SETTINGS: Dict[str, Any] = {
    "enabled": False,
    "target_chat_id": TARGET_CHAT_ID,
    "min_price": DEFAULT_MIN_PRICE,
    "max_price": DEFAULT_MAX_PRICE,
    "username_mode": DEFAULT_USERNAME_MODE,
    "min_stars_level": 0,
    "max_stars_level": 0,
    "profile_signal_mode": "any",
    "model_ids": [],
}

monitor_task: Optional[asyncio.Task] = None
monitor_sender_task: Optional[asyncio.Task] = None
monitor_running = False
monitor_first_scan_done = False
monitor_progress_chat_id = 0
monitor_progress_message_id = 0
monitor_progress_last_edit = 0.0
monitor_lock = asyncio.Lock()
market_api_lock = asyncio.Lock()
monitor_send_lock = asyncio.Lock()
monitor_send_queue: asyncio.Queue = asyncio.Queue()
monitor_queued_slugs: Set[str] = set()
deepface_executor = concurrent.futures.ThreadPoolExecutor(
    max_workers=DEEPFACE_MAX_WORKERS,
    thread_name_prefix="deepface",
)
deepface_semaphore = asyncio.Semaphore(DEEPFACE_MAX_WORKERS)
last_market_api_request = 0.0
last_monitor_send = 0.0

USER_SELECTED_GIFT: Dict[int, int] = {}
USER_SEARCH_HISTORY: Dict[int, Dict[str, Any]] = {}
USER_LAST_RESULTS: Dict[int, List["MarketGift"]] = {}
USER_SETTINGS: Dict[int, Dict[str, Any]] = {}
OWNER_RESOLUTION_TASKS: Dict[tuple[int, bool], asyncio.Task] = {}
DEEPFACE_APPROVED_USERS: Set[int] = set()

session_alert_sent = False


# ============================================================
# DATA CLASSES
# ============================================================

@dataclass
class BaseGift:
    gift_id: int
    title: str
    stars: int
    availability_resale: int
    resell_min_stars: int
    sold_out: bool


@dataclass
class OwnerInfo:
    key: str
    label: str
    username: Optional[str] = None
    user_id: Optional[int] = None
    stars_level: Optional[int] = None
    profile_signal: str = "unknown"
    gender_score: int = 0

    @property
    def display(self) -> str:
        if self.username:
            return f"@{self.username}"
        return self.label


@dataclass
class MarketGift:
    title: str
    num: int
    slug: str
    price: int
    owner: OwnerInfo

    @property
    def link(self) -> str:
        return f"https://t.me/nft/{self.slug}"


# ============================================================
# FSM
# ============================================================

class AuthState(StatesGroup):
    waiting_phone = State()
    waiting_code = State()
    waiting_password = State()


class MonitorPriceState(StatesGroup):
    waiting_range = State()


class SellerRatingState(StatesGroup):
    waiting_range = State()


class BlacklistState(StatesGroup):
    waiting_owner = State()


# ============================================================
# JSON
# ============================================================

def load_json(path: str, default: Any) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path: str, data: Any) -> None:
    try:
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except Exception as e:
        log.error("Save JSON error %s: %s", path, e)


def load_owner_cache() -> Dict[str, Dict[str, Any]]:
    data = load_json(OWNER_CACHE_FILE, {})
    if not isinstance(data, dict):
        return {}
    result: Dict[str, Dict[str, Any]] = {}
    for k, v in data.items():
        if isinstance(v, dict):
            result[str(k)] = dict(v)
    return result


def save_owner_cache() -> None:
    save_json(OWNER_CACHE_FILE, OWNER_CACHE)


def load_sent_gifts() -> Dict[str, Dict[str, Any]]:
    data = load_json(SENT_GIFTS_FILE, {})
    if not isinstance(data, dict):
        return {}
    return {
        str(k): v if isinstance(v, dict) else {}
        for k, v in data.items()
    }


def save_sent_gifts() -> None:
    save_json(SENT_GIFTS_FILE, SENT_GIFTS)


def load_deepface_access() -> Set[int]:
    data = load_json(DEEPFACE_ACCESS_FILE, {})
    values = data.get("allowed_user_ids", []) if isinstance(data, dict) else []
    if not isinstance(values, list):
        return set()
    return {
        int(value)
        for value in values
        if str(value).isdigit() and int(value) > 0
    }


def save_deepface_access() -> None:
    os.makedirs(os.path.dirname(DEEPFACE_ACCESS_FILE), exist_ok=True)
    save_json(
        DEEPFACE_ACCESS_FILE,
        {"allowed_user_ids": sorted(DEEPFACE_APPROVED_USERS)},
    )


def save_monitor_settings() -> None:
    return


# ============================================================
# HELPERS
# ============================================================

def is_admin(user_id: Optional[int]) -> bool:
    return bool(user_id) and user_id == ADMIN_ID


def can_use_deepface(user_id: Optional[int]) -> bool:
    return bool(
        DEEPFACE_ENABLED
        and user_id
        and (is_admin(user_id) or user_id in DEEPFACE_APPROVED_USERS)
    )


def safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value) if value is not None else default
    except Exception:
        return default


def get_field(obj: Any, name: str, default: Any = None) -> Any:
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def extract_owner_id(raw_id: Any) -> Optional[int]:
    if raw_id is None:
        return None
    if isinstance(raw_id, int):
        return raw_id
    if isinstance(raw_id, PeerUser):
        return raw_id.user_id
    if hasattr(raw_id, "user_id"):
        value = safe_int(getattr(raw_id, "user_id"), 0)
        return value or None
    try:
        return int(raw_id)
    except Exception:
        return None


def result_users_by_id(result: Any) -> Dict[int, Any]:
    users: Dict[int, Any] = {}
    for user in get_field(result, "users", []) or []:
        user_id = safe_int(get_field(user, "id"), 0)
        if user_id:
            users[user_id] = user
    return users


def extract_stars_amount(value: Any) -> int:
    if value is None:
        return 0

    if isinstance(value, int):
        return value

    if isinstance(value, list):
        for item in value:
            amount = extract_stars_amount(item)
            if amount:
                return amount
        return 0

    amount = get_field(value, "amount")
    if amount is not None:
        return safe_int(amount)

    stars = get_field(value, "stars")
    if stars is not None:
        return safe_int(stars)

    return 0


def owner_blacklist_keys(owner: OwnerInfo) -> Set[str]:
    keys: Set[str] = set()

    if owner.user_id:
        keys.add(f"id:{owner.user_id}")

    if owner.username:
        keys.add(f"username:{owner.username.lower()}")

    if owner.key:
        keys.add(owner.key)

    return keys


def user_settings(user_id: int) -> Dict[str, Any]:
    if is_admin(user_id):
        return MONITOR_SETTINGS

    return USER_SETTINGS.setdefault(
        user_id,
        {
            "username_mode": DEFAULT_USERNAME_MODE,
            "min_stars_level": 0,
            "max_stars_level": 0,
            "profile_signal_mode": "any",
        },
    )


def user_blacklist(user_id: int) -> Dict[str, str]:
    return USER_BLACKLISTS.setdefault(user_id, {})


def is_owner_blacklisted(user_id: int, owner: OwnerInfo) -> bool:
    blacklist = user_blacklist(user_id)
    return any(key in blacklist for key in owner_blacklist_keys(owner))


def blacklist_owner(user_id: int, owner: OwnerInfo) -> None:
    display = owner.display
    blacklist = user_blacklist(user_id)

    for key in owner_blacklist_keys(owner):
        blacklist[key] = display


def get_target_chat_id() -> int:
    return safe_int(MONITOR_SETTINGS.get("target_chat_id"), 0)


def price_matches(price: int) -> bool:
    min_price = safe_int(MONITOR_SETTINGS.get("min_price"), 0)
    max_price = safe_int(MONITOR_SETTINGS.get("max_price"), 0)

    if min_price and price < min_price:
        return False
    if max_price and price > max_price:
        return False

    return True


def username_matches(owner: OwnerInfo) -> bool:
    mode = MONITOR_SETTINGS.get("username_mode", "any")
    if mode == "required":
        return bool(owner.username)
    return True


def stars_level_range_text(settings: Optional[Dict[str, Any]] = None) -> str:
    settings = settings or MONITOR_SETTINGS
    min_level = safe_int(settings.get("min_stars_level"), 0)
    max_level = safe_int(settings.get("max_stars_level"), 0)

    if min_level and max_level:
        return f"{min_level}—{max_level}"
    if max_level:
        return f"до {max_level}"
    if min_level:
        return f"от {min_level}"
    return "любой"


def seller_filters_match(
    owner: OwnerInfo,
    settings: Optional[Dict[str, Any]] = None,
) -> bool:
    settings = settings or MONITOR_SETTINGS
    min_level = safe_int(settings.get("min_stars_level"), 0)
    max_level = safe_int(settings.get("max_stars_level"), 0)
    if min_level or max_level:
        if owner.stars_level is None:
            return False
        if min_level and owner.stars_level < min_level:
            return False
        if max_level and owner.stars_level > max_level:
            return False

    profile_mode = settings.get("profile_signal_mode", "any")

    if profile_mode == "explicit" and owner.profile_signal not in ("explicit", "female"):
        return False

    if profile_mode == "female" and owner.profile_signal != "female":
        return False

    return True

def model_is_enabled(gift_id: int) -> bool:
    selected = {safe_int(x, 0) for x in (MONITOR_SETTINGS.get("model_ids") or [])}
    return gift_id in selected


def escape_text(value: Any) -> str:
    return html.escape(str(value or ""))


def is_cancel_message(message: Message) -> bool:
    command = (message.text or "").strip().split(maxsplit=1)[0].lower()
    return command.split("@", 1)[0] == "/cancel"


def alphabetic_base_gifts() -> List[BaseGift]:
    return sorted(
        BASE_GIFTS,
        key=lambda gift: gift.title.casefold(),
    )


def price_sorted_base_gifts() -> List[BaseGift]:
    return sorted(
        BASE_GIFTS,
        key=lambda gift: (
            gift.resell_min_stars or float("inf"),
            gift.title.casefold(),
        ),
    )


# ============================================================
# TELETHON CONNECTION / AUTH
# ============================================================

async def ensure_user_client_connected() -> None:
    if not user_client.is_connected():
        await user_client.connect()


async def is_user_client_authorized() -> bool:
    await ensure_user_client_connected()
    try:
        return await user_client.is_user_authorized()
    except (AuthKeyUnregisteredError, ValueError, ConnectionError) as e:
        log.warning("Session invalid or kicked: %s", e)
        return False


# ============================================================
# AUTH
# ============================================================

@dp.message(Command("add_session"))
async def add_session_command(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Только для администратора.")
        return

    if await is_user_client_authorized():
        await message.answer("✅ Сессия уже добавлена.")
        return

    await state.set_state(AuthState.waiting_phone)
    await message.answer(
        "📱 ДОБАВЛЕНИЕ TELEGRAM-СЕССИИ\n\n"
        "Введите номер телефона:\n"
        "Пример: +79991234567\n\n"
        "❌ Отмена — /cancel"
    )


@dp.message(AuthState.waiting_phone)
async def auth_phone(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return

    phone = (message.text or "").strip()
    if not phone.startswith("+"):
        phone = "+" + phone

    await ensure_user_client_connected()

    try:
        await user_client.send_code_request(phone)
        await state.update_data(phone=phone)
        await state.set_state(AuthState.waiting_code)
        await message.answer("✅ Код отправлен. Введите код из Telegram.")
    except PhoneNumberInvalidError:
        await message.answer("❌ Неверный номер.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(AuthState.waiting_code)
async def auth_code(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return

    code = "".join(ch for ch in (message.text or "").strip() if ch.isdigit())
    if len(code) < 4:
        await message.answer("❌ Код слишком короткий.")
        return

    data = await state.get_data()
    phone = data.get("phone")

    try:
        await user_client.sign_in(phone=phone, code=code)
        await state.clear()
        await finish_auth(message)
    except SessionPasswordNeededError:
        await state.set_state(AuthState.waiting_password)
        await message.answer("🔐 Введите пароль от 2FA.")
    except PhoneCodeInvalidError:
        await message.answer("❌ Неверный код.")
    except PhoneCodeExpiredError:
        await message.answer("❌ Код истёк. Начните заново: /add_session")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(AuthState.waiting_password)
async def auth_password(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return
 
    try:
        await user_client.sign_in(password=(message.text or "").strip())
        await state.clear()
        await finish_auth(message)
    except PasswordHashInvalidError:
        await message.answer("❌ Неверный пароль.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


async def finish_auth(message: Message):
    global session_alert_sent

    session_alert_sent = False

    me = await user_client.get_me()
    name = me.first_name or me.username or str(me.id)

    await message.answer(
        f"✅ Сессия добавлена!\n"
        f"👤 Аккаунт: {escape_text(name)}\n\n"
        f"Загружаю модели подарков..."
    )

    await load_base_gifts()

    await message.answer(
        f"✅ Готово!\n"
        f"📦 Моделей: {len(BASE_GIFTS)}\n\n"
        f"Нажмите /start"
    )


# ============================================================
# LOAD BASE GIFTS
# ============================================================

async def load_base_gifts() -> List[BaseGift]:
    global BASE_GIFTS, BASE_GIFTS_BY_ID

    log.info("Loading base Star Gifts...")

    try:
        await ensure_user_client_connected()

        if not await user_client.is_user_authorized():
            log.warning("User client not authorized")
            return []

        result = await user_client(
            functions.payments.GetStarGiftsRequest(hash=0)
        )

        raw_gifts = getattr(result, "gifts", []) or []
        log.info("Raw base gifts received: %s", len(raw_gifts))

        gifts: List[BaseGift] = []

        for raw in raw_gifts:
            gift_id = safe_int(get_field(raw, "id"))
            title = get_field(raw, "title")
            availability_resale = safe_int(
                get_field(raw, "availability_resale")
            )
            resell_min_stars = safe_int(
                get_field(raw, "resell_min_stars")
            )

            if not gift_id or not title or availability_resale <= 0:
                continue

            gifts.append(
                BaseGift(
                    gift_id=gift_id,
                    title=str(title),
                    stars=safe_int(get_field(raw, "stars")),
                    availability_resale=availability_resale,
                    resell_min_stars=resell_min_stars,
                    sold_out=bool(get_field(raw, "sold_out")),
                )
            )

        gifts.sort(
            key=lambda g: (
                g.resell_min_stars or 999999999,
                g.title.lower(),
            )
        )

        BASE_GIFTS = gifts
        BASE_GIFTS_BY_ID = {g.gift_id: g for g in gifts}

        log.info("Loaded %s marketplace gift models", len(gifts))
        return gifts

    except Exception as e:
        log.exception("Error loading gifts: %s", e)
        return []


async def ensure_models_loaded() -> None:
    if not BASE_GIFTS:
        await load_base_gifts()


# ============================================================
# MARKETPLACE RATE LIMITER
# ============================================================

async def pace_market_api() -> None:
    """Serialize marketplace requests and keep a steady request rate."""
    global last_market_api_request

    async with market_api_lock:
        now = asyncio.get_running_loop().time()
        wait_for = MONITOR_API_DELAY - (now - last_market_api_request)
        if wait_for > 0:
            await asyncio.sleep(wait_for)

        last_market_api_request = asyncio.get_running_loop().time()

# ============================================================
# ФУНКЦИИ СКОРИНГА ЖЕНСКОГО ПРОФИЛЯ
# ============================================================

def is_female_name(word: str) -> bool:
    if not word: return False
    w = word.lower()

    if w in UNISEX_NAMES:
        return False

    if w in FEMALE_NAMES_SET:
        return True

    parsed = morph.parse(w)[0]
    return "Name" in parsed.tag and "femn" in parsed.tag

def is_male_name(word: str) -> bool:
    if not word or word.lower() in UNISEX_NAMES:
        return False
    parsed = morph.parse(word)[0]
    return "Name" in parsed.tag and "masc" in parsed.tag

def has_feminine_verbs(text: str) -> bool:
    words = re.findall(r"\b[а-яё]+\b", text.lower())
    for w in words:
        parsed = morph.parse(w)[0]
        if "VERB" in parsed.tag or "GRND" in parsed.tag:
            if "femn" in parsed.tag and "past" in parsed.tag:
                return True
    return False

def _run_deepface_sync(img_path: str) -> Optional[int]:
    try:
        result = DeepFace.analyze(
            img_path,
            actions=['gender'],
            enforce_detection=False,
            detector_backend='opencv',
            silent=False
        )
        if isinstance(result, list) and len(result) > 0:
            res_dict = result[0]
        elif isinstance(result, dict):
            res_dict = result
        else:
            return 0

        woman_conf = res_dict.get('gender', {}).get('Woman', 0)

        if woman_conf > 75: return 50
        elif woman_conf > 50: return 35
        else: return -20
    except Exception as e:
        log.error(f"❌ Критическая ошибка DeepFace при обработке {img_path}: {e}")
        log.error(traceback.format_exc())
        return 0


async def run_deepface_if_available(img_path: str) -> tuple[int, bool]:
    if not DEEPFACE_ENABLED:
        return 0, False

    try:
        await asyncio.wait_for(
            deepface_semaphore.acquire(),
            timeout=DEEPFACE_SLOT_WAIT,
        )
    except asyncio.TimeoutError:
        log.debug("DeepFace is busy; photo analysis skipped for this profile.")
        return 0, False

    try:
        loop = asyncio.get_running_loop()
        score = await loop.run_in_executor(
            deepface_executor,
            _run_deepface_sync,
            img_path,
        )
        return safe_int(score, 0), True
    finally:
        deepface_semaphore.release()


async def calculate_gender_score(
    entity: Any,
    full_user: Any,
    analyze_photo: bool = False,
) -> tuple[bool, int, str, bool]:
    score = 0
    photo_analyzed = not analyze_photo or not DEEPFACE_ENABLED
    first_name = (getattr(entity, "first_name", "") or "").strip()
    last_name = (getattr(entity, "last_name", "") or "").strip()
    username = (getattr(entity, "username", "") or "").lower()
    bio = (getattr(full_user, "about", "") or "").lower()

    if is_male_name(first_name) or is_male_name(last_name): score -= 100

    if is_female_name(first_name): score += 50
    if is_female_name(last_name) or last_name.lower().endswith(("ова", "ева", "ина", "ая")): score += 30

    if bio:
        if MALE_PATTERNS.search(bio): score -= 100
        if FEM_PATTERNS.search(bio) or has_feminine_verbs(bio): score += 50
        if any(emoji in bio for emoji in FEM_EMOJIS): score += 20

    if any(k in username for k in FEM_USERNAME_PARTS):
        score += 20
    if (
        analyze_photo
        and DEEPFACE_ENABLED
        and (score <= -30 or not getattr(entity, "photo", None))
    ):
        photo_analyzed = True
    if (
        analyze_photo
        and DEEPFACE_ENABLED
        and score > -30
        and getattr(entity, "photo", None)
    ):
        tmp_path = f"tmp_avatar_{uuid.uuid4().hex}.jpg"
        try:
            await user_client.download_profile_photo(entity, file=tmp_path)
            if os.path.exists(tmp_path):
                photo_score, photo_analyzed = await run_deepface_if_available(
                    tmp_path
                )
                score += photo_score
        except Exception as e: log.error(f"Error downloading photo: {e}")
        finally:
            if os.path.exists(tmp_path): os.remove(tmp_path)

    is_female = score >= 50
    if is_female: signal = "female"
    elif FEM_PATTERNS.search(bio): signal = "explicit"
    else: signal = "unknown"

    return is_female, score, signal, photo_analyzed
# ============================================================
# OWNER RESOLUTION
# ============================================================

async def _resolve_owner_info(
    raw_gift: Any,
    owner_entity: Any = None,
    analyze_photo: bool = False,
) -> OwnerInfo:
    owner_id = extract_owner_id(get_field(raw_gift, "owner_id"))
    owner_name = get_field(raw_gift, "owner_name")

    if owner_id:
        cache_key = str(owner_id)
        cached = OWNER_CACHE.get(cache_key)

        photo_cache_ready = bool(
            not analyze_photo
            or not DEEPFACE_ENABLED
            or cached and cached.get("photo_analyzed") is True
        )
        cache_is_fresh = bool(
            cached
            and time.time() - float(cached.get("checked_at", 0) or 0)
            < OWNER_CACHE_TTL
            and "stars_rating_known" in cached
            and "profile_signal" in cached
            and safe_int(cached.get("profile_signal_version"), 0)
            == PROFILE_SIGNAL_VERSION
            and photo_cache_ready
        )

        if cache_is_fresh:
            username = cached.get("username") or None
            label = cached.get("label") or f"id:{owner_id}"
            key = (
                f"username:{username.lower()}"
                if username
                else f"id:{owner_id}"
            )
            return OwnerInfo(
                key=key,
                label=label,
                username=username,
                user_id=owner_id,
                stars_level=(
                    safe_int(cached.get("stars_level"), 0)
                    if cached.get("stars_rating_known")
                    else None
                ),
                profile_signal=str(cached.get("profile_signal", "unknown")),
                gender_score=safe_int(cached.get("gender_score"), 0)
            )

        try:
            await ensure_user_client_connected()

            entity = owner_entity
            if entity is None:
                await pace_market_api()
                entity = await user_client.get_entity(owner_id)

            await pace_market_api()
            full_result = await user_client(
                functions.users.GetFullUserRequest(entity)
            )
            full_user = get_field(full_result, "full_user")

            (
                is_female,
                gender_score,
                profile_signal,
                photo_analyzed,
            ) = await calculate_gender_score(
                entity,
                full_user,
                analyze_photo=analyze_photo,
            )

            stars_rating = get_field(full_user, "stars_rating")
            stars_rating_known = stars_rating is not None
            stars_level = (
                safe_int(get_field(stars_rating, "level"), 0)
                if stars_rating_known
                else None
            )

            username = getattr(entity, "username", None)
            first_name = getattr(entity, "first_name", None)
            last_name = getattr(entity, "last_name", None)

            name = " ".join(
                x for x in [first_name, last_name] if x
            ).strip()

            if username:
                label = f"@{username}"
                key = f"username:{username.lower()}"
            else:
                label = name or f"id:{owner_id}"
                key = f"id:{owner_id}"

            OWNER_CACHE[cache_key] = {
                "label": label,
                "username": username or "",
                "user_id": owner_id,
                "stars_rating_known": stars_rating_known,
                "stars_level": stars_level,
                "profile_signal": profile_signal,
                "gender_score": gender_score,
                "photo_analyzed": photo_analyzed,
                "profile_signal_version": PROFILE_SIGNAL_VERSION,
                "checked_at": time.time(),
            }
            save_owner_cache()

            return OwnerInfo(
                key=key,
                label=label,
                username=username,
                user_id=owner_id,
                stars_level=stars_level,
                profile_signal=profile_signal,
                gender_score=gender_score
            )

        except FloodWaitError as e:
            wait_time = int(e.seconds) + 1
            log.warning("FloodWait on owner resolve: %s sec", wait_time)
            await asyncio.sleep(wait_time)

            if cached:
                return OwnerInfo(
                    key=f"username:{str(cached.get('username')).lower()}" if cached.get("username") else f"id:{owner_id}",
                    label=cached.get("label") or f"id:{owner_id}",
                    username=cached.get("username") or None,
                    user_id=owner_id,
                    stars_level=safe_int(cached.get("stars_level"), 0) if cached.get("stars_rating_known") else None,
                    profile_signal=str(cached.get("profile_signal", "unknown")),
                    gender_score=safe_int(cached.get("gender_score"), 0)
                )
            return OwnerInfo(key=f"id:{owner_id}", label=f"id:{owner_id}", username=None, user_id=owner_id, stars_level=None, profile_signal="unknown")

        except Exception as e:
            log.debug("Owner resolve failed for %s: %s", owner_id, e)
            return OwnerInfo(key=f"id:{owner_id}", label=f"id:{owner_id}", username=None, user_id=owner_id, stars_level=None, profile_signal="unknown")

    if owner_name:
        return OwnerInfo(key=f"name:{str(owner_name).lower()}", label=str(owner_name), username=None, user_id=None)

    return OwnerInfo(key="unknown", label="не указан", username=None, user_id=None)


async def resolve_owner_info(
    raw_gift: Any,
    owner_entity: Any = None,
    analyze_photo: bool = False,
) -> OwnerInfo:
    owner_id = extract_owner_id(get_field(raw_gift, "owner_id"))
    if not owner_id:
        return await _resolve_owner_info(
            raw_gift,
            owner_entity,
            analyze_photo,
        )

    task_key = (owner_id, bool(analyze_photo and DEEPFACE_ENABLED))
    task = OWNER_RESOLUTION_TASKS.get(task_key)
    if task is None or task.done():
        task = asyncio.create_task(
            _resolve_owner_info(
                raw_gift,
                owner_entity,
                analyze_photo,
            )
        )
        OWNER_RESOLUTION_TASKS[task_key] = task
        task.add_done_callback(
            lambda done_task, key=task_key: (
                OWNER_RESOLUTION_TASKS.pop(key, None)
                if OWNER_RESOLUTION_TASKS.get(key) is done_task
                else None
            )
        )

    try:
        return await asyncio.shield(task)
    finally:
        if task.done() and OWNER_RESOLUTION_TASKS.get(task_key) is task:
            OWNER_RESOLUTION_TASKS.pop(task_key, None)

# ============================================================
# MARKETPLACE API
# ============================================================

async def get_resale_page(
    gift_id: int,
    offset: str = "",
    limit: int = REQUEST_PAGE_LIMIT,
    sort_by_price: bool = False,
):
    while True:
        try:
            await pace_market_api()

            try:
                return await user_client(
                    functions.payments.GetResaleStarGiftsRequest(
                        gift_id=gift_id,
                        offset=offset,
                        limit=limit,
                        sort_by_price=sort_by_price,
                        sort_by_num=False,
                        stars_only=True,
                        for_craft=False,
                    )
                )

            except TypeError as e:
                if (
                    "stars_only" in str(e)
                    or "for_craft" in str(e)
                ):
                    log.warning(
                        "Old Telethon GetResaleStarGiftsRequest signature; "
                        "retrying without newer flags."
                    )

                    return await user_client(
                        functions.payments.GetResaleStarGiftsRequest(
                            gift_id=gift_id,
                            offset=offset,
                            limit=limit,
                            sort_by_price=sort_by_price,
                            sort_by_num=False,
                        )
                    )

                raise

        except FloodWaitError as e:
            wait_time = int(e.seconds) + 1
            log.warning(
                "FloodWait on resale request: %s sec",
                wait_time,
            )
            await asyncio.sleep(wait_time)


async def find_market_gifts(
    user_id: int,
    gift_id: int,
    min_price: int,
    max_price: int,
    need: int = 10,
    skip_slugs: Optional[Set[str]] = None,
    max_pages: int = MAX_MANUAL_PAGES,
    sort_by_price: bool = True,
    progress_callback: Optional[
        Callable[[int, int, int], Awaitable[None]]
    ] = None,
    scanned_slugs: Optional[Set[str]] = None,
    search_meta: Optional[Dict[str, Any]] = None,
) -> List[MarketGift]:
    found: List[MarketGift] = []
    skip_slugs = skip_slugs or set()
    if scanned_slugs is None:
        scanned_slugs = set()
    if search_meta is None:
        search_meta = {}
    search_meta.update(can_continue=False, stop_reason="completed")

    offset = ""
    pages = 0
    checked_profiles = 0
    search_started_at = asyncio.get_running_loop().time()

    while len(found) < need and pages < max_pages:
        if (
            asyncio.get_running_loop().time() - search_started_at
            >= MAX_MANUAL_SEARCH_SECONDS
        ):
            search_meta.update(can_continue=True, stop_reason="time_limit")
            if progress_callback:
                await progress_callback(pages, checked_profiles, len(found))
            return found

        pages += 1

        result = await get_resale_page(
            gift_id=gift_id,
            offset=offset,
            limit=REQUEST_PAGE_LIMIT,
            sort_by_price=sort_by_price,
        )

        raw_gifts = getattr(result, "gifts", []) or []
        users_by_id = result_users_by_id(result)

        if not raw_gifts:
            search_meta.update(can_continue=False, stop_reason="market_end")
            break

        for raw in raw_gifts:
            slug = get_field(raw, "slug")

            if not slug:
                continue

            slug = str(slug)

            if slug in skip_slugs or slug in scanned_slugs:
                continue

            scanned_slugs.add(slug)

            price = extract_stars_amount(
                get_field(raw, "resell_amount")
            )

            if price < min_price:
                continue

            if max_price and price > max_price:
                continue

            base = BASE_GIFTS_BY_ID.get(gift_id)
            base_title = base.title if base else "Gift"

            if checked_profiles >= MAX_MANUAL_PROFILE_CHECKS:
                scanned_slugs.discard(slug)
                search_meta.update(
                    can_continue=True,
                    stop_reason="profile_limit",
                )
                if progress_callback:
                    await progress_callback(pages, checked_profiles, len(found))
                return found


            if (
                asyncio.get_running_loop().time() - search_started_at
                >= MAX_MANUAL_SEARCH_SECONDS
            ):
                scanned_slugs.discard(slug)
                search_meta.update(can_continue=True, stop_reason="time_limit")
                if progress_callback:
                    await progress_callback(pages, checked_profiles, len(found))
                return found

            owner_id = extract_owner_id(get_field(raw, "owner_id"))
            elapsed = asyncio.get_running_loop().time() - search_started_at
            remaining = MAX_MANUAL_SEARCH_SECONDS - elapsed
            if remaining <= 0:
                scanned_slugs.discard(slug)
                search_meta.update(can_continue=True, stop_reason="time_limit")
                return found

            try:
                owner = await asyncio.wait_for(
                    resolve_owner_info(
                        raw,
                        users_by_id.get(owner_id) if owner_id else None,
                        analyze_photo=(
                            can_use_deepface(user_id)
                            and
                            user_settings(user_id).get("profile_signal_mode")
                            == "female"
                        ),
                    ),
                    timeout=min(30.0, remaining),
                )
            except asyncio.TimeoutError:
                checked_profiles += 1
                if progress_callback:
                    await progress_callback(
                        pages, checked_profiles, len(found)
                    )
                continue
            checked_profiles += 1

            if progress_callback and (
                checked_profiles == 1 or checked_profiles % 5 == 0
            ):
                await progress_callback(pages, checked_profiles, len(found))

            if is_owner_blacklisted(user_id, owner):
                continue

            if not seller_filters_match(owner, user_settings(user_id)):
                continue

            found.append(
                MarketGift(
                    title=str(
                        get_field(raw, "title") or base_title
                    ),
                    num=safe_int(get_field(raw, "num")),
                    slug=slug,
                    price=price,
                    owner=owner,
                )
            )

            if len(found) >= need:
                search_meta.update(can_continue=False, stop_reason="target_reached")
                return found

        offset = getattr(result, "next_offset", "") or ""

        if not offset:
            search_meta.update(can_continue=False, stop_reason="market_end")
            break

        if progress_callback:
            await progress_callback(pages, checked_profiles, len(found))

    if pages >= max_pages and offset:
        search_meta.update(can_continue=True, stop_reason="page_limit")
    return found


# ============================================================
# MONITORING
# ============================================================

async def get_monitor_models() -> List[BaseGift]:
    await ensure_models_loaded()

    selected = {safe_int(x, 0) for x in (MONITOR_SETTINGS.get("model_ids") or [])}

    if not selected:
        return []

    return [
        gift
        for gift in BASE_GIFTS
        if gift.gift_id in selected
        and gift.availability_resale > 0
    ]


async def send_monitor_gift(
    market_gift: MarketGift,
    base_gift: BaseGift,
) -> bool:
    global last_monitor_send

    target_chat_id = get_target_chat_id()

    if not target_chat_id:
        log.warning(
            "Monitor cannot send notifications: target chat is not set."
        )
        return False

    owner = market_gift.owner

    username_line = (
        f"👤 <b>Владелец:</b> @{escape_text(owner.username)}"
        if owner.username
        else "👤 <b>Владелец:</b> без username"
    )

    profile_line = ""
    if owner.username:
        profile_line = (
            f'\n🔎 <a href="https://t.me/'
            f'{escape_text(owner.username)}">Профиль</a>'
        )

    rating_line = (
        f"\n⭐ <b>Уровень продавца:</b> {owner.stars_level}"
        if owner.stars_level is not None
        else "\n⭐ <b>Уровень продавца:</b> неизвестен"
    )
    signal_line = (
        f"\n🌸 <b>Совпадение профиля:</b> {owner.gender_score}"
        if owner.profile_signal == "female"
        else ""
    )

    num_line = (
        f"\n🔢 <b>Номер:</b> #{market_gift.num}"
        if market_gift.num
        else ""
    )

    text = (
        "🚨 <b>НОВЫЙ NFT-ПОДАРОК</b>\n\n"
        f"🎁 <b>{escape_text(market_gift.title)}</b>"
        f"{num_line}\n"
        f"💰 <b>Цена:</b> {market_gift.price} ⭐\n"
        f"📦 <b>Модель:</b> {escape_text(base_gift.title)}\n"
        f"{username_line}"
        f"{profile_line}"
        f"{rating_line}"
        f"{signal_line}\n\n"
        f'🔗 <a href="{escape_text(market_gift.link)}">'
        f"Открыть подарок</a>"
    )

    async with monitor_send_lock:
        elapsed = time.monotonic() - last_monitor_send
        wait_before_send = MONITOR_SEND_DELAY - elapsed
        if wait_before_send > 0:
            await asyncio.sleep(wait_before_send)

        for attempt in range(1, 4):
            try:
                await bot.send_message(
                    target_chat_id,
                    text,
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                )
                last_monitor_send = time.monotonic()
                return True

            except TelegramRetryAfter as error:
                retry_after = max(1, int(error.retry_after)) + 1
                log.warning(
                    "Monitor chat flood control for %s | retry=%s/3 | wait=%ss",
                    market_gift.slug,
                    attempt,
                    retry_after,
                )
                await asyncio.sleep(retry_after)

            except Exception as error:
                log.error(
                    "Failed to send monitor notification for %s: %s",
                    market_gift.slug,
                    error,
                )
                return False

        log.error(
            "Monitor notification skipped after flood retries: %s",
            market_gift.slug,
        )
        return False


async def monitor_sender_loop() -> None:
    log.info("Monitor sender started.")

    try:
        while True:
            market_gift, base_gift = await monitor_send_queue.get()
            slug = market_gift.slug

            try:
                sent = await send_monitor_gift(market_gift, base_gift)
                if sent:
                    SENT_GIFTS[slug] = {
                        "title": market_gift.title,
                        "price": market_gift.price,
                        "owner": market_gift.owner.display,
                        "gift_id": base_gift.gift_id,
                    }
                    save_sent_gifts()
            except asyncio.CancelledError:
                raise
            except Exception as error:
                log.exception(
                    "Monitor sender error for %s: %s",
                    slug,
                    error,
                )
            finally:
                monitor_queued_slugs.discard(slug)
                monitor_send_queue.task_done()

    except asyncio.CancelledError:
        log.info(
            "Monitor sender cancelled with %s notifications queued.",
            monitor_send_queue.qsize(),
        )
        raise


def queue_monitor_gift(
    market_gift: MarketGift,
    base_gift: BaseGift,
) -> bool:
    slug = market_gift.slug
    if slug in monitor_queued_slugs:
        return False

    sent_record = SENT_GIFTS.get(slug)
    if sent_record and not sent_record.get("baseline"):
        return False

    monitor_queued_slugs.add(slug)
    monitor_send_queue.put_nowait((market_gift, base_gift))
    return True


async def update_monitor_progress_message(
    text: str,
    *,
    force: bool = False,
) -> None:
    global monitor_progress_message_id
    global monitor_progress_last_edit

    now = time.monotonic()
    if not force and now - monitor_progress_last_edit < 2.0:
        return

    chat_id = monitor_progress_chat_id or ADMIN_ID
    if not chat_id:
        return

    try:
        if monitor_progress_message_id:
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=monitor_progress_message_id,
                text=text,
                parse_mode="HTML",
            )
        else:
            message = await bot.send_message(
                chat_id,
                text,
                parse_mode="HTML",
            )
            monitor_progress_message_id = message.message_id
        monitor_progress_last_edit = now
    except Exception as error:
        if "message is not modified" in str(error).lower():
            return
        log.debug("Monitor progress message update failed: %s", error)
        try:
            message = await bot.send_message(
                chat_id,
                text,
                parse_mode="HTML",
            )
            monitor_progress_message_id = message.message_id
            monitor_progress_last_edit = now
        except Exception as send_error:
            log.warning(
                "Monitor progress message send failed: %s",
                send_error,
            )


async def process_monitor_model(
    base_gift: BaseGift,
    first_scan: bool,
) -> Dict[str, Any]:
    sent_count = 0
    recent_count = 0
    unique_count = 0
    model_started_at = time.monotonic()

    try:
        log.info(
            "Monitor fetch started | model=%s | gift_id=%s",
            base_gift.title,
            base_gift.gift_id,
        )
        recent_result = await get_resale_page(
            gift_id=base_gift.gift_id,
            offset="",
            limit=MONITOR_PAGE_LIMIT,
            sort_by_price=False,
        )

        recent_gifts = getattr(recent_result, "gifts", []) or []
        recent_count = len(recent_gifts)

        raw_gifts: List[Any] = []
        cycle_slugs: Set[str] = set()
        for raw in recent_gifts:
            slug = str(get_field(raw, "slug") or "")
            if not slug or slug in cycle_slugs:
                continue
            cycle_slugs.add(slug)
            raw_gifts.append(raw)
        unique_count = len(raw_gifts)

        users_by_id = result_users_by_id(recent_result)

        log.info(
            "Monitor fetch finished | model=%s | recent=%s | unique=%s | elapsed=%.1fs",
            base_gift.title,
            recent_count,
            len(raw_gifts),
            time.monotonic() - model_started_at,
        )

        for raw in raw_gifts:
            slug = get_field(raw, "slug")

            if not slug:
                continue

            slug = str(slug)

            sent_record = SENT_GIFTS.get(slug)
            if sent_record and not sent_record.get("baseline"):
                continue

            price = extract_stars_amount(
                get_field(raw, "resell_amount")
            )

            if not price_matches(price):
                continue

            owner_id = extract_owner_id(get_field(raw, "owner_id"))
            owner = await resolve_owner_info(
                raw,
                users_by_id.get(owner_id) if owner_id else None,
                analyze_photo=(
                    MONITOR_SETTINGS.get("profile_signal_mode") == "female"
                ),
            )

            if not username_matches(owner):
                continue

            if is_owner_blacklisted(ADMIN_ID, owner):
                continue

            if not seller_filters_match(owner):
                continue

            market_gift = MarketGift(
                title=str(
                    get_field(raw, "title")
                    or base_gift.title
                ),
                num=safe_int(get_field(raw, "num")),
                slug=slug,
                price=price,
                owner=owner,
            )

            if first_scan and not SEND_EXISTING_ON_FIRST_SCAN:
                SENT_GIFTS[slug] = {
                    "title": market_gift.title,
                    "price": market_gift.price,
                    "owner": market_gift.owner.display,
                    "baseline": True,
                }
                continue

            queued = queue_monitor_gift(
                market_gift,
                base_gift,
            )

            if queued:
                sent_count += 1

    except FloodWaitError as e:
        wait_time = int(e.seconds) + 1
        log.warning(
            "FloodWait in monitor for %s: %s sec",
            base_gift.title,
            wait_time,
        )
        await asyncio.sleep(wait_time)

    except Exception as e:
        log.exception(
            "Monitor model error %s (%s): %s",
            base_gift.title,
            base_gift.gift_id,
            e,
        )

    log.info(
        "Monitor model finished | model=%s | sent=%s | elapsed=%.1fs",
        base_gift.title,
        sent_count,
        time.monotonic() - model_started_at,
    )
    return {
        "sent": sent_count,
        "recent": recent_count,
        "unique": unique_count,
        "elapsed": time.monotonic() - model_started_at,
    }


async def monitor_cycle(
    first_scan: bool = False,
    cycle_number: int = 1,
) -> int:
    async with monitor_lock:
        models = await get_monitor_models()

        if not models:
            log.info("Monitor: no models selected. Waiting for admin selection.")
            return 0

        cycle_started_at = time.monotonic()
        log.info(
            "Monitor cycle started | models=%s | first_scan=%s | expected_api_requests=%s",
            len(models),
            first_scan,
            len(models),
        )
        await update_monitor_progress_message(
            "📡 <b>АВТОМОНИТОРИНГ</b>\n\n"
            f"🔄 Цикл: <b>#{cycle_number}</b>\n"
            f"🎁 Моделей: <b>{len(models)}</b>\n"
            f"🌐 API-запросов: <b>до {len(models)}</b>\n"
            "⏳ Подготавливаю первый запрос...\n\n"
            + (
                "ℹ️ Первый цикл создаёт базовую точку и не отправляет старые лоты."
                if first_scan and not SEND_EXISTING_ON_FIRST_SCAN
                else "Проверяю 10 последних лотов каждой модели."
            ),
            force=True,
        )

        total_sent = 0
        processed_models = 0

        for index, model in enumerate(models, 1):
            if not MONITOR_SETTINGS.get("enabled"):
                break

            try:
                model_started_at = time.monotonic()
                log.info(
                    "Monitor progress | model=%s/%s | name=%s | sent_total=%s",
                    index,
                    len(models),
                    model.title,
                    total_sent,
                )
                stats = await process_monitor_model(
                    model,
                    first_scan,
                )
                processed_models = index
                sent = safe_int(stats.get("sent"), 0)
                total_sent += sent

                if sent:
                    save_sent_gifts()
                    log.info(
                        "Monitor: %s/%s | %s | sent=%s",
                        index,
                        len(models),
                        model.title,
                        sent,
                    )

                log.info(
                    "Monitor progress finished | model=%s/%s | name=%s | sent=%s | elapsed=%.1fs",
                    index,
                    len(models),
                    model.title,
                    sent,
                    time.monotonic() - model_started_at,
                )

                cycle_elapsed = time.monotonic() - cycle_started_at
                average_model_time = cycle_elapsed / index
                eta_seconds = max(
                    0,
                    int(average_model_time * (len(models) - index)),
                )
                progress_percent = int(index * 100 / len(models))
                filled = min(10, int(index * 10 / len(models)))
                progress_bar = "█" * filled + "░" * (10 - filled)
                await update_monitor_progress_message(
                    "📡 <b>АВТОМОНИТОРИНГ</b>\n\n"
                    f"🔄 Цикл: <b>#{cycle_number}</b>\n"
                    f"{progress_bar} <b>{progress_percent}%</b>\n"
                    f"🎁 Модель: <b>{index}/{len(models)}</b> — "
                    f"{escape_text(model.title)}\n\n"
                    f"🕒 Последние: <b>{safe_int(stats.get('recent'), 0)}</b>\n"
                    f"📥 Добавлено в очередь: <b>{total_sent}</b>\n"
                    f"📤 Ожидает отправки: <b>{monitor_send_queue.qsize()}</b>\n\n"
                    f"⏱ Прошло: <b>{int(cycle_elapsed)} сек.</b>\n"
                    f"⌛ Осталось примерно: <b>{eta_seconds} сек.</b>",
                )

                await asyncio.sleep(0.05)

            except asyncio.CancelledError:
                raise
            except Exception as e:
                log.exception(
                    "Monitor queue error for %s (%s): %s",
                    model.title,
                    model.gift_id,
                    e,
                )

        log.info(
            "Monitor cycle finished | models=%s | sent=%s | elapsed=%.1fs",
            processed_models,
            total_sent,
            time.monotonic() - cycle_started_at,
        )
        cycle_elapsed = int(time.monotonic() - cycle_started_at)
        await update_monitor_progress_message(
            "✅ <b>ЦИКЛ МОНИТОРИНГА ЗАВЕРШЁН</b>\n\n"
            f"🔄 Цикл: <b>#{cycle_number}</b>\n"
            f"🎁 Проверено моделей: <b>{processed_models}/{len(models)}</b>\n"
            f"📥 Добавлено в очередь: <b>{total_sent}</b>\n"
            f"📤 Ожидает отправки: <b>{monitor_send_queue.qsize()}</b>\n"
            f"⏱ Время цикла: <b>{cycle_elapsed} сек.</b>\n\n"
            f"Следующая проверка через {max(5, MONITOR_INTERVAL)} сек.",
            force=True,
        )
        return total_sent


async def monitor_loop() -> None:
    global monitor_running
    global monitor_first_scan_done

    monitor_running = True
    monitor_first_scan_done = False

    log.info(
        "Monitor started: cycle_pause=%ss, api_delay=%.2fs, models=%s, max_price=%s, username_mode=%s",
        MONITOR_INTERVAL,
        MONITOR_API_DELAY,
        len(await get_monitor_models()),
        MONITOR_SETTINGS.get("max_price"),
        MONITOR_SETTINGS.get("username_mode"),
    )

    cycle_number = 0

    try:
        while MONITOR_SETTINGS.get("enabled"):
            cycle_number += 1
            first_scan = not monitor_first_scan_done

            selected_models = MONITOR_SETTINGS.get("model_ids") or []
            if not selected_models:
                MONITOR_SETTINGS["enabled"] = False
                save_monitor_settings()
                log.info("Monitor stopped: no models selected.")
                break

            log.info(
                "Monitor loop cycle #%s starting",
                cycle_number,
            )
            sent = await monitor_cycle(
                first_scan=first_scan,
                cycle_number=cycle_number,
            )

            monitor_first_scan_done = True

            if sent:
                log.info(
                    "Monitor cycle finished: sent=%s",
                    sent,
                )

            sleep_seconds = max(5, MONITOR_INTERVAL)
            log.info(
                "Monitor loop cycle #%s complete | sent=%s | next_cycle_in=%ss",
                cycle_number,
                sent,
                sleep_seconds,
            )
            await asyncio.sleep(sleep_seconds)

    except asyncio.CancelledError:
        log.info("Monitor task cancelled.")
        raise

    except Exception as e:
        log.exception(
            "Monitor loop crashed: %s",
            e,
        )

    finally:
        monitor_running = False
        log.info("Monitor stopped.")


async def start_monitor() -> bool:
    global monitor_task
    global monitor_sender_task

    if not is_admin(ADMIN_ID):
        return False

    if not get_target_chat_id():
        return False

    if not await is_user_client_authorized():
        return False

    MONITOR_SETTINGS["enabled"] = True
    save_monitor_settings()

    if monitor_task and not monitor_task.done():
        return True

    if not monitor_sender_task or monitor_sender_task.done():
        monitor_sender_task = asyncio.create_task(
            monitor_sender_loop()
        )

    monitor_task = asyncio.create_task(
        monitor_loop()
    )

    return True


async def stop_monitor() -> None:
    global monitor_task
    global monitor_sender_task

    MONITOR_SETTINGS["enabled"] = False
    save_monitor_settings()

    if monitor_task and not monitor_task.done():
        monitor_task.cancel()

        try:
            await monitor_task
        except asyncio.CancelledError:
            pass

    monitor_task = None

    if monitor_sender_task and not monitor_sender_task.done():
        monitor_sender_task.cancel()
        try:
            await monitor_sender_task
        except asyncio.CancelledError:
            pass
    monitor_sender_task = None

    while not monitor_send_queue.empty():
        try:
            market_gift, _ = monitor_send_queue.get_nowait()
            monitor_queued_slugs.discard(market_gift.slug)
            monitor_send_queue.task_done()
        except asyncio.QueueEmpty:
            break


# ============================================================
# UI
# ============================================================

def main_menu_keyboard(
    user_id: Optional[int] = None,
) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text="📡 МОНИТОРИНГ",
                callback_data="monitor_menu",
            )
        ],
        [
            InlineKeyboardButton(
                text="🔎 РУЧНОЙ ПОИСК",
                callback_data="manual_parse",
            )
        ],
        [
            InlineKeyboardButton(
                text="🚫 ЧЁРНЫЙ СПИСОК",
                callback_data="blacklist",
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 ФИЛЬТРЫ ПРОДАВЦА",
                callback_data="seller_filters",
            )
        ],
    ]

    if is_admin(user_id):
        rows.append(
            [
                InlineKeyboardButton(
                    text="⚙️ АДМИН-ПАНЕЛЬ",
                    callback_data="admin_panel",
                )
            ]
        )

    rows.append(
        [
            InlineKeyboardButton(
                text="🔄 ОБНОВИТЬ МОДЕЛИ",
                callback_data="reload_models",
            )
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def monitor_keyboard() -> InlineKeyboardMarkup:
    enabled = bool(MONITOR_SETTINGS.get("enabled"))
    target = get_target_chat_id()

    rows = []

    if enabled:
        rows.append(
            [
                InlineKeyboardButton(
                    text="⏸ ОСТАНОВИТЬ",
                    callback_data="monitor_stop",
                )
            ]
        )
    else:
        rows.append(
            [
                InlineKeyboardButton(
                    text="▶️ ЗАПУСТИТЬ",
                    callback_data="monitor_start",
                )
            ]
        )

    rows.extend(
        [
            [
                InlineKeyboardButton(
                    text="💰 ЦЕНА",
                    callback_data="monitor_price",
                ),
                InlineKeyboardButton(
                    text="👤 USERNAME",
                    callback_data="monitor_username",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🎁 МОДЕЛИ",
                    callback_data="monitor_models",
                )
            ],
            [
                InlineKeyboardButton(
                    text="👤 ФИЛЬТРЫ ПРОДАВЦА",
                    callback_data="seller_filters",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🧹 СБРОСИТЬ ОТПРАВЛЕННЫЕ",
                    callback_data="sent_clear",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 ГЛАВНОЕ",
                    callback_data="menu",
                )
            ],
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def models_keyboard(
    page: int = 0,
    mode: str = "manual",
) -> InlineKeyboardMarkup:
    gifts = price_sorted_base_gifts()
    total = len(gifts)
    start = page * GIFTS_PER_PAGE
    end = start + GIFTS_PER_PAGE

    rows = []

    for gift in gifts[start:end]:
        text = gift.title

        if gift.resell_min_stars:
            text += f" · от {gift.resell_min_stars}⭐"

        if gift.availability_resale:
            text += f" · {gift.availability_resale} шт."

        rows.append(
            [
                InlineKeyboardButton(
                    text=text[:64],
                    callback_data=(
                        f"gift_{mode}:{gift.gift_id}"
                    ),
                )
            ]
        )

    nav = []

    if page > 0:
        nav.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=(
                    f"models_{mode}:{page - 1}"
                ),
            )
        )

    if end < total:
        nav.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=(
                    f"models_{mode}:{page + 1}"
                ),
            )
        )

    if nav:
        rows.append(nav)

    rows.append(
        [
            InlineKeyboardButton(
                text="🏠 ГЛАВНОЕ",
                callback_data="menu",
            )
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def seller_filters_keyboard(user_id: int) -> InlineKeyboardMarkup:
    settings = user_settings(user_id)
    profile_mode = settings.get("profile_signal_mode", "any")

    if profile_mode == "female":
        prof_btn = "📝 ПРОФИЛЬ: Женские (CV+Текст)"
    else:
        prof_btn = "📝 ПРОФИЛЬ: Любой"

    rows = [
            [InlineKeyboardButton(text=f"⭐ РЕЙТИНГ: {stars_level_range_text(settings)}", callback_data="seller_rating_range")],
            [InlineKeyboardButton(text=prof_btn, callback_data="seller_profile_toggle")],
    ]
    if is_admin(user_id):
        rows.append([InlineKeyboardButton(text="🧹 ОБНОВИТЬ КЕШ ПРОФИЛЕЙ", callback_data="seller_cache_clear")])
    rows.append([InlineKeyboardButton(text="◀️ НАЗАД", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def seller_filters_text(user_id: int) -> str:
    settings = user_settings(user_id)
    profile_mode = settings.get("profile_signal_mode", "any")

    mode_desc = {
        "any": "любой",
        "female": "только женские (анализ Имени, Bio, Аватара)"
    }.get(profile_mode, "любой")

    return (
        "👤 <b>ФИЛЬТРЫ ПРОДАВЦА</b>\n\n"
        f"⭐ Диапазон рейтинга: <b>{stars_level_range_text(settings)}</b>\n"
        f"📝 Публичный профиль: <b>{mode_desc}</b>\n"
        f"🕒 Кеш: <b>24 часа</b>\n\n"
        + (
            "Настройки применяются к автоматическому и ручному поиску."
            if is_admin(user_id)
            else "Настройки применяются к твоему ручному поиску."
        )
        + " После перезапуска бота они сбросятся."
    )

@dp.callback_query(F.data == "seller_profile_toggle")
async def seller_profile_toggle_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    settings = user_settings(user_id)
    current = settings.get("profile_signal_mode", "any")

    new_mode = "female" if current == "any" else "any"

    if new_mode == "female" and not can_use_deepface(user_id):
        await callback.answer(
            "⛔ Нет доступа к анализу фотографий. Обратись к администратору.",
            show_alert=True,
        )
        return

    settings["profile_signal_mode"] = new_mode

    await callback.message.edit_text(
        seller_filters_text(user_id),
        parse_mode="HTML",
        reply_markup=seller_filters_keyboard(user_id),
    )
    await callback.answer("Фильтр профиля обновлён")

def admin_panel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔐 ПРОВЕРИТЬ СЕССИЮ",
                    callback_data="check_session_admin",
                )
            ],
            [
                InlineKeyboardButton(
                    text="➕ ДОБАВИТЬ СЕССИЮ",
                    callback_data="add_session_btn",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📊 СТАТУС БОТА",
                    callback_data="bot_status",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 ГЛАВНОЕ",
                    callback_data="menu",
                )
            ],
        ]
    )


def monitor_status_text() -> str:
    enabled = bool(MONITOR_SETTINGS.get("enabled"))
    target = get_target_chat_id()
    baseline_count = sum(
        1
        for record in SENT_GIFTS.values()
        if isinstance(record, dict) and record.get("baseline") is True
    )
    delivered_count = len(SENT_GIFTS) - baseline_count
    baseline_line = (
        f"Старая база на перепроверку: <b>{baseline_count}</b>\n"
        if baseline_count
        else ""
    )

    min_price = safe_int(
        MONITOR_SETTINGS.get("min_price"),
        0,
    )
    max_price = safe_int(
        MONITOR_SETTINGS.get("max_price"),
        0,
    )

    if min_price and max_price:
        price_text = f"{min_price}—{max_price} ⭐"
    elif max_price:
        price_text = f"до {max_price} ⭐"
    elif min_price:
        price_text = f"от {min_price} ⭐"
    else:
        price_text = "без ограничения"

    username_text = (
        "только с username"
        if MONITOR_SETTINGS.get("username_mode") == "required"
        else "с username и без username"
    )
    seller_level_text = stars_level_range_text()
    profile_signal_text = (
        "фильтр включён"
        if MONITOR_SETTINGS.get("profile_signal_mode") == "female"
        else "любой"
    )

    selected_models = MONITOR_SETTINGS.get("model_ids") or []
    model_text = (
        "ничего не выбрано"
        if not selected_models
        else f"{len(selected_models)} выбранных моделей"
    )

    target_text = (
        str(target)
        if target
        else "❌ не задана"
    )

    return (
        "📡 <b>АВТОМАТИЧЕСКИЙ МОНИТОРИНГ</b>\n\n"
        f"Статус: {'🟢 работает' if enabled else '🔴 выключен'}\n"
        f"Группа: <code>{escape_text(target_text)}</code>\n"
        f"Цена: <b>{escape_text(price_text)}</b>\n"
        f"Владелец: <b>{escape_text(username_text)}</b>\n"
        f"Stars Rating: <b>{escape_text(seller_level_text)}</b>\n"
        f"Профиль: <b>{escape_text(profile_signal_text)}</b>\n"
        f"Модели: <b>{escape_text(model_text)}</b>\n"
        f"Интервал: <b>{MONITOR_INTERVAL} сек.</b>\n"
        f"Защита чата: <b>1 сообщение / {MONITOR_SEND_DELAY:g} сек.</b>\n"
        f"Уже отправлено: <b>{delivered_count}</b>\n"
        f"{baseline_line}\n"
        "💡 Для назначения группы отправь "
        "<code>/set_target_chat</code> прямо в нужной группе."
    )


# ============================================================
# START / MENU
# ============================================================

@dp.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id

    if not await is_user_client_authorized():
        if is_admin(user_id):
            await message.answer(
                "⚠️ Telegram-сессия не добавлена.\n\n"
                "Используйте /add_session",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="➕ ДОБАВИТЬ СЕССИЮ",
                                callback_data="add_session_btn",
                            )
                        ]
                    ]
                ),
            )
        else:
            await message.answer(
                "⚠️ Бот ещё не настроен."
            )
        return

    await ensure_models_loaded()

    await message.answer(
        "🎁 <b>NFT GIFT MONITOR</b>\n\n"
        "📡 Автоматический мониторинг — новые лоты "
        "в группу.\n"
        "🔎 Ручной поиск — поиск по модели и цене.\n\n"
        "Для фильтрации владельцев можно выбрать:\n"
        "• с username\n"
        "• с username и без username",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user_id),
    )


@dp.callback_query(F.data == "menu")
async def menu(callback: CallbackQuery):
    user_id = callback.from_user.id

    await callback.message.edit_text(
        "🎁 <b>NFT GIFT MONITOR</b>\n\n"
        "Выбери режим:",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user_id),
    )
    await callback.answer()


# ============================================================
# MONITOR UI
# ============================================================

@dp.callback_query(F.data == "monitor_menu")
async def monitor_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    await callback.message.edit_text(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data == "monitor_start")
async def monitor_start_callback(
    callback: CallbackQuery,
):
    global monitor_progress_chat_id
    global monitor_progress_message_id
    global monitor_progress_last_edit
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    if not get_target_chat_id():
        await callback.answer(
            "Сначала назначь группу через /set_target_chat.",
            show_alert=True,
        )
        return

    if not await is_user_client_authorized():
        await callback.answer(
            "Сначала добавь Telegram-сессию.",
            show_alert=True,
        )
        return

    selected_models = MONITOR_SETTINGS.get("model_ids") or []
    if not selected_models:
        await callback.answer(
            "Сначала выбери хотя бы одну модель в разделе 🎁 МОДЕЛИ.",
            show_alert=True,
        )
        return

    current_chat_id = callback.message.chat.id
    monitor_progress_chat_id = current_chat_id
    monitor_progress_message_id = 0
    monitor_progress_last_edit = 0.0

    await start_monitor()

    await callback.message.edit_text(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )
    await callback.answer("🟢 Мониторинг запущен.")


@dp.callback_query(F.data == "monitor_stop")
async def monitor_stop_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    await stop_monitor()
    await update_monitor_progress_message(
        "⏸ <b>АВТОМОНИТОРИНГ ОСТАНОВЛЕН</b>\n\n"
        "Запуск можно возобновить из меню мониторинга.",
        force=True,
    )

    await callback.message.edit_text(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )
    await callback.answer("⏸ Мониторинг остановлен.")


@dp.callback_query(F.data == "monitor_username")
async def monitor_username_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    current = MONITOR_SETTINGS.get(
        "username_mode",
        "any",
    )

    new_mode = (
        "required"
        if current == "any"
        else "any"
    )

    MONITOR_SETTINGS["username_mode"] = new_mode
    save_monitor_settings()

    label = (
        "только с username"
        if new_mode == "required"
        else "с username и без username"
    )

    await callback.message.edit_text(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )
    await callback.answer(
        f"Фильтр: {label}"
    )


@dp.callback_query(F.data == "monitor_price")
async def monitor_price_callback(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    await state.set_state(
        MonitorPriceState.waiting_range
    )

    await callback.message.answer(
        "💰 Отправь диапазон цены.\n\n"
        "Примеры:\n"
        "<code>0 5000</code> — до 5000 ⭐\n"
        "<code>1000 5000</code> — от 1000 до 5000 ⭐\n"
        "<code>1000 0</code> — от 1000 ⭐ без верхнего лимита\n"
        "<code>0 0</code> — без ограничения\n\n"
        "❌ /cancel",
        parse_mode="HTML",
    )

    await callback.answer()


@dp.message(MonitorPriceState.waiting_range)
async def monitor_price_input(
    message: Message,
    state: FSMContext,
):
    if not is_admin(message.from_user.id):
        return

    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return

    parts = (
        (message.text or "")
        .strip()
        .replace("-", " ")
        .split()
    )

    if len(parts) != 2:
        await message.answer(
            "❌ Нужно два числа, например: <code>0 5000</code>",
            parse_mode="HTML",
        )
        return

    try:
        min_price = int(parts[0])
        max_price = int(parts[1])

        if min_price < 0 or max_price < 0:
            raise ValueError

        if min_price and max_price and min_price > max_price:
            raise ValueError

    except ValueError:
        await message.answer(
            "❌ Некорректный диапазон."
        )
        return

    MONITOR_SETTINGS["min_price"] = min_price
    MONITOR_SETTINGS["max_price"] = max_price

    save_monitor_settings()
    await state.clear()

    await message.answer(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )


@dp.callback_query(F.data == "monitor_models")
async def monitor_models_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    selected = MONITOR_SETTINGS.get("model_ids") or []

    await callback.message.edit_text(
        "🎁 <b>МОДЕЛИ МОНИТОРИНГА</b>\n\n"
        "Сейчас: "
        + (
            "⚠️ ничего не выбрано"
            if not selected
            else f"{len(selected)} выбранных"
        )
        + "\n\n"
        "Нажимай на модели — ✅ = парсим, ⬜ = не парсим.",
        parse_mode="HTML",
        reply_markup=monitor_models_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data == "seller_filters")
async def seller_filters_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        seller_filters_text(callback.from_user.id),
        parse_mode="HTML",
        reply_markup=seller_filters_keyboard(callback.from_user.id),
    )
    await callback.answer()


@dp.callback_query(F.data == "seller_rating_range")
async def seller_rating_range_callback(
    callback: CallbackQuery,
    state: FSMContext,
):
    await state.set_state(SellerRatingState.waiting_range)

    await callback.message.answer(
        "⭐ Отправь диапазон рейтинга продавца.\n\n"
        "Примеры:\n"
        "<code>0 5</code> — до 5 уровня\n"
        "<code>2 10</code> — от 2 до 10 уровня\n"
        "<code>3 0</code> — от 3 уровня без верхнего лимита\n"
        "<code>0 0</code> — без ограничения\n\n"
        "❌ /cancel",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.message(SellerRatingState.waiting_range)
async def seller_rating_range_input(
    message: Message,
    state: FSMContext,
):
    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return

    parts = (
        (message.text or "")
        .strip()
        .replace("-", " ")
        .split()
    )

    if len(parts) != 2:
        await message.answer(
            "❌ Нужно два числа, например: <code>0 5</code>",
            parse_mode="HTML",
        )
        return

    try:
        min_level = int(parts[0])
        max_level = int(parts[1])

        if min_level < 0 or max_level < 0:
            raise ValueError
        if min_level and max_level and min_level > max_level:
            raise ValueError

    except ValueError:
        await message.answer("❌ Некорректный диапазон рейтинга.")
        return

    settings = user_settings(message.from_user.id)
    settings["min_stars_level"] = min_level
    settings["max_stars_level"] = max_level
    await state.clear()

    await message.answer(
        seller_filters_text(message.from_user.id),
        parse_mode="HTML",
        reply_markup=seller_filters_keyboard(message.from_user.id),
    )


@dp.callback_query(F.data == "seller_cache_clear")
async def seller_cache_clear_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Только для администратора.", show_alert=True)
        return

    OWNER_CACHE.clear()
    save_owner_cache()
    await callback.answer(
        "Кеш очищен. Профили будут проверены повторно.",
        show_alert=True,
    )


def monitor_models_keyboard(
    page: int = 0,
) -> InlineKeyboardMarkup:
    gifts = alphabetic_base_gifts()
    selected = set(
        MONITOR_SETTINGS.get("model_ids") or []
    )

    start = page * GIFTS_PER_PAGE
    end = start + GIFTS_PER_PAGE

    rows = []

    for gift in gifts[start:end]:
        mark = "✅" if gift.gift_id in selected else "⬜"

        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{mark} {gift.title}"[:64],
                    callback_data=(
                        f"toggle_monitor_model:"
                        f"{gift.gift_id}"
                    ),
                )
            ]
        )

    nav = []

    if page > 0:
        nav.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=(
                    f"monitor_models_page:{page - 1}"
                ),
            )
        )

    if end < len(gifts):
        nav.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=(
                    f"monitor_models_page:{page + 1}"
                ),
            )
        )

    if nav:
        rows.append(nav)

    rows.append(
        [
            InlineKeyboardButton(
                text="✅ ВЫБРАТЬ ВСЕ",
                callback_data="monitor_models_all",
            ),
            InlineKeyboardButton(
                text="⬜ СБРОСИТЬ ВСЕ",
                callback_data="monitor_models_none",
            ),
        ]
    )

    rows.append(
        [
            InlineKeyboardButton(
                text="◀️ НАЗАД",
                callback_data="monitor_menu",
            )
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


@dp.callback_query(
    F.data.startswith("monitor_models_page:")
)
async def monitor_models_page_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    page = int(callback.data.split(":")[1])

    await callback.message.edit_text(
        "🎁 <b>МОДЕЛИ МОНИТОРИНГА</b>\n\n"
        "Нажми на модель, чтобы включить/выключить её.",
        parse_mode="HTML",
        reply_markup=monitor_models_keyboard(page),
    )
    await callback.answer()


@dp.callback_query(
    F.data.startswith("toggle_monitor_model:")
)
async def toggle_monitor_model_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    gift_id = int(
        callback.data.split(":")[1]
    )

    selected = set(
        MONITOR_SETTINGS.get("model_ids") or []
    )

    if gift_id in selected:
        selected.remove(gift_id)
        text = "Модель выключена."
    else:
        selected.add(gift_id)
        text = "Модель включена."

    MONITOR_SETTINGS["model_ids"] = sorted(selected)
    save_monitor_settings()

    await callback.message.edit_reply_markup(
        reply_markup=monitor_models_keyboard()
    )
    await callback.answer(text)


@dp.callback_query(F.data == "monitor_models_all")
async def monitor_models_all_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    MONITOR_SETTINGS["model_ids"] = [gift.gift_id for gift in BASE_GIFTS]
    save_monitor_settings()

    await callback.message.edit_text(
        "🎁 <b>МОДЕЛИ МОНИТОРИНГА</b>\n\n"
        f"Выбраны <b>все {len(BASE_GIFTS)}</b> модели.\n\n"
        "Если нужно меньше — просто нажми на ненужные модели.",
        parse_mode="HTML",
        reply_markup=monitor_models_keyboard(),
    )
    await callback.answer("✅ Выбраны все модели.")


@dp.callback_query(F.data == "monitor_models_none")
async def monitor_models_none_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    MONITOR_SETTINGS["model_ids"] = []
    MONITOR_SETTINGS["enabled"] = False
    save_monitor_settings()

    await callback.message.edit_text(
        "🎁 <b>МОДЕЛИ МОНИТОРИНГА</b>\n\n"
        "⬜ Все модели сняты.\n"
        "Теперь монитор ничего не парсит, пока ты не выберешь модели.",
        parse_mode="HTML",
        reply_markup=monitor_models_keyboard(),
    )
    await callback.answer("⬜ Все модели сняты.")


@dp.callback_query(F.data == "sent_clear")
async def sent_clear_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для администратора.",
            show_alert=True,
        )
        return

    SENT_GIFTS.clear()
    save_sent_gifts()

    await callback.answer(
        "🧹 История отправленных подарков очищена.",
        show_alert=True,
    )

    await callback.message.edit_text(
        monitor_status_text(),
        parse_mode="HTML",
        reply_markup=monitor_keyboard(),
    )


# ============================================================
# TARGET GROUP
# ============================================================

@dp.message(Command("set_target_chat"))
async def set_target_chat(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer(
            "⛔ Только для администратора."
        )
        return

    MONITOR_SETTINGS["target_chat_id"] = message.chat.id
    save_monitor_settings()

    await message.answer(
        "✅ Эта группа установлена как цель мониторинга.\n\n"
        f"Chat ID: <code>{message.chat.id}</code>",
        parse_mode="HTML",
    )


@dp.message(Command("target_chat"))
async def target_chat(message: Message):
    if not is_admin(message.from_user.id):
        return

    target = get_target_chat_id()

    await message.answer(
        "📢 Целевая группа:\n"
        f"<code>{target or 'не задана'}</code>",
        parse_mode="HTML",
    )


# ============================================================
# MANUAL SEARCH
# ============================================================

@dp.callback_query(F.data == "manual_parse")
async def manual_parse(callback: CallbackQuery):
    if not await is_user_client_authorized():
        await callback.answer(
            "Сессия не активна.",
            show_alert=True,
        )
        return

    await ensure_models_loaded()

    await callback.message.edit_text(
        "🔎 <b>РУЧНОЙ ПОИСК</b>\n\n"
        "Выбери модель:",
        parse_mode="HTML",
        reply_markup=models_keyboard(
            0,
            "manual",
        ),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("models_manual:"))
async def models_manual_page(
    callback: CallbackQuery,
):
    page = int(
        callback.data.split(":")[1]
    )

    await callback.message.edit_text(
        "🔎 <b>РУЧНОЙ ПОИСК</b>\n\n"
        "Выбери модель:",
        parse_mode="HTML",
        reply_markup=models_keyboard(
            page,
            "manual",
        ),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("gift_manual:"))
async def gift_manual(
    callback: CallbackQuery,
):
    user_id = callback.from_user.id
    gift_id = int(
        callback.data.split(":")[1]
    )

    USER_SELECTED_GIFT[user_id] = gift_id

    gift = BASE_GIFTS_BY_ID.get(gift_id)

    if not gift:
        await callback.answer(
            "Модель не найдена.",
            show_alert=True,
        )
        return

    await callback.message.edit_text(
        f"✅ <b>{escape_text(gift.title)}</b>\n\n"
        f"💰 Мин. цена: "
        f"{gift.resell_min_stars or 0}⭐\n"
        f"📦 На маркете: "
        f"{gift.availability_resale} шт.\n\n"
        "Отправь диапазон:\n"
        "<code>500 5000</code>",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.message(
    lambda message: bool(message.from_user)
    and message.from_user.id in USER_SELECTED_GIFT
    and not (message.text or "").lstrip().startswith("/")
)
async def price_handler(message: Message):
    user_id = message.from_user.id

    if user_id not in USER_SELECTED_GIFT:
        return


    if is_cancel_message(message):
        USER_SELECTED_GIFT.pop(user_id, None)
        await message.answer("❌ Действие отменено.")
        return

    parts = (
        (message.text or "")
        .strip()
        .replace("-", " ")
        .split()
    )

    if len(parts) != 2:
        await message.answer(
            "❌ Отправь два числа: <code>500 5000</code>",
            parse_mode="HTML",
        )
        return

    try:
        min_price = int(parts[0])
        max_price = int(parts[1])

        if min_price < 0 or max_price < 0:
            raise ValueError

        if min_price > max_price:
            raise ValueError

    except ValueError:
        await message.answer(
            "❌ Введи корректные числа."
        )
        return

    gift_id = USER_SELECTED_GIFT.pop(user_id)

    base = BASE_GIFTS_BY_ID.get(gift_id)

    if not base:
        await message.answer(
            "❌ Модель не найдена."
        )
        return

    USER_SEARCH_HISTORY[user_id] = {
        "gift_id": gift_id,
        "min_price": min_price,
        "max_price": max_price,
        "scanned_slugs": set(),
        "search_meta": {},
    }
    search_state = USER_SEARCH_HISTORY[user_id]

    status = await message.answer(
        f"⏳ Ищу {escape_text(base.title)} "
        f"от {min_price} до {max_price}⭐...",
        parse_mode="HTML",
    )

    last_progress_update = 0.0

    async def update_search_progress(
        pages: int,
        checked: int,
        found: int,
    ) -> None:
        nonlocal last_progress_update
        now = asyncio.get_running_loop().time()
        if now - last_progress_update < 2.0:
            return
        last_progress_update = now
        try:
            await status.edit_text(
                f"⏳ <b>Ищу {escape_text(base.title)}</b>\n\n"
                f"📄 Страниц обработано: {pages}\n"
                f"👤 Профилей проверено: {checked}"
                f"/{MAX_MANUAL_PROFILE_CHECKS}\n"
                f"✅ Подходит: {found}/10\n\n"
                "Поиск вернёт найденные результаты после достижения лимита.",
                parse_mode="HTML",
            )
        except Exception:
            pass

    results = await find_market_gifts(
        user_id=user_id,
        gift_id=gift_id,
        min_price=min_price,
        max_price=max_price,
        need=10,
        sort_by_price=True,
        progress_callback=update_search_progress,
        scanned_slugs=search_state["scanned_slugs"],
        search_meta=search_state["search_meta"],
    )

    USER_LAST_RESULTS[user_id] = list(results)

    try:
        await status.delete()
    except Exception:
        pass

    await send_search_results(
        message,
        f"🎁 {base.title}",
        results,
        min_price,
        max_price,
        can_continue=bool(search_state["search_meta"].get("can_continue")),
    )


def search_results_keyboard(
    results: List[MarketGift],
    can_continue: bool = False,
) -> InlineKeyboardMarkup:
    rows = []

    for gift in results[:10]:
        rows.append(
            [
                InlineKeyboardButton(
                    text=(
                        f"🚫 Забанить "
                        f"{gift.owner.display}"
                    )[:64],
                    callback_data=(
                        f"ban_owner:{gift.slug}"
                    ),
                )
            ]
        )

    if can_continue:
        rows.append(
            [
                InlineKeyboardButton(
                    text="▶️ ПРОДОЛЖИТЬ ЕЩЁ 60",
                    callback_data="continue_search",
                )
            ]
        )

    rows.append([
        InlineKeyboardButton(
            text="🔁 НАЧАТЬ ЗАНОВО",
            callback_data="repeat_search",
        )
    ])

    rows.append(
        [
            InlineKeyboardButton(
                text="🚫 ЧЁРНЫЙ СПИСОК",
                callback_data="blacklist",
            )
        ]
    )

    rows.append(
        [
            InlineKeyboardButton(
                text="🏠 ГЛАВНОЕ",
                callback_data="menu",
            )
        ]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


async def send_search_results(
    message: Message,
    title: str,
    results: List[MarketGift],
    min_price: int,
    max_price: int,
    can_continue: bool = False,
) -> None:
    if not results:
        finish_text = (
            "Проверено ещё 60 профилей. Можно продолжить поиск."
            if can_continue
            else "🏁 Доступные объявления закончились."
        )
        await message.answer(
            f"❌ {escape_text(title)}\n"
            f"Ничего не найдено в диапазоне "
            f"{min_price}-{max_price} ⭐\n\n"
            f"{finish_text}",
            parse_mode="HTML",
            reply_markup=search_results_keyboard(
                results,
                can_continue=can_continue,
            ),
        )
        return

    if len(results) >= 10:
        search_state_text = "✅ Лимит 10 результатов достигнут."
    elif can_continue:
        search_state_text = "▶️ Можно проверить следующие 60 профилей."
    else:
        search_state_text = "🏁 Доступные объявления закончились."

    text = (
        f"<b>{escape_text(title)}</b>\n"
        f"💰 Диапазон: {min_price}—{max_price} ⭐\n"
        f"🔎 Найдено: {len(results)}\n"
        f"{search_state_text}\n\n"
    )

    for i, gift in enumerate(
        results[:10],
        1,
    ):
        num = (
            f" #{gift.num}"
            if gift.num
            else ""
        )
        profile_match_line = (
            f"🌸 Совпадение профиля: {gift.owner.gender_score}\n"
            if gift.owner.profile_signal == "female"
            else ""
        )

        text += (
            f"{i}. <b>{escape_text(gift.title)}</b>"
            f"{num}\n"
            f"💰 {gift.price} ⭐ | "
            f"👤 {escape_text(gift.owner.display)}\n"
            f"⭐ Уровень: "
            f"{gift.owner.stars_level if gift.owner.stars_level is not None else 'неизвестен'}\n"
            f"{profile_match_line}"
            f"🔗 {escape_text(gift.link)}\n\n"
        )

    if len(text) > 4000:
        text = text[:3950] + "\n\n..."

    await message.answer(
        text,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=search_results_keyboard(
            results,
            can_continue=can_continue,
        ),
    )


@dp.callback_query(F.data == "repeat_search")
async def repeat_search(
    callback: CallbackQuery,
):
    user_id = callback.from_user.id
    search = USER_SEARCH_HISTORY.get(user_id)

    if not search:
        await callback.answer(
            "Нет прошлого поиска.",
            show_alert=True,
        )
        return

    gift_id = search["gift_id"]
    min_price = search["min_price"]
    max_price = search["max_price"]

    base = BASE_GIFTS_BY_ID.get(gift_id)

    if not base:
        await callback.answer(
            "Модель не найдена.",
            show_alert=True,
        )
        return

    await callback.answer("Ищу...")
    search["scanned_slugs"] = set()
    search["search_meta"] = {}
    status = callback.message
    await status.edit_text(
        f"⏳ <b>Ищу {escape_text(base.title)}</b>\n\n"
        "Подготавливаю поиск...",
        parse_mode="HTML",
    )
    last_progress_update = 0.0

    async def update_repeat_progress(
        pages: int,
        checked: int,
        found: int,
    ) -> None:
        nonlocal last_progress_update
        now = asyncio.get_running_loop().time()
        if now - last_progress_update < 2.0:
            return
        last_progress_update = now
        try:
            await status.edit_text(
                f"⏳ <b>Ищу {escape_text(base.title)}</b>\n\n"
                f"📄 Страниц обработано: {pages}\n"
                f"👤 Профилей проверено: {checked}"
                f"/{MAX_MANUAL_PROFILE_CHECKS}\n"
                f"✅ Подходит: {found}/10",
                parse_mode="HTML",
            )
        except Exception:
            pass

    results = await find_market_gifts(
        user_id=user_id,
        gift_id=gift_id,
        min_price=min_price,
        max_price=max_price,
        need=10,
        sort_by_price=True,
        progress_callback=update_repeat_progress,
        scanned_slugs=search["scanned_slugs"],
        search_meta=search["search_meta"],
    )

    USER_LAST_RESULTS[user_id] = list(results)

    try:
        await callback.message.delete()
    except Exception:
        pass

    await send_search_results(
        callback.message,
        f"🎁 {base.title}",
        results,
        min_price,
        max_price,
        can_continue=bool(search["search_meta"].get("can_continue")),
    )


@dp.callback_query(F.data == "continue_search")
async def continue_search(callback: CallbackQuery):
    user_id = callback.from_user.id
    search = USER_SEARCH_HISTORY.get(user_id)
    existing = list(USER_LAST_RESULTS.get(user_id, []))

    if not search:
        await callback.answer("Поиск устарел. Начните новый.", show_alert=True)
        return
    if len(existing) >= 10:
        await callback.answer("Лимит 10 результатов уже достигнут.", show_alert=True)
        return

    base = BASE_GIFTS_BY_ID.get(search["gift_id"])
    if not base:
        await callback.answer("Модель не найдена.", show_alert=True)
        return

    scanned_slugs = search.setdefault("scanned_slugs", set())
    search_meta = search.setdefault("search_meta", {})
    await callback.answer("Продолжаю со следующих профилей...")
    status = callback.message
    await status.edit_text(
        f"⏳ <b>Продолжаю поиск {escape_text(base.title)}</b>\n\n"
        f"Уже найдено: {len(existing)}/10",
        parse_mode="HTML",
    )
    last_progress_update = 0.0

    async def update_continue_progress(
        pages: int,
        checked: int,
        found: int,
    ) -> None:
        nonlocal last_progress_update
        now = asyncio.get_running_loop().time()
        if now - last_progress_update < 2.0:
            return
        last_progress_update = now
        try:
            await status.edit_text(
                f"⏳ <b>Продолжаю поиск {escape_text(base.title)}</b>\n\n"
                f"📄 Страниц в этой порции: {pages}\n"
                f"👤 Профилей в этой порции: {checked}/{MAX_MANUAL_PROFILE_CHECKS}\n"
                f"✅ Всего подходит: {len(existing) + found}/10",
                parse_mode="HTML",
            )
        except Exception:
            pass

    new_results = await find_market_gifts(
        user_id=user_id,
        gift_id=search["gift_id"],
        min_price=search["min_price"],
        max_price=search["max_price"],
        need=10 - len(existing),
        skip_slugs={gift.slug for gift in existing},
        sort_by_price=True,
        progress_callback=update_continue_progress,
        scanned_slugs=scanned_slugs,
        search_meta=search_meta,
    )

    combined = existing + new_results
    USER_LAST_RESULTS[user_id] = combined

    try:
        await status.delete()
    except Exception:
        pass

    await send_search_results(
        callback.message,
        f"🎁 {base.title}",
        combined,
        search["min_price"],
        search["max_price"],
        can_continue=(
            len(combined) < 10
            and bool(search_meta.get("can_continue"))
        ),
    )


# ============================================================
# EXACT OWNER BLACKLIST
# ============================================================

@dp.callback_query(
    F.data.startswith("ban_owner:")
)
async def ban_owner_callback(
    callback: CallbackQuery,
):
    user_id = callback.from_user.id

    try:
        slug = callback.data.split(
            ":", 1
        )[1]
    except Exception:
        await callback.answer(
            "Ошибка.",
            show_alert=True,
        )
        return

    results = USER_LAST_RESULTS.get(
        user_id,
        []
    )

    gift = next(
        (
            item
            for item in results
            if item.slug == slug
        ),
        None,
    )

    if not gift:
        await callback.answer(
            "Результат устарел. Сделай поиск ещё раз.",
            show_alert=True,
        )
        return

    owner = gift.owner

    if owner.key == "unknown":
        await callback.answer(
            "Не удалось определить владельца.",
            show_alert=True,
        )
        return

    blacklist_owner(user_id, owner)

    await callback.answer(
        f"✅ Заблокирован {owner.display}",
        show_alert=True,
    )


# ============================================================
# BLACKLIST UI
# ============================================================

@dp.callback_query(F.data == "blacklist")
async def show_blacklist(
    callback: CallbackQuery,
):
    blacklist = user_blacklist(callback.from_user.id)
    if not blacklist:
        text = "🚫 <b>ЧЁРНЫЙ СПИСОК ПУСТ</b>"
    else:
        lines = [
            "🚫 <b>ЧЁРНЫЙ СПИСОК</b>\n"
        ]

        for i, (key, label) in enumerate(
            list(
                blacklist.items()
            )[:50],
            1,
        ):
            lines.append(
                f"{i}. <code>{escape_text(key)}</code>"
                f" — {escape_text(label)}"
            )

        text = "\n".join(lines)

    keyboard = []

    keyboard.append(
        [
            InlineKeyboardButton(
                text="➕ ДОБАВИТЬ ВРУЧНУЮ",
                callback_data="blacklist_add",
            )
        ]
    )
    keyboard.append(
        [
            InlineKeyboardButton(
                text="🧹 ОЧИСТИТЬ",
                callback_data="blacklist_clear",
            )
        ]
    )

    keyboard.append(
        [
            InlineKeyboardButton(
                text="🏠 ГЛАВНОЕ",
                callback_data="menu",
            )
        ]
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=keyboard
        ),
    )

    await callback.answer()


@dp.callback_query(F.data == "blacklist_add")
async def add_blacklist_owner_callback(
    callback: CallbackQuery,
    state: FSMContext,
):
    await state.set_state(BlacklistState.waiting_owner)
    await callback.message.answer(
        "🚫 <b>ДОБАВЛЕНИЕ В ЧЁРНЫЙ СПИСОК</b>\n\n"
        "Отправь один из вариантов:\n"
        "• <code>@username</code>\n"
        "• <code>https://t.me/username</code>\n"
        "• числовой Telegram ID\n\n"
        "❌ /cancel",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.message(BlacklistState.waiting_owner)
async def add_blacklist_owner_input(
    message: Message,
    state: FSMContext,
):
    if is_cancel_message(message):
        await state.clear()
        await message.answer("❌ Действие отменено.")
        return

    value = (message.text or "").strip()
    key = ""
    label = ""

    if re.fullmatch(r"\d{4,20}", value):
        blocked_user_id = int(value)
        key = f"id:{blocked_user_id}"
        label = f"ID {blocked_user_id}"
    else:
        username = re.sub(
            r"^(?:https?://)?(?:www\.)?t\.me/",
            "",
            value,
            flags=re.IGNORECASE,
        )
        username = username.split("?", 1)[0].split("/", 1)[0].lstrip("@").strip()

        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", username):
            await message.answer(
                "❌ Не удалось распознать пользователя.\n"
                "Отправь <code>@username</code>, ссылку "
                "<code>t.me/username</code> или числовой Telegram ID.",
                parse_mode="HTML",
            )
            return

        username = username.lower()
        key = f"username:{username}"
        label = f"@{username}"

    blacklist = user_blacklist(message.from_user.id)
    already_exists = key in blacklist
    blacklist[key] = label
    await state.clear()

    await message.answer(
        (
            f"ℹ️ {escape_text(label)} уже находится в чёрном списке."
            if already_exists
            else f"✅ {escape_text(label)} добавлен в чёрный список."
        ),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🚫 ОТКРЫТЬ ЧЁРНЫЙ СПИСОК",
                        callback_data="blacklist",
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🏠 ГЛАВНОЕ",
                        callback_data="menu",
                    )
                ],
            ]
        ),
    )


@dp.callback_query(F.data == "blacklist_clear")
async def clear_blacklist(
    callback: CallbackQuery,
):
    user_blacklist(callback.from_user.id).clear()

    await callback.answer(
        "🧹 Чёрный список очищен."
    )

    await show_blacklist(callback)


# ============================================================
# ADMIN
# ============================================================

def deepface_command_user_id(message: Message) -> int:
    reply = message.reply_to_message
    if reply and reply.from_user:
        return safe_int(reply.from_user.id, 0)

    parts = (message.text or "").strip().split(maxsplit=1)
    if len(parts) != 2:
        return 0
    return safe_int(parts[1].strip(), 0)


@dp.message(Command("deepface_allow"))
async def deepface_allow_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Только для администратора.")
        return

    user_id = deepface_command_user_id(message)
    if user_id <= 0:
        await message.answer(
            "❌ Укажи Telegram ID:\n"
            "<code>/deepface_allow 123456789</code>\n\n"
            "Можно также ответить этой командой на сообщение пользователя.",
            parse_mode="HTML",
        )
        return

    already_allowed = user_id in DEEPFACE_APPROVED_USERS
    DEEPFACE_APPROVED_USERS.add(user_id)
    save_deepface_access()

    await message.answer(
        (
            f"ℹ️ Пользователь <code>{user_id}</code> уже имел доступ."
            if already_allowed
            else f"✅ DeepFace доступ выдан: <code>{user_id}</code>"
        ),
        parse_mode="HTML",
    )


@dp.message(Command("deepface_revoke"))
async def deepface_revoke_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Только для администратора.")
        return

    user_id = deepface_command_user_id(message)
    if user_id <= 0:
        await message.answer(
            "❌ Укажи Telegram ID:\n"
            "<code>/deepface_revoke 123456789</code>",
            parse_mode="HTML",
        )
        return

    existed = user_id in DEEPFACE_APPROVED_USERS
    DEEPFACE_APPROVED_USERS.discard(user_id)
    settings = USER_SETTINGS.get(user_id)
    if settings:
        settings["profile_signal_mode"] = "any"
    save_deepface_access()

    await message.answer(
        (
            f"✅ DeepFace доступ отозван: <code>{user_id}</code>"
            if existed
            else f"ℹ️ У пользователя <code>{user_id}</code> доступа не было."
        ),
        parse_mode="HTML",
    )


@dp.message(Command("deepface_users"))
async def deepface_users_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Только для администратора.")
        return

    if not DEEPFACE_APPROVED_USERS:
        await message.answer(
            "🧠 Список DeepFace-доступов пуст.\n"
            "У администратора доступ есть автоматически."
        )
        return

    lines = [
        "🧠 <b>ДОСТУП К DEEPFACE</b>\n",
        *(
            f"{index}. <code>{user_id}</code>"
            for index, user_id in enumerate(
                sorted(DEEPFACE_APPROVED_USERS),
                1,
            )
        ),
        "\nУ администратора доступ есть автоматически.",
    ]
    await message.answer("\n".join(lines), parse_mode="HTML")

@dp.callback_query(F.data == "admin_panel")
async def admin_panel(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для админа."
        )
        return

    is_auth = await is_user_client_authorized()

    status = (
        "✅ АКТИВНА"
        if is_auth
        else "❌ НЕ АКТИВНА"
    )

    me = (
        await user_client.get_me()
        if is_auth
        else None
    )

    account = (
        f"{me.first_name} (@{me.username})"
        if me
        else "—"
    )

    await callback.message.edit_text(
        "⚙️ <b>АДМИН-ПАНЕЛЬ</b>\n\n"
        f"🔐 Сессия: {status}\n"
        f"👤 Аккаунт: {escape_text(account)}\n"
        f"📦 Моделей: {len(BASE_GIFTS)}\n"
        f"🚫 В blacklist: {len(user_blacklist(callback.from_user.id))}\n"
        f"📤 Отправлено NFT: {len(SENT_GIFTS)}",
        parse_mode="HTML",
        reply_markup=admin_panel_keyboard(),
    )

    await callback.answer()


@dp.callback_query(F.data == "check_session_admin")
async def check_session_admin(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для админа."
        )
        return

    is_auth = await is_user_client_authorized()

    if is_auth:
        try:
            me = await user_client.get_me()
            name = me.first_name or "Пользователь"
            username = (
                f" (@{me.username})"
                if me.username
                else ""
            )

            await callback.answer(
                f"✅ Сессия активна\n"
                f"👤 {name}{username}",
                show_alert=True,
            )
        except Exception:
            await callback.answer(
                "✅ Сессия активна.",
                show_alert=True,
            )
    else:
        await callback.answer(
            "❌ Сессия не активна.\n"
            "Используй /add_session",
            show_alert=True,
        )

    await admin_panel(callback)


@dp.callback_query(F.data == "add_session_btn")
async def add_session_btn(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для админа."
        )
        return

    await callback.message.answer(
        "📱 ДОБАВЛЕНИЕ СЕССИИ\n\n"
        "Введите номер телефона:\n"
        "Пример: +79991234567\n\n"
        "❌ /cancel"
    )

    await state.set_state(
        AuthState.waiting_phone
    )

    await callback.answer()


@dp.callback_query(F.data == "bot_status")
async def bot_status_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "⛔ Только для админа."
        )
        return

    is_auth = await is_user_client_authorized()
    me = (
        await user_client.get_me()
        if is_auth
        else None
    )
    bot_info = await bot.get_me()
    bot_username = bot_info.username or "—"

    target = get_target_chat_id()
    
    text = (
        "📊 <b>СТАТУС БОТА</b>\n\n"
        f"🤖 Бот: @{escape_text(bot_username)}\n"
        f"🔐 Сессия: "
        f"{'✅ АКТИВНА' if is_auth else '❌ НЕ АКТИВНА'}\n"
        f"📡 Монитор: "
        f"{'🟢 ON' if MONITOR_SETTINGS.get('enabled') else '🔴 OFF'}\n"
        f"📢 Группа: <code>{target or 'не задана'}</code>\n"
        f"📦 Моделей: {len(BASE_GIFTS)}\n"
        f"🚫 Blacklist: {len(user_blacklist(callback.from_user.id))}\n"
        f"📤 Sent: {len(SENT_GIFTS)}"
    )

    if me:
        text += (
            f"\n👤 Аккаунт: "
            f"{escape_text(me.first_name or '—')}"
        )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=admin_panel_keyboard(),
    )

    await callback.answer()


@dp.callback_query(F.data == "reload_models")
async def reload_models_callback(
    callback: CallbackQuery,
):
    if not is_admin(callback.from_user.id):
        await callback.answer(
            "Только для админа."
        )
        return

    await callback.answer(
        "Обновляю..."
    )

    await load_base_gifts()

    await callback.message.edit_text(
        f"✅ <b>Модели обновлены.</b>\n\n"
        f"📦 Загружено: {len(BASE_GIFTS)}",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(
            callback.from_user.id
        ),
    )


# ============================================================
# CANCEL
# ============================================================

@dp.message(Command("cancel"))
async def cancel_command(
    message: Message,
    state: FSMContext,
):
    await state.clear()
    USER_SELECTED_GIFT.pop(
        message.from_user.id,
        None,
    )

    await message.answer(
        "❌ Действие отменено."
    )


# ============================================================
# SESSION MONITOR
# ============================================================

async def check_session_and_alert():
    global session_alert_sent

    is_auth = await is_user_client_authorized()

    if not is_auth and not session_alert_sent:
        session_alert_sent = True

        await stop_monitor()

        try:
            await bot.send_message(
                ADMIN_ID,
                "🚨 <b>СЕССИЯ TELEGRAM ПОТЕРЯНА</b>\n\n"
                "Аккаунт разлогинился.\n"
                "Восстановите сессию: /add_session",
                parse_mode="HTML",
            )

            log.warning(
                "Session loss alert sent to admin."
            )

        except Exception as e:
            log.error(
                "Failed to send session alert: %s",
                e,
            )

        return False

    if is_auth and session_alert_sent:
        session_alert_sent = False

        try:
            await bot.send_message(
                ADMIN_ID,
                "✅ <b>СЕССИЯ ВОССТАНОВЛЕНА</b>",
                parse_mode="HTML",
            )
        except Exception:
            pass

    return is_auth


async def session_monitor():
    while True:
        await asyncio.sleep(60)

        try:
            await check_session_and_alert()
        except Exception as e:
            log.error(
                "Session monitor error: %s",
                e,
            )


# ============================================================
# STARTUP
# ============================================================

def init_deepface_sync():
    log.info("⏳ Инициализация DeepFace (скачивание весов 537МБ, если их нет)...")
    tmp_path = "dummy_init.jpg"
    try:
        import cv2
        import numpy as np
        cv2.imwrite(tmp_path, np.zeros((10, 10, 3), dtype=np.uint8))

        DeepFace.analyze(
            tmp_path,
            actions=['gender'],
            enforce_detection=False,
            detector_backend='opencv',
            silent=False
        )
        log.info("✅ Веса DeepFace успешно скачаны и проверены!")
    except Exception as e:
        log.error(f"❌ Ошибка предзагрузки DeepFace: {e}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


async def main():
    global OWNER_CACHE
    global SENT_GIFTS
    global DEEPFACE_APPROVED_USERS

    OWNER_CACHE = load_owner_cache()
    SENT_GIFTS = load_sent_gifts()
    DEEPFACE_APPROVED_USERS = load_deepface_access()

    if SEND_EXISTING_ON_FIRST_SCAN:
        baseline_slugs = [
            slug
            for slug, record in SENT_GIFTS.items()
            if isinstance(record, dict) and record.get("baseline") is True
        ]
        for slug in baseline_slugs:
            SENT_GIFTS.pop(slug, None)
        if baseline_slugs:
            save_sent_gifts()
            log.info(
                "Removed %s legacy baseline records; actual sent history preserved.",
                len(baseline_slugs),
            )

    log.info(
        "Loaded: runtime user data reset | owner_cache=%s | sent_gifts=%s | deepface_access=%s",
        len(OWNER_CACHE),
        len(SENT_GIFTS),
        len(DEEPFACE_APPROVED_USERS),
    )
    if DEEPFACE_ENABLED:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            deepface_executor,
            init_deepface_sync,
        )

    await ensure_user_client_connected()

    if await is_user_client_authorized():
        me = await user_client.get_me()

        log.info(
            "Telethon signed in as %s | @%s | id=%s",
            me.first_name,
            me.username,
            me.id,
        )

        try:
            await ensure_models_loaded()

            log.info(
                "Models loaded: %s",
                len(BASE_GIFTS),
            )

        except Exception as e:
            log.error(
                "Models load error: %s",
                e,
            )

        if (
            MONITOR_SETTINGS.get("enabled")
            and get_target_chat_id()
        ):
            await start_monitor()

    else:
        log.info(
            "Telethon not authorized. "
            "Admin must run /add_session"
        )

        try:
            await bot.send_message(
                ADMIN_ID,
                "🚨 <b>СЕССИЯ НЕ АКТИВНА</b>\n\n"
                "Используйте /add_session",
                parse_mode="HTML",
            )
        except Exception as e:
            log.error(
                "Failed to send session alert: %s",
                e,
            )

    asyncio.create_task(
        session_monitor()
    )

    try:
        webhook_info = await bot.get_webhook_info()
        if webhook_info.url:
            log.warning(
                "Active webhook found (%s). Deleting it before polling...",
                webhook_info.url,
            )
        await bot.delete_webhook(drop_pending_updates=True)
    except Exception as e:
        log.error("Failed to delete webhook before polling: %s", e)
        raise

    log.info("Bot polling started.")
    
    try:
        await dp.start_polling(bot)
    finally:
        await stop_monitor()

        if user_client.is_connected():
            await user_client.disconnect()

        await bot.session.close()
        deepface_executor.shutdown(
            wait=False,
            cancel_futures=True,
        )


async def local_login() -> None:
    """Create the Telethon session locally without sending credentials to the bot."""
    await user_client.start()
    try:
        me = await user_client.get_me()
        log.info("Telegram session created for id=%s", me.id)
    finally:
        await user_client.disconnect()


if __name__ == "__main__":
    if "--login" in sys.argv:
        asyncio.run(local_login())
    else:
        asyncio.run(main())
