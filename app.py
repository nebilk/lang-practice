import base64
import difflib
import hashlib
import hmac
import io
import json
import mimetypes
import os
import re
import secrets
import socket
import ssl
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
import wave
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

if "PHONEMIZER_ESPEAK_LIBRARY" not in os.environ:
    for _p in (
        "/opt/homebrew/lib/libespeak-ng.dylib",
        "/usr/local/lib/libespeak-ng.dylib",
        "/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1",
    ):
        if os.path.exists(_p):
            os.environ["PHONEMIZER_ESPEAK_LIBRARY"] = _p
            break

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
RESOURCE_DIR = os.path.join(BASE_DIR, "resources")
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.environ.get("LANG_PRACTICE_DB", os.path.join(DATA_DIR, "lang-practice.db"))

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8010"))

COOKIE_NAME = "lingualab_session"
SESSION_DAYS = int(os.environ.get("SESSION_DAYS", "30"))
PBKDF2_ROUNDS = 120_000
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,24}$")

STORY_URL = os.environ.get("STORY_SERVICE_URL", "http://127.0.0.1:7300").rstrip("/")
if not STORY_URL.startswith("http://127.0.0.1") and not STORY_URL.startswith("http://localhost"):
    raise SystemExit("STORY_SERVICE_URL must be a loopback http URL")


class StoryError(RuntimeError):
    """Hikaye Stüdyosu (story-service) is not running or answered with an error."""


PHONEME_MODEL = os.environ.get(
    "PHONEME_MODEL", "facebook/wav2vec2-lv-60-espeak-cv-ft"
)

VOICESTUDIO_URL = os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900").rstrip("/")
VOICESTUDIO_API_KEY = os.environ.get("VOICESTUDIO_API_KEY", "").strip()

DEFAULT_WHISPER = "small"

# The voices the Ses Stüdyosu offers for Kokoro (GET /v1/voices).
KOKORO_VOICES = {
    "af_alloy", "af_aoede", "af_bella", "af_heart", "af_kore", "af_nicole",
    "af_sky", "am_adam", "am_eric", "am_fenrir", "am_liam", "am_michael",
}

LEVEL_NAMES = {
    "a1": "A1", "a2": "A2", "b1": "B1", "b2": "B2", "c1": "C1", "c2": "C2",
}


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_login_at TEXT
);

CREATE TABLE IF NOT EXISTS auth_tokens (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS dialogue_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    persona TEXT NOT NULL DEFAULT 'tutor',
    persona_name TEXT,
    level TEXT,
    voice TEXT,
    length TEXT,
    turns INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS dialogue_turns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES dialogue_sessions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pronunciation_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    created_at TEXT NOT NULL,
    target TEXT NOT NULL,
    heard TEXT,
    score INTEGER NOT NULL,
    model TEXT
);

CREATE TABLE IF NOT EXISTS vocab_words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL COLLATE NOCASE,
    cefr TEXT NOT NULL DEFAULT 'a2',
    tr TEXT NOT NULL DEFAULT '',
    en TEXT NOT NULL DEFAULT '',
    example TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS vocab_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    word_id INTEGER NOT NULL,
    known INTEGER NOT NULL DEFAULT 0,
    times_seen INTEGER NOT NULL DEFAULT 0,
    last_reviewed TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (word_id) REFERENCES vocab_words(id) ON DELETE CASCADE,
    UNIQUE(user_id, word_id)
);

CREATE INDEX IF NOT EXISTS idx_turns_session ON dialogue_turns(session_id);
CREATE INDEX IF NOT EXISTS idx_turns_created ON dialogue_turns(created_at);
CREATE INDEX IF NOT EXISTS idx_pron_created ON pronunciation_results(created_at);
CREATE INDEX IF NOT EXISTS idx_tokens_user ON auth_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_vocab_progress_user ON vocab_progress(user_id);

CREATE TABLE IF NOT EXISTS phrase_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name_tr TEXT NOT NULL,
    name_en TEXT NOT NULL,
    icon TEXT NOT NULL DEFAULT 'activity',
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS phrase_sentences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    cefr TEXT NOT NULL DEFAULT 'a2',
    en TEXT NOT NULL DEFAULT '',
    tr TEXT NOT NULL DEFAULT '',
    context TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (category_id) REFERENCES phrase_categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS phrase_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    sentence_id INTEGER NOT NULL,
    known INTEGER NOT NULL DEFAULT 0,
    times_seen INTEGER NOT NULL DEFAULT 0,
    last_reviewed TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (sentence_id) REFERENCES phrase_sentences(id) ON DELETE CASCADE,
    UNIQUE(user_id, sentence_id)
);

CREATE TABLE IF NOT EXISTS phrasal_verbs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    cefr TEXT NOT NULL DEFAULT 'a2',
    tr TEXT NOT NULL DEFAULT '',
    en TEXT NOT NULL DEFAULT '',
    example TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS phrasal_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    phrasal_id INTEGER NOT NULL,
    known INTEGER NOT NULL DEFAULT 0,
    times_seen INTEGER NOT NULL DEFAULT 0,
    last_reviewed TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (phrasal_id) REFERENCES phrasal_verbs(id) ON DELETE CASCADE,
    UNIQUE(user_id, phrasal_id)
);

CREATE INDEX IF NOT EXISTS idx_phrasal_progress_user ON phrasal_progress(user_id);

CREATE TABLE IF NOT EXISTS dialogue_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name_tr TEXT NOT NULL,
    name_en TEXT NOT NULL,
    icon TEXT NOT NULL DEFAULT 'message-circle',
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS dialogue_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_id INTEGER NOT NULL,
    speaker TEXT NOT NULL DEFAULT 'A',
    cefr TEXT NOT NULL DEFAULT 'a2',
    en TEXT NOT NULL DEFAULT '',
    tr TEXT NOT NULL DEFAULT '',
    line_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (scenario_id) REFERENCES dialogue_scenarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS dialogue_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    line_id INTEGER NOT NULL,
    known INTEGER NOT NULL DEFAULT 0,
    times_seen INTEGER NOT NULL DEFAULT 0,
    last_reviewed TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (line_id) REFERENCES dialogue_lines(id) ON DELETE CASCADE,
    UNIQUE(user_id, line_id)
);

CREATE TABLE IF NOT EXISTS user_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(user_id, key)
);

CREATE TABLE IF NOT EXISTS app_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_phrase_progress_user ON phrase_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_user_preferences_user ON user_preferences(user_id);
"""


def now_iso():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


@contextmanager
def db_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with db_conn() as conn:
        conn.executescript(SCHEMA)
        # Migration for databases created before accounts existed.
        for table in ("dialogue_sessions", "pronunciation_results"):
            cols = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}
            if "user_id" not in cols:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_sessions_user ON dialogue_sessions(user_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_pron_user ON pronunciation_results(user_id)"
        )

        # Seed vocab words from JSON file (idempotent: skips if table has rows).
        try:
            words = load_vocab_words()
            if words:
                seed_vocab_words(words)
        except Exception as e:
            print(f"Vocab seed skipped: {e}")

        # Seed phrase categories & sentences (idempotent: skips if categories exist).
        try:
            seed_phrase_data()
        except Exception as e:
            print(f"Phrase seed skipped: {e}")

        # Seed phrasal verbs from JSON file (idempotent: skips if table has rows).
        try:
            phrasals = load_phrasal_verbs()
            if phrasals:
                seed_phrasal_verbs(phrasals)
        except Exception as e:
            print(f"Phrasal verb seed skipped: {e}")

        # Seed dialogue scenarios & lines (idempotent: skips if scenarios exist).
        try:
            seed_dialogue_data()
        except Exception as e:
            print(f"Dialogue seed skipped: {e}")

# ---------------------------------------------------------------------------
# Accounts & auth
# ---------------------------------------------------------------------------

def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS
    )
    return f"pbkdf2_sha256${PBKDF2_ROUNDS}${salt}${digest.hex()}"


def verify_password(password, stored):
    try:
        algo, rounds, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        calc = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), int(rounds)
        )
        return hmac.compare_digest(calc.hex(), digest)
    except Exception:
        return False


def user_public(row):
    if row is None:
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "created_at": row["created_at"],
    }


def get_user_preferences(user_id):
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT key, value FROM user_preferences WHERE user_id = ?",
            (user_id,),
        ).fetchall()
    return {r["key"]: r["value"] for r in rows}


def set_user_preference(user_id, key, value):
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO user_preferences (user_id, key, value, updated_at) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(user_id, key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (user_id, key, str(value), now_iso()),
        )


def register_user(username, password):
    username = (username or "").strip()
    password = password or ""
    if not USERNAME_RE.match(username):
        raise ValueError(
            "Kullanıcı adı 3-24 karakter olmalı; harf, rakam, nokta, tire veya alt çizgi kullan."
        )
    if len(password) < 4:
        raise ValueError("Şifre en az 4 karakter olmalı.")
    if len(password) > 128:
        raise ValueError("Şifre çok uzun.")
    with db_conn() as conn:
        exists = conn.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if exists:
            raise ValueError("Bu kullanıcı adı zaten alınmış.")
        first_user = (
            conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        )
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, created_at, last_login_at) "
            "VALUES (?, ?, ?, ?)",
            (username, hash_password(password), now_iso(), now_iso()),
        )
        user_id = cur.lastrowid
        # Legacy rows created before accounts existed belong to the first account.
        if first_user:
            conn.execute(
                "UPDATE dialogue_sessions SET user_id = ? WHERE user_id IS NULL",
                (user_id,),
            )
            conn.execute(
                "UPDATE pronunciation_results SET user_id = ? WHERE user_id IS NULL",
                (user_id,),
            )
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return row


def authenticate_user(username, password):
    username = (username or "").strip()
    with db_conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if row is None or not verify_password(password or "", row["password_hash"]):
            return None
        conn.execute(
            "UPDATE users SET last_login_at = ? WHERE id = ?", (now_iso(), row["id"])
        )
        row = conn.execute("SELECT * FROM users WHERE id = ?", (row["id"],)).fetchone()
    return row


def create_auth_token(user_id):
    token = secrets.token_urlsafe(32)
    created = datetime.now()
    expires = created + timedelta(days=SESSION_DAYS)
    with db_conn() as conn:
        conn.execute("DELETE FROM auth_tokens WHERE expires_at < ?", (now_iso(),))
        conn.execute(
            "INSERT INTO auth_tokens (token, user_id, created_at, expires_at) "
            "VALUES (?, ?, ?, ?)",
            (
                token,
                user_id,
                created.strftime("%Y-%m-%dT%H:%M:%S"),
                expires.strftime("%Y-%m-%dT%H:%M:%S"),
            ),
        )
    return token


def user_for_token(token):
    if not token:
        return None
    with db_conn() as conn:
        row = conn.execute(
            "SELECT u.* FROM auth_tokens t JOIN users u ON u.id = t.user_id "
            "WHERE t.token = ? AND t.expires_at >= ?",
            (token, now_iso()),
        ).fetchone()
    return row


def delete_auth_token(token):
    if not token:
        return
    with db_conn() as conn:
        conn.execute("DELETE FROM auth_tokens WHERE token = ?", (token,))


# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------

def vocab_words_path():
    return os.path.join(BASE_DIR, "static", "data", "vocab-en.json")


def load_vocab_words():
    """Load word list from JSON file (used to seed vocab_words table)."""
    path = vocab_words_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Vocab words not loaded ({path}): {e}")
        return []


def seed_vocab_words(words):
    with db_conn() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM vocab_words").fetchone()[0]
        if existing:
            return existing
        for w in words:
            conn.execute(
                "INSERT INTO vocab_words (word, cefr, tr, en, example) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    w.get("word", ""),
                    w.get("cefr", "a2"),
                    w.get("tr", ""),
                    w.get("en", ""),
                    w.get("example", ""),
                ),
            )
        return conn.execute("SELECT COUNT(*) FROM vocab_words").fetchone()[0]


def phrasal_verbs_path():
    return os.path.join(BASE_DIR, "static", "data", "phrasal-verbs.json")


def load_phrasal_verbs():
    """Load phrasal verb list from JSON file (used to seed phrasal_verbs table)."""
    path = phrasal_verbs_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Phrasal verbs not loaded ({path}): {e}")
        return []


def seed_phrasal_verbs(phrasals):
    with db_conn() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM phrasal_verbs").fetchone()[0]
        if existing:
            return existing
        for p in phrasals:
            conn.execute(
                "INSERT INTO phrasal_verbs (word, cefr, tr, en, example) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    p.get("word", ""),
                    p.get("cefr", "a2"),
                    p.get("tr", ""),
                    p.get("en", ""),
                    p.get("example", ""),
                ),
            )
        return conn.execute("SELECT COUNT(*) FROM phrasal_verbs").fetchone()[0]


def get_vocab_words(user_id, q="", cefr="", limit=50, offset=0, known=None):
    params = []
    where = "1=1"
    if q:
        where += " AND (word LIKE ? OR tr LIKE ? OR en LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like])
    if cefr:
        where += " AND cefr = ?"
        params.append(cefr)
    if known is not None and user_id:
        if known:
            where += (
                " AND EXISTS (SELECT 1 FROM vocab_progress p "
                "WHERE p.word_id = vocab_words.id AND p.user_id = ? AND p.known = 1)"
            )
        else:
            where += (
                " AND NOT EXISTS (SELECT 1 FROM vocab_progress p "
                "WHERE p.word_id = vocab_words.id AND p.user_id = ? AND p.known = 1)"
            )
        params.append(user_id)

    sql = f"SELECT id, word, cefr, tr, en, example FROM vocab_words WHERE {where} ORDER BY RANDOM()"
    if limit:
        sql += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])

    words = []
    with db_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
        for row in rows:
            item = dict(row)
            item["known"] = False
            item["times_seen"] = 0
            if user_id:
                p = conn.execute(
                    "SELECT known, times_seen FROM vocab_progress "
                    "WHERE user_id = ? AND word_id = ?",
                    (user_id, row["id"]),
                ).fetchone()
                if p:
                    item["known"] = bool(p["known"])
                    item["times_seen"] = p["times_seen"]
            words.append(item)

    total = 0
    with db_conn() as conn:
        total = conn.execute(
            f"SELECT COUNT(*) FROM vocab_words WHERE {where}", params[:-2] if limit else params
        ).fetchone()[0]

    return {"words": words, "total": total}


def get_vocab_progress(user_id):
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT p.word_id, p.known, p.times_seen, p.last_reviewed, w.word, w.cefr, w.tr "
            "FROM vocab_progress p JOIN vocab_words w ON w.id = p.word_id "
            "WHERE p.user_id = ?",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def save_vocab_progress(user_id, word_id, known):
    known = 1 if known else 0
    with db_conn() as conn:
        p = conn.execute(
            "SELECT id, times_seen FROM vocab_progress WHERE user_id = ? AND word_id = ?",
            (user_id, word_id),
        ).fetchone()
        if p:
            conn.execute(
                "UPDATE vocab_progress SET known = ?, times_seen = times_seen + 1, "
                "last_reviewed = ? WHERE id = ?",
                (known, now_iso(), p["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO vocab_progress "
                "(user_id, word_id, known, times_seen, last_reviewed) "
                "VALUES (?, ?, ?, 1, ?)",
                (user_id, word_id, known, now_iso()),
            )
    return {"known": known}


def vocab_stats(user_id):
    with db_conn() as conn:
        total_words = conn.execute("SELECT COUNT(*) FROM vocab_words").fetchone()[0]
        learned = conn.execute(
            "SELECT COUNT(*) FROM vocab_progress WHERE user_id = ? AND known = 1",
            (user_id,),
        ).fetchone()[0]
        seen = conn.execute(
            "SELECT COUNT(DISTINCT word_id) FROM vocab_progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
        by_level = conn.execute(
            "SELECT w.cefr, COUNT(*) AS n FROM vocab_progress p "
            "JOIN vocab_words w ON w.id = p.word_id "
            "WHERE p.user_id = ? AND p.known = 1 GROUP BY w.cefr",
            (user_id,),
        ).fetchall()
    return {
        "total_words": total_words,
        "learned": learned,
        "seen": seen,
        "by_level": [{"cefr": r["cefr"], "n": r["n"]} for r in by_level],
    }


# ---------------------------------------------------------------------------
# Günlük cümleler (phrase) modülü
# ---------------------------------------------------------------------------

PHRASE_CATEGORIES = [
    {
        "slug": "sokak",
        "name_tr": "Sokakta",
        "name_en": "On the street",
        "icon": "activity",
        "sort_order": 1,
    },
    {
        "slug": "is",
        "name_tr": "İş Yeri",
        "name_en": "At work",
        "icon": "dashboard",
        "sort_order": 2,
    },
    {
        "slug": "yemek",
        "name_tr": "Yemek Siparişi",
        "name_en": "Ordering food",
        "icon": "flame",
        "sort_order": 3,
    },
    {
        "slug": "ulasim",
        "name_tr": "Ulaşım",
        "name_en": "Transportation",
        "icon": "clock",
        "sort_order": 4,
    },
    {
        "slug": "gunluk",
        "name_tr": "Günlük Yaşam",
        "name_en": "Daily life",
        "icon": "calendar",
        "sort_order": 5,
    },
    {
        "slug": "sohbet",
        "name_tr": "Günlük Konuşmalar",
        "name_en": "Daily conversations",
        "icon": "mic",
        "sort_order": 6,
    },
]

# (slug, cefr, en, tr, context)
PHRASE_SENTENCES = [
    # ---------- Sokakta ----------
    ("sokak", "a1", "Excuse me, where is the bus stop?", "Affedersiniz, otobüs durağı nerede?", "Yol sorarken"),
    ("sokak", "a1", "Can you help me, please?", "Yardım eder misiniz, lütfen?", "Yardım isterken"),
    ("sokak", "a1", "I'm lost.", "Kayboldum.", "Yol sorarken"),
    ("sokak", "a1", "Where is the nearest supermarket?", "En yakın süpermarket nerede?", "Yer ararken"),
    ("sokak", "a1", "Turn right.", "Sağa dönün.", "Yol tarifi"),
    ("sokak", "a2", "How do I get to the train station?", "Tren istasyonuna nasıl giderim?", "Yol sorarken"),
    ("sokak", "a2", "Is it far from here?", "Buradan uzak mı?", "Mesafe sorarken"),
    ("sokak", "a2", "Turn left at the corner.", "Köşede sola dönün.", "Yol tarifi verirken"),
    ("sokak", "a2", "Go straight ahead.", "Düz devam edin.", "Yol tarifi"),
    ("sokak", "a2", "It's on your right.", "Sağ tarafınızda.", "Yer göstermek"),
    ("sokak", "b1", "Could you show me on the map?", "Haritada gösterebilir misiniz?", "Harita ile yol sorarken"),
    ("sokak", "b1", "It's about a ten-minute walk.", "Yaklaşık on dakikalık bir yürüyüş mesafesinde.", "Mesafe açıklarken"),
    ("sokak", "b1", "Which bus goes to the city center?", "Hangi otobüs şehre gider?", "Otobüs rotası"),
    ("sokak", "b1", "I'm looking for a pharmacy.", "Eczane arıyorum.", "Yer ararken"),
    ("sokak", "b1", "Is there a bank nearby?", "Yakında bir banka var mı?", "Yer ararken"),
    ("sokak", "b2", "I'm looking for the nearest pharmacy.", "En yakın eczaneyi arıyorum.", "Yer ararken"),
    ("sokak", "b2", "Can you recommend a good restaurant?", "İyi bir restoran önerir misiniz?", "Öneri"),
    ("sokak", "b2", "I need to buy a ticket.", "Bilet almalıyım.", "Bilet"),
    ("sokak", "b2", "Where can I find a taxi?", "Taksi nerede bulabilirim?", "Taksi"),
    ("sokak", "c1", "Would you mind pointing me toward the city center?", "Şehir merkezine doğru yön verebilirmisiniz?", "Nazik yol isteğinde bulunurken"),
    ("sokak", "c1", "Could you tell me how to get to the museum?", "Müzeye nasıl gidebileceğimi söyleyebilir misiniz?", "Yol"),
    ("sokak", "c1", "It's just around the corner.", "Köşenin hemen etrafında.", "Yer göstermek"),
    ("sokak", "c1", "I'd like to ask for directions.", "Yol tarifi istemek istiyorum.", "Yol istemek"),
    ("sokak", "c2", "Would you be so kind as to show me the way to the post office?", "Postaneye doğru yol göstermek ister misiniz?", "Çok nazik istek"),
    ("sokak", "c2", "I would appreciate it if you could guide me to the nearest ATM.", "En yakın ATM'ye yol gösterirseniz sevinirim.", "Nazik istek"),
    ("sokak", "c2", "It's within walking distance from here.", "Buradan yürüyüş mesafesinde.", "Mesafe"),
    ("sokak", "c2", "Could you tell me which stop I should get off at?", "Hangi durağa ineceğimi söyleyebilir misiniz?", "Durak"),
    ("sokak", "c2", "I'm trying to find the embassy.", "Büyükelçiliği arıyorum.", "Yer ararken"),
    ("sokak", "c1", "Is this the right way to the airport?", "Bu havaalanına doğru mu?", "Yol kontrolü"),
    ("sokak", "b1", "Can you point me to the nearest convenience store?", "En yakın marketi gösterebilir misiniz?", "Yer"),

    # ---------- İş Yeri ----------
    ("is", "a1", "Nice to meet you.", "Sizi tanıyorumdan memnun oldum.", "Tanışırken"),
    ("is", "a1", "My name is Ali.", "Adım Ali.", "Kendini tanıtırken"),
    ("is", "a1", "Good morning.", "Günaydın.", "Sabah selamı"),
    ("is", "a2", "I work as a designer.", "Tasarımcı olarak çalışıyorum.", "Meslekten bahsederken"),
    ("is", "a2", "What do you do for a living?", "Ne işle uğraşıyorsunuz?", "Meslek sorarken"),
    ("is", "a2", "I work in an office.", "Bir ofiste çalışıyorum.", "Çalışma yerinden bahsederken"),
    ("is", "a2", "What time do you start work?", "Ne zaman işe başlıyorsunuz?", "İş saatinden bahsederken"),
    ("is", "b1", "I have a meeting at ten.", "On da bir toplantım var.", "Toplantı planları"),
    ("is", "b1", "Could you send me the report by email?", "Raporu e-posta ile gönderebilir misiniz?", "İş talebinde bulunurken"),
    ("is", "b1", "I'm currently working on a project.", "Şu anda bir proje üzerinde çalışıyorum.", "Projeden bahsederken"),
    ("is", "b1", "Can we reschedule the meeting?", "Toplantıyı yeniden planlayabilir miyiz?", "Toplantı"),
    ("is", "b2", "Let's schedule a follow-up call.", "Geri dönüş görüşmesi planlayalım.", "İş planlamasında"),
    ("is", "b2", "I'm currently working on a new project.", "Şu anda yeni bir proje üzerinde çalışıyorum.", "Projeden bahsederken"),
    ("is", "b2", "I need to speak with the manager.", "Müdürle konuşmam gerekiyor.", "Yönetici ile görüşmek"),
    ("is", "b2", "Could you please clarify this point?", "Bu noktayı netleştirebilir misiniz, lütfen?", "Açıklama"),
    ("is", "c1", "I'd like to propose a more efficient workflow.", "Daha verimli bir iş akışı önermak istiyorum.", "İyileştirme önerisinde bulunurken"),
    ("is", "c1", "I'd like to request a day off next week.", "Gelecek hafta bir izin istemek istiyorum.", "İzin talebi"),
    ("is", "c1", "Could we discuss the project deadline?", "Proje teslim tarihini tartışabilir miyiz?", "Deadline"),
    ("is", "c1", "I'm writing to follow up on our last conversation.", "Geçtiğimiz görüşmemizi takip ederek yazıyorum.", "Takip"),
    ("is", "c2", "Let's touch base next week to review progress.", "İlerlemeyi incelemek için gelecek hafta görüşelim.", "Takip toplantısı"),
    ("is", "c2", "I would appreciate your feedback on this matter.", "Bu konuda geri bildiriminizi beklerim.", "Geri bildirim"),
    ("is", "c2", "Could you please review the attached document?", "Ekli belgeyi gözden geçirir misiniz?", "Belge inceleme"),
    ("is", "b1", "I need to print some documents.", "Belirli belgeleri yazdırmam gerekiyor.", "Belge"),
    ("is", "a2", "I have an appointment at three.", "Üçte bir randevum var.", "Randevu"),
    ("is", "b2", "I'm responsible for the marketing team.", "Pazarlama ekibinden sorumluyum.", "Ekip"),
    ("is", "c1", "Let's finalize the agenda before the meeting.", "Toplantıdan önce gündemi netleştirelim.", "Gündem"),
    ("is", "c2", "I'd like to schedule a performance review.", "Performans değerlendirme görüşmesi planlamak istiyorum.", "Değerlendirme"),
    ("is", "b1", "Can you explain this task to me?", "Bu görevi bana açıklayabilir misiniz?", "Görev"),
    ("is", "a2", "I'm not available on Friday.", "Cuma günü müsait değilim.", "Müsaitlik"),
    ("is", "b2", "We need to hire a new assistant.", "Yeni bir asistan işe almalıyız.", "İşe alma"),

    # ---------- Yemek Siparişi ----------
    ("yemek", "a1", "A table for two, please.", "İki kişi için bir masa, lütfen.", "Restoranda masa istemek"),
    ("yemek", "a1", "I would like water.", "Su istiyorum.", "İçecek siparişi"),
    ("yemek", "a1", "I'm hungry.", "Acıkmışım.", "Açlık belirtmek"),
    ("yemek", "a1", "I'd like a glass of orange juice.", "Bir bardak portakal suyu istiyorum.", "Meyve suyu"),
    ("yemek", "a2", "Can I see the menu, please?", "Menüyü görebilir miyim, lütfen?", "Menü istemek"),
    ("yemek", "a2", "I'd like to order a coffee.", "Bir kahve sipariş etmek istiyorum.", "İçecek siparişi"),
    ("yemek", "a2", "What do you recommend?", "Ne önerirsiniz?", "Öneri istemek"),
    ("yemek", "a2", "What's the soup of the day?", "Günlük çorba ne?", "Çorba"),
    ("yemek", "b1", "Is this dish spicy?", "Bu yiyecek acı mı?", "Yemek hakkındaki soru"),
    ("yemek", "b1", "Could I have the bill, please?", "Hesabı alabilir miyim, lütfen?", "Hesap istemek"),
    ("yemek", "b1", "I'm a vegetarian.", "Vejetaryenim.", "Diyet"),
    ("yemek", "b1", "I don't eat meat.", "Et yemem.", "Diyet"),
    ("yemek", "b1", "Can I pay by credit card?", "Kredi kartıyla ödeyebilir miyim?", "Ödeme"),
    ("yemek", "b2", "I'm allergic to nuts.", "Bıyıklara alerjim var.", "Alerji bildirmek"),
    ("yemek", "b2", "Can you recommend something vegetarian?", "Vejetaryen bir şey önerir misiniz?", "Öneri istemek"),
    ("yemek", "b2", "This is delicious.", "Bu çok lezzetli.", "Yemeği beğenmek"),
    ("yemek", "b2", "Can I have this to go?", "Bunu paketleyebilir misiniz?", "Paketleme"),
    ("yemek", "b2", "Do you have any gluten-free options?", "Glütensiz bir seçeneğiniz var mı?", "Glütensiz seçenek"),
    ("yemek", "b2", "Is there a children's menu?", "Çocuk menüsü var mı?", "Çocuk menüsü"),
    ("yemek", "c1", "I'd like my steak medium-rare, please.", "Bifterimi orta az pişmiş istiyorum, lütfen.", "Pişirme tercihi"),
    ("yemek", "c1", "Could you tell me what's in this dish?", "Bu yemeğin içinde neler var diye söyleyebilir misiniz?", "İçerik"),
    ("yemek", "c1", "Is there a service charge included?", "Servis ücreti dahil mi?", "Ücret"),
    ("yemek", "c1", "Could we sit by the window?", "Pencere yanında oturabilir miyiz?", "Masa tercihi"),
    ("yemek", "c1", "Is this dish gluten-free?", "Bu yemek glütensiz mi?", "Glütensiz"),
    ("yemek", "c2", "This is absolutely delicious, compliments to the chef.", "Bu kesinlikle lezzetli, şef'e tebrikler.", "Yemeği beğenmek"),
    ("yemek", "c2", "I'd like to make a reservation for four people.", "Dört kişi için rezervasyon yaptırmak istiyorum.", "Rezervasyon"),
    ("yemek", "c2", "Can you recommend a good wine to go with this?", "Bunu eşlicek iyi bir şarap önerir misiniz?", "Şarap önerisi"),
    ("yemek", "c2", "I'd like to compliment the chef on the excellent meal.", "Mükemmel yemek için şefi tebrik etmek istiyorum.", "Teşekkür"),
    ("yemek", "c2", "Could you bring us some napkins?", "Bize bir kağıt havlu getirir misiniz?", "Havlu"),
    ("yemek", "a2", "I'd like to try the house special.", "Ev özelini denemek istiyorum.", "Özel yemek"),

    # ---------- Ulaşım ----------
    ("ulasim", "a1", "One ticket, please.", "Bir bilet, lütfen.", "Bilet satın almak"),
    ("ulasim", "a1", "Where does this bus go?", "Bu otobüs nereye gidiyor?", "Otobüs rotası soruyor"),
    ("ulasim", "a1", "I need a taxi.", "Bir taksi lazım.", "Taksi"),
    ("ulasim", "a2", "How much is a ticket to the airport?", "Havalimanı bileti ne kadarlık?", "Fiyat soruyor"),
    ("ulasim", "a2", "Does this train stop at Izmir?", "Bu tren İzmir'de duruyor mu?", "Tren durağı soruyor"),
    ("ulasim", "a2", "What time does the last bus leave?", "Son otobüs ne zaman kalkıyor?", "Otobüs saati"),
    ("ulasim", "a2", "I'd like to buy a round-trip ticket.", "Gidiş-dönüş bilet almak istiyorum.", "Bilet"),
    ("ulasim", "b1", "I'd like to reserve a seat.", "Bir koltuk ayırmak istiyorum.", "Koltuk rezerve etmek"),
    ("ulasim", "b1", "What time does the next flight leave?", "Sonraki uçuş ne zaman kalkıyor?", "Uçuş saati soruyor"),
    ("ulasim", "b1", "Where can I rent a car?", "Arabayı nereden kiralayabilirim?", "Araç kiralama"),
    ("ulasim", "b1", "Is there a direct flight to Istanbul?", "İstanbul'a doğrudan bir uçuş var mı?", "Uçuş"),
    ("ulasim", "b1", "Does this bus go to the city center?", "Bu otobüs şehre gider mi?", "Rota"),
    ("ulasim", "b2", "Where is the baggage claim?", "Bagaj teslimatı nerede?", "Havalimanı ergisi soruyor"),
    ("ulasim", "b2", "Can I change my reservation?", "Rezervasyonumu değiştirebilir miyim?", "Rezervasyon değişikliği"),
    ("ulasim", "b2", "Can I get a refund for this ticket?", "Bu bilet için iade alabilir miyim?", "İade"),
    ("ulasim", "b2", "How long does the journey take?", "Yolculuk ne kadar sürer?", "Süre"),
    ("ulasim", "b2", "Where is the nearest bus stop?", "En yakın otobüs durağı nerede?", "Otobüs"),
    ("ulasim", "b2", "Is there a lounge at the airport?", "Havalimanada bir salon var mı?", "Salon"),
    ("ulasim", "c1", "I'm looking for the taxi stand.", "Taksi durağını arıyorum.", "Taksi durağı arıyor"),
    ("ulasim", "c1", "Could you tell me where the check-in counter is?", "Check-in şalteri nerede?", "Check-in"),
    ("ulasim", "c1", "I'd like to change my seat to a window seat.", "Koltuğumu pencere kenarına değiştirmek istiyorum.", "Koltuk"),
    ("ulasim", "c1", "Can I check in online?", "Online check-in yapabilir miyim?", "Check-in"),
    ("ulasim", "c2", "Could you tell me the platform number for the express train?", "Hızlı trenin peron numarasını söyleyebilir misiniz?", "Peron numarası soruyor"),
    ("ulasim", "c2", "What time does the train arrive at the destination?", "Tren varışta ne zaman varıyor?", "Tren saati"),
    ("ulasim", "c2", "I'd like to upgrade to business class.", "Business sınıfına yükseltme istiyorum.", "Sınıf"),
    ("ulasim", "c2", "Could you tell me the schedule for tomorrow's flights?", "Yarınki uçuş programını söyleyebilir misiniz?", "Program"),
    ("ulasim", "a1", "Where is the nearest taxi stand?", "En yakın taksi durağı nerede?", "Taksi durağı"),
    ("ulasim", "b2", "Is the train delayed?", "Tren gecikti mi?", "Gecikme"),
    ("ulasim", "a2", "I missed my flight.", "Uçuşumu kaçırdım.", "Uçuş"),
    ("ulasim", "b1", "Where is the platform for this train?", "Bu trenin peronu nerede?", "Peron"),

    # ---------- Günlük Yaşam ----------
    ("gunluk", "a1", "Good morning.", "Günaydın.", "Sabah selamı"),
    ("gunluk", "a1", "Thank you very much.", "Çok teşekkür ederim.", "Teşekkür ederken"),
    ("gunluk", "a1", "I don't understand.", "Anlamıyorum.", "Anlamadığını belirtmek"),
    ("gunluk", "a1", "Good night.", "İyi geceler.", "Gece selamı"),
    ("gunluk", "a1", "See you later.", "Sonra görüşürüz.", "Vedalaşma"),
    ("gunluk", "a2", "What time is it?", "Saat kaç?", "Saat soruyor"),
    ("gunluk", "a2", "I live in Istanbul.", "İstanbul'da yaşıyorum.", "Yaşadığı yerden bahsetmek"),
    ("gunluk", "a2", "What's your phone number?", "Telefon numaranız nedir?", "Telefon numarası"),
    ("gunluk", "a2", "Where do you live?", "Nerede yaşıyorsunuz?", "Yaşadığı yer"),
    ("gunluk", "a2", "I work from Monday to Friday.", "Pazartesi'den Cuma'ya kadar çalışıyorum.", "Çalışma günü"),
    ("gunluk", "a2", "Do you have any free time tomorrow?", "Yarın boş vakitiniz var mı?", "Boş zaman"),
    ("gunluk", "b1", "I'd like to make an appointment.", "Randevu almak istiyorum.", "Randevu almak"),
    ("gunluk", "b1", "Can you speak more slowly, please?", "Daha yavaş konuşabilir misiniz, lütfen?", "Konuşma hızı isteği"),
    ("gunluk", "b1", "I'm sorry, I didn't catch that.", "Üzgünüm, anlamadım.", "Anlamadığını belirtmek"),
    ("gunluk", "b1", "I need to buy some groceries.", "Biraz market alışverişi yapmalıyım.", "Alışveriş"),
    ("gunluk", "b1", "What's the weather like today?", "Bugün hava nasıl?", "Hava"),
    ("gunluk", "b2", "Could you repeat that, please?", "Bunu tekrar edebilir misiniz, lütfen?", "Tekrar istemek"),
    ("gunluk", "b2", "I'm busy this afternoon.", "Bu öğleden sonra meşgulüm.", "Müsaitlik"),
    ("gunluk", "b2", "What are your plans for the weekend?", "Hafta sonu planlarınız neler?", "Plan"),
    ("gunluk", "b2", "I'd like to cancel my appointment.", "Randevumu iptal etmek istiyorum.", "İptal"),
    ("gunluk", "b2", "Could you help me fill out this form?", "Bu formu doldurmamda yardım eder misiniz?", "Form"),
    ("gunluk", "b2", "What time does the store open?", "Mağaza ne zaman açılıyor?", "Mağaza saati"),
    ("gunluk", "c1", "Could you please explain that again?", "Bunu tekrar açıklayabilir misiniz, lütfen?", "Açıklama"),
    ("gunluk", "c1", "I'm looking for a place to live.", "Yaşayacak bir yer arıyorum.", "Ev arama"),
    ("gunluk", "c1", "What time do you usually wake up?", "Genellikle ne zaman uyanıyorsunuz?", "Alışkanlık"),
    ("gunluk", "c1", "I'd like to open a bank account.", "Bir banka hesabı açmak istiyorum.", "Banka"),
    ("gunluk", "c2", "It's been a pleasure talking to you.", "Sizinle konuştuğuma memnun oldum.", "Görüşmeyi bitirmek"),
    ("gunluk", "c2", "I'd like to thank you for your help.", "Yardımınız için teşekkür etmek istiyorum.", "Teşekkür"),
    ("gunluk", "c2", "Take care and have a good day.", "Kendinize iyi bakın, iyi günler dilerim.", "Vedalaşma"),
    ("gunluk", "c2", "I really appreciate your kindness.", "Nazikliğiniz için gerçekten minnettarım.", "Teşekkür"),

    # ---------- Günlük Konuşmalar ----------
    ("sohbet", "a1", "How are you?", "Nasılsın?", "Selamlaşma"),
    ("sohbet", "a1", "I'm fine, thank you.", "İyiyim, teşekkür ederim.", "Cevap"),
    ("sohbet", "a1", "What's your name?", "Adınız nedir?", "İsim soru"),
    ("sohbet", "a1", "Where are you from?", "Nerelisiniz?", "Köken soru"),
    ("sohbet", "a1", "Nice weather today, isn't it?", "Bugün hava güzel, değil mi?", "Hava"),
    ("sohbet", "a2", "How's it going?", "Nasıl gidiyor?", "Selamlaşma"),
    ("sohbet", "a2", "Not bad, thanks.", "Kötü değil, teşekkürler.", "Cevap"),
    ("sohbet", "a2", "What do you do in your free time?", "Boş zamanınızda ne yapıyorsunuz?", "Hobi"),
    ("sohbet", "a2", "I like reading books.", "Kitap okumayı severim.", "Hobi"),
    ("sohbet", "a2", "What time do you usually go to bed?", "Genellikle ne zaman yatağa yatıyorsunuz?", "Alışkanlık"),
    ("sohbet", "b1", "How's your family?", "Aileniz nasıl?", "Aile"),
    ("sohbet", "b1", "Do you have any brothers or sisters?", "Kardeşiniz var mı?", "Aile"),
    ("sohbet", "b1", "What's the weather like today?", "Bugün hava nasıl?", "Hava"),
    ("sohbet", "b1", "I'm planning a trip to London.", "Londra'ya bir seyahat planlıyorum.", "Seyahat"),
    ("sohbet", "b1", "I'm thinking of moving to a new city.", "Yeni bir şehre taşınmayı düşünüyorum.", "Taşınma"),
    ("sohbet", "b2", "Have you been to Istanbul before?", "Daha önce İstanbul'da olduysunuz mu?", "Seyahat"),
    ("sohbet", "b2", "What kind of music do you like?", "Hangi tür müziği seversiniz?", "Müzik"),
    ("sohbet", "b2", "I've been learning English for two years.", "İki yıldır İngilizce öğreniyorum.", "Öğrenme"),
    ("sohbet", "b2", "Do you prefer coffee or tea?", "Kahve mi yoksa çay mı tercih edersiniz?", "İçecek tercihi"),
    ("sohbet", "b2", "Do you enjoy cooking?", "Mutfakta çalışmayı seviyor musunuz?", "Yemek"),
    ("sohbet", "b2", "What's your favorite season?", "Hangi mevsim size en çok geliyor?", "Mevsim"),
    ("sohbet", "c1", "What do you think about this movie?", "Bu film hakkında ne düşünüyorsunuz?", "Film"),
    ("sohbet", "c1", "I'd recommend visiting the old city.", "Eski şehri ziyaret etmenizi öneririm.", "Öneri"),
    ("sohbet", "c1", "Could you tell me more about yourself?", "Kendiniz hakkında daha fazla şey söyleyebilir misiniz?", "Kendini tanıtma"),
    ("sohbet", "c1", "Have you read any good books lately?", "Son zamanda iyi bir kitap okudunuz mu?", "Kitap"),
    ("sohbet", "c1", "I completely agree with you.", "Sizinle tamamen razıyım.", "Razı olma"),
    ("sohbet", "c1", "Could we continue this conversation later?", "Bu konuşmayı daha sonra devam ettirebilir miyiz?", "Konuşma"),
    ("sohbet", "c2", "It's really nice to meet you.", "Sizi tanımanın gerçekten güzel.", "Tanışma"),
    ("sohbet", "c2", "I've been meaning to call you for weeks.", "Haftalar incelikle sizi aramayı düşünüyordum.", "Arama"),
    ("sohbet", "c2", "Long time no see.", "Uzun süredir görüşmüyoruz.", "Karşılaşma"),

    # ---------- Günlük Yaşam ve Rutinler (Başlangıç / Temel Seviye - A1/A2) ----------
    # Morning & Evening Routine
    ("sohbet", "a1", "What time do you wake up in the morning?", "Sabahları saat kaçta kalkarsın?", "Sabah rutini"),
    ("sohbet", "a1", "I wake up at seven o'clock.", "Saat yedede kalkarım.", "Sabah rutini"),
    ("sohbet", "a1", "What do you have for breakfast?", "Kahvaltada ne yersin?", "Kahvaltı"),
    ("sohbet", "a1", "I usually have bread and cheese.", "Genellikle ekmek ve peynir yerim.", "Kahvaltı"),
    ("sohbet", "a1", "Do you drink coffee in the morning?", "Sabah kahve içiyor musun?", "Kahve alışkanlığı"),
    ("sohbet", "a1", "What time do you go to bed?", "Ne zaman yatarsın?", "Akşam rutini"),
    ("sohbet", "a2", "I usually go to bed around eleven.", "Genellikle on bir civarında yatarım.", "Akşam rutini"),
    ("sohbet", "a2", "How do you start your day?", "Günün nasıl başlar?", "Sabah rutini"),
    ("sohbet", "a2", "I like to exercise in the morning.", "Sabah spor yapmayı severim.", "Spor alışkanlığı"),
    ("sohbet", "a2", "What's your morning routine?", "Sabah rutinin nasıl?", "Sabah rutini"),

    # Family & Friends
    ("sohbet", "a1", "How many people are in your family?", "Ailenizde kaç kişi var?", "Aile"),
    ("sohbet", "a1", "I have a brother and a sister.", "Bir erkek kardeşim ve bir kız kardeşim var.", "Aile"),
    ("sohbet", "a1", "Who is your best friend?", "En yakın arkadaşın kim?", "Arkadaş"),
    ("sohbet", "a1", "My best friend is Ahmet.", "En yakın arkadaşım Ahmet.", "Arkadaş"),
    ("sohbet", "a2", "Do you have a big family?", "Büyük bir aileniz var mı?", "Aile"),
    ("sohbet", "a2", "How often do you see your friends?", "Arkadaşlarınızı ne sıklıkla görürsünüz?", "Arkadaş"),
    ("sohbet", "a2", "I visit my parents on weekends.", "Hafta sonları ailemi ziyaret ederim.", "Aile ziyareti"),
    ("sohbet", "a2", "We have dinner together every Sunday.", "Her Pazar birlikte akşam yemeği yeriz.", "Aile ritüeli"),

    # Hobbies & Free Time
    ("sohbet", "a1", "What do you do in your free time?", "Boş zamanında ne yaparsın?", "Hobi"),
    ("sohbet", "a1", "I like listening to music.", "Müzik dinlemeyi severim.", "Hobi"),
    ("sohbet", "a1", "Do you like reading?", "Okumayı sever misin?", "Hobi"),
    ("sohbet", "a2", "What are your hobbies?", "Hobilerin neler?", "Hobi"),
    ("sohbet", "a2", "I enjoy playing football.", "Futbol oynamayı severim.", "Spor"),
    ("sohbet", "a2", "How often do you go to the cinema?", "Ne sıklıkla sinemaya gidersin?", "Eğlence"),
    ("sohbet", "a2", "I like walking in the park.", "Parkta yürüyüş yapmayı severim.", "Aktivite"),

    # Weather
    ("sohbet", "a1", "How is the weather today?", "Bugün hava nasıl?", "Hava"),
    ("sohbet", "a1", "It is sunny today.", "Bugün güneşli.", "Hava"),
    ("sohbet", "a1", "Do you like rain?", "Yağmuru sever misin?", "Hava tercihi"),
    ("sohbet", "a2", "What's the weather like tomorrow?", "Yarın hava nasıl olacak?", "Hava tahmini"),
    ("sohbet", "a2", "I prefer warm weather.", "Sıcak havayı tercih ederim.", "Hava tercihi"),
    ("sohbet", "a2", "It's very cold in winter.", "Kışın çok soğuk.", "Mevsim"),

    # Shopping
    ("sohbet", "a1", "Do you like shopping?", "Alışveriş yapmayı sever misin?", "Alışveriş"),
    ("sohbet", "a1", "I pay with cash.", "Nakit öderim.", "Ödeme"),
    ("sohbet", "a2", "Do you prefer cash or card?", "Nakit mi yoksa kart mı tercih edersin?", "Ödeme yöntemi"),
    ("sohbet", "a2", "I usually pay by credit card.", "Genellikle kredi kartıyla öderim.", "Ödeme yöntemi"),
    ("sohbet", "a2", "Where do you buy your clothes?", "Kıyafetlerini nereden alırsın?", "Alışveriş yeri"),

    # ---------- Sosyal Hayat ve Deneyimler (Orta Seviye - B1/B2) ----------
    # Food & Cooking
    ("sohbet", "b1", "What's your favorite cuisine?", "En sevdiğin mutfak hangisi?", "Yemek tercihi"),
    ("sohbet", "b1", "Do you cook at home or eat out?", "Evde yemek yapar mısın yoksa dışarıda mı yersin?", "Yemek alışkanlığı"),
    ("sohbet", "b1", "I love cooking Italian food.", "İtalyan mutfağını yapmayı severim.", "Yemek yapma"),
    ("sohbet", "b1", "What's the best meal you've ever had?", "Hayatında yediğin en iyi yemek neydi?", "Yemek deneyimi"),
    ("sohbet", "b2", "Do you have any food allergies?", "Gıda alerjiniz var mı?", "Alerji"),
    ("sohbet", "b2", "I'm trying to eat healthier these days.", "Bu günler daha sağlıklı beslenmeye çalışıyorum.", "Sağlıklı beslenme"),
    ("sohbet", "b2", "What's a typical dish from your country?", "Ülkenizden tipik bir yemek nedir?", "Kültürel yemek"),
    ("sohbet", "b2", "Have you ever tried sushi?", "Hiç suşi yediniz mi?", "Yemek deneyimi"),

    # Travel & Holidays
    ("sohbet", "b1", "Where did you go on your last holiday?", "En son tatilde nereye gittin?", "Tatil"),
    ("sohbet", "b1", "I went to Antalya last summer.", "Geçen yaz Antalyaya gittim.", "Tatil"),
    ("sohbet", "b1", "What's your dream destination?", "Hayalindeki tatil yeri neresidir?", "Rüya tatili"),
    ("sohbet", "b1", "Do you prefer beach or mountain holidays?", "Deniz mi yoksa dağ mı tatilini tercih edersin?", "Tatil tipi"),
    ("sohbet", "b2", "What's the most memorable trip you've had?", "Hayatındaki en unutulmaz tatil hangisiydi?", "Unutulmaz tatil"),
    ("sohbet", "b2", "I'd love to visit Japan someday.", "Bir gün Japonya'yı ziyaret etmek isterim.", "Seyahat hayali"),
    ("sohbet", "b2", "Do you like traveling alone or with friends?", "Yalnız mı yoksa arkadaşlarınla mı seyahat etmeyi tercih edersin?", "Seyahat tipi"),
    ("sohbet", "b2", "Have you ever missed a flight?", "Hiç uçuşunuzu kaçırdınız mı?", "Seyahat deneyimi"),

    # Movies & TV Shows
    ("sohbet", "b1", "What's your favorite movie?", "En sevdiğin film hangisi?", "Film"),
    ("sohbet", "b1", "Do you watch TV series?", "Dizi izliyor musun?", "Dizi"),
    ("sohbet", "b1", "I've been watching a great series lately.", "Son zamanlarda harika bir dizi izliyorum.", "Dizi"),
    ("sohbet", "b2", "What kind of movies do you like?", "Hangi tür filmleri seversin?", "Film türü"),
    ("sohbet", "b2", "Have you seen any good movies recently?", "Son zamanlarda iyi bir film önerin var mı?", "Film önerisi"),
    ("sohbet", "b2", "I prefer documentaries over action movies.", "Aksiyon filmlerine belgeselleri tercih ederim.", "Film tercihi"),
    ("sohbet", "b2", "What's the last movie you watched in the cinema?", "Sinemada izlediğin son film neydi?", "Sinema"),

    # Music & Books
    ("sohbet", "b1", "What kind of music do you listen to?", "Ne tür müzikler dinlersin?", "Müzik"),
    ("sohbet", "b1", "I listen to pop music.", "Pop müziği dinlerim.", "Müzik"),
    ("sohbet", "b1", "Do you play any instruments?", "Enstruman çalıyor musun?", "Müzik"),
    ("sohbet", "b2", "What's your favorite band?", "En sevdiğin grup hangisi?", "Müzik"),
    ("sohbet", "b2", "Are you reading anything interesting right now?", "Şu an ilginç bir kitap okuyor musun?", "Kitap"),
    ("sohbet", "b2", "I prefer reading mystery novels.", "Gizem romanlarını okumayı tercih ederim.", "Kitap türü"),
    ("sohbet", "b2", "Who's your favorite author?", "En sevdiğin yazar kim?", "Yazar"),
    ("sohbet", "b2", "Do you prefer paper books or e-books?", "Kağıt kitap mı yoksa e-kitap mı tercih edersin?", "Kitap formatı"),

    # Work & Studies
    ("sohbet", "b1", "What do you do for a living?", "Ne iş yapıyorsun?", "Meslek"),
    ("sohbet", "b1", "I work as a software engineer.", "Yazılım mühendisi olarak çalışıyorum.", "Meslek"),
    ("sohbet", "b1", "Where do you study?", "Nerede okuyorsun?", "Eğitim"),
    ("sohbet", "b2", "Do you enjoy your job?", "İşini seviyor musun?", "İş memnuniyeti"),
    ("sohbet", "b2", "What's the best part of your job?", "İşinin en iyi yanı ne?", "İş"),
    ("sohbet", "b2", "I'm thinking of changing careers.", "Kariyer değiştirmeyi düşünüyorum.", "Kariyer"),
    ("sohbet", "b2", "What did you study at university?", "Üniversitede ne okudun?", "Eğitim"),

    # ---------- Fikir Belirtme ve Tartışma (İleri Seviye - C1/C2) ----------
    # Technology & AI
    ("sohbet", "c1", "Do you think smartphones make our lives easier?", "Akıllı telefonlar hayatımızı kolaylaştırıyor mu?", "Teknoloji"),
    ("sohbet", "c1", "How has technology changed the way we communicate?", "Teknoloji iletişimimizi nasıl değiştirdi?", "Teknoloji"),
    ("sohbet", "c1", "I'm concerned about privacy with all these apps.", "Bu uygulamalarla gizlilik konusunda endişeliyim.", "Gizlilik"),
    ("sohbet", "c2", "Do you think AI will replace human jobs?", "Yapay zeka insan işlerini yerine getirecek mi?", "Yapay zeka"),
    ("sohbet", "c2", "We need to be careful about data security.", "Veri güvenliği hakkında dikkatli olmalıyız.", "Güvenlik"),
    ("sohbet", "c2", "Technology is advancing faster than we can adapt.", "Teknoloji uyum sağlayabileceğimizden daha hızlı gelişiyor.", "Teknoloji etki"),
    ("sohbet", "c2", "Social media has both positive and negative effects.", "Sosyal medyanın hem olumlu hem olumsuz etkileri var.", "Sosyal medya"),

    # Health & Lifestyle
    ("sohbet", "c1", "Do you think healthy lifestyle trends are permanent?", "Sağlıklı yaşam trendleri kalıcı mı yoksa geçici mi?", "Sağlıklı yaşam"),
    ("sohbet", "c1", "Mental health is as important as physical health.", "Zihinsel sağlık bedensel sağlık kadar önemli.", "Sağlık"),
    ("sohbet", "c2", "Work-life balance is crucial for well-being.", "İş-yaşam dengesi refah için hayati.", "Denge"),
    ("sohbet", "c2", "Preventive healthcare should be a priority.", "Koruyucu sağlık öncelik olmalı.", "Sağlık politikası"),

    # Environment
    ("sohbet", "c1", "What can we do to reduce plastic waste?", "Plastik atığı azaltmak için ne yapabiliriz?", "Çevre"),
    ("sohbet", "c1", "Climate change affects everyone.", "İklim değişikliği herkesi etkiler.", "İklim"),
    ("sohbet", "c2", "Individual actions can make a difference for the environment.", "Bireysel eylemler çevre için fark yaratabilir.", "Çevre sorumluluğu"),
    ("sohbet", "c2", "We need more renewable energy investments.", "Yenilenebilir enerjiye daha fazla yatırım gerek.", "Enerji"),

    # Future Goals
    ("sohbet", "c1", "Where do you see yourself in five years?", "Beş yıl sonra kendini nerede görüyorsun?", "Gelecek planı"),
    ("sohbet", "c1", "What are your goals for this year?", "Bu yılki hedeflerin neler?", "Yıllık hedef"),
    ("sohbet", "c2", "I'm planning to start my own business.", "Kendi işimi kurmayı planlıyorum.", "Girişimcilik"),
    ("sohbet", "c2", "Lifelong learning is essential in today's world.", "Yaşam boyu öğrenme bugünün dünyasında vazgeçilmez.", "Öğrenme"),
]

DIALOGUE_SCENARIOS = [
    {"slug": "sokak", "name_tr": "Sokakta", "name_en": "On the Street", "icon": "map-pin", "sort_order": 1},
    {"slug": "is", "name_tr": "İş Yeri", "name_en": "At Work", "icon": "briefcase", "sort_order": 2},
    {"slug": "yemek", "name_tr": "Yemek Siparişi", "name_en": "Food Ordering", "icon": "utensils", "sort_order": 3},
    {"slug": "ulasim", "name_tr": "Ulaşım", "name_en": "Transportation", "icon": "bus", "sort_order": 4},
    {"slug": "gunluk", "name_tr": "Günlük Yaşam", "name_en": "Daily Life", "icon": "clock", "sort_order": 5},
    {"slug": "sohbet", "name_tr": "Günlük Konuşmalar", "name_en": "Daily Conversations", "icon": "message-circle", "sort_order": 6},
    {"slug": "restoran", "name_tr": "Restoran", "name_en": "Restaurant", "icon": "utensils", "sort_order": 7},
    {"slug": "otel", "name_tr": "Otel", "name_en": "Hotel", "icon": "bed", "sort_order": 8},
]

# Bump this whenever DIALOGUE_LINES changes so existing databases are rebuilt.
DIALOGUE_DATA_VERSION = "2026-11-09-dialogues-4-per-level"

# (scenario_slug, speaker, cefr, en, tr, line_order)
DIALOGUE_LINES = [
    # ---------- Sokakta / On the Street ----------
    # A1
    ("sokak", "A", "a1", "Excuse me, where is the bus stop?", "Affedersiniz, otobüs durağı nerede?", 1),
    ("sokak", "B", "a1", "It is straight ahead, on the right.", "Düz gidin, sağda.", 2),
    ("sokak", "A", "a1", "Is it far from here?", "Buradan uzak mı?", 3),
    ("sokak", "B", "a1", "No, it is only two minutes on foot.", "Hayır, yürüyerek sadece iki dakika.", 4),
    ("sokak", "A", "a1", "Thank you. And where can I buy a ticket?", "Teşekkür ederim. Bilet nereden alabilirim?", 5),
    ("sokak", "B", "a1", "You can buy one at the machine over there.", "Şuradaki makineden alabilirsiniz.", 6),
    ("sokak", "A", "a1", "Great. Have a nice day!", "Harika. İyi günler!", 7),
    ("sokak", "B", "a1", "You too. Good luck!", "Size de. İyi şanslar!", 8),
    # A2
    ("sokak", "A", "a2", "Can you help me find the pharmacy?", "Eczaneyi bulmama yardım edebilir misiniz?", 1),
    ("sokak", "B", "a2", "Of course. Go two blocks and turn left.", "Elbette. İki blok gidin ve sola dönün.", 2),
    ("sokak", "A", "a2", "Is it open on Sundays?", "Pazar günleri açık mı?", 3),
    ("sokak", "B", "a2", "Yes, but it closes early at six.", "Evet, ama altıda erken kapanıyor.", 4),
    ("sokak", "A", "a2", "I also need a bank. Is there one nearby?", "Bir de bankaya ihtiyacım var. Yakında var mı?", 5),
    ("sokak", "B", "a2", "There is one across from the pharmacy.", "Eczanenin karşısında bir tane var.", 6),
    ("sokak", "A", "a2", "That is very convenient. Thanks a lot.", "Bu çok işime yarar. Çok teşekkürler.", 7),
    ("sokak", "B", "a2", "No problem. I hope you find everything.", "Rica ederim. Umarım her şeyi bulursunuz.", 8),
    # B1
    ("sokak", "A", "b1", "I'm looking for a gift for my sister.", "Kız kardeşim için bir hediye arıyorum.", 1),
    ("sokak", "B", "b1", "What does she like?", "Nelerden hoşlanır?", 2),
    ("sokak", "A", "b1", "She likes handmade jewelry and scarves.", "El yapımı takı ve atkılardan hoşlanır.", 3),
    ("sokak", "B", "b1", "You should try the shop on the corner.", "Köşedeki dükkânı denemelisiniz.", 4),
    ("sokak", "A", "b1", "Is it expensive?", "Pahalı mı?", 5),
    ("sokak", "B", "b1", "Not really. The prices are quite reasonable.", "Pek sayılmaz. Fiyatlar oldukça uygun.", 6),
    ("sokak", "A", "b1", "Do they accept cards?", "Kart kabul ediyorlar mı?", 7),
    ("sokak", "B", "b1", "Yes, and they also offer gift wrapping.", "Evet, ayrıca hediye paketi de yapıyorlar.", 8),
    # B2
    ("sokak", "A", "b2", "Do you know if this street is safe at night?", "Bu sokağın geceleri güvenli olup olmadığını biliyor musunuz?", 1),
    ("sokak", "B", "b2", "Generally yes, but I would avoid the alley after dark.", "Genelde evet, ama karanlıktan sonra ara sokaktan kaçınırım.", 2),
    ("sokak", "A", "b2", "Why is that?", "Neden?", 3),
    ("sokak", "B", "b2", "The lighting is poor and there are few people around.", "Aydınlatma zayıf ve etrafta az insan oluyor.", 4),
    ("sokak", "A", "b2", "Thank you for the warning.", "Uyarınız için teşekkür ederim.", 5),
    ("sokak", "B", "b2", "You are welcome. Just stay on the main road.", "Rica ederim. Sadece ana yolda kalın.", 6),
    ("sokak", "A", "b2", "I will. Is there a taxi stand nearby?", "Öyle yapacağım. Yakında taksi durağı var mı?", 7),
    ("sokak", "B", "b2", "Yes, right next to the coffee shop.", "Evet, kafenin hemen yanında.", 8),
    # C1
    ("sokak", "A", "c1", "I wonder how the city has changed over the years.", "Şehrin yıllar içinde nasıl değiştiğini merak ediyorum.", 1),
    ("sokak", "B", "c1", "It has become much more crowded and modern.", "Çok daha kalabalık ve modern hale geldi.", 2),
    ("sokak", "A", "c1", "Do you think the old neighbourhood still keeps its charm?", "Sence eski mahalle hâlâ çekiciliğini koruyor mu?", 3),
    ("sokak", "B", "c1", "Partially, but many traditional shops have closed.", "Kısmen, ama birçok geleneksel dükkân kapandı.", 4),
    ("sokak", "A", "c1", "That is a shame. What replaced them?", "Yazık. Yerlerine ne geldi?", 5),
    ("sokak", "B", "c1", "Mostly chain stores and expensive cafés.", "Çoğunlukla zincir mağazalar ve pahalı kafeler.", 6),
    ("sokak", "A", "c1", "Do the long-time residents still live here?", "Uzun zamandır burada yaşayanlar hâlâ burada mı?", 7),
    ("sokak", "B", "c1", "Some do, but rising rents have forced many to leave.", "Bazıları evet, ama artan kiralar çoğunu gitmeye zorladı.", 8),
    # C2
    ("sokak", "A", "c2", "The gentrification of this district is quite evident.", "Bu semtin soylulaştırılması oldukça belirgin.", 1),
    ("sokak", "B", "c2", "Indeed, long-time residents are being pushed out by rising rents.", "Gerçekten de, uzun süredir yaşayan sakinler artan kiralar yüzünden dışarı itiliyor.", 2),
    ("sokak", "A", "c2", "Local authorities seem reluctant to intervene.", "Yerel yetkililer müdahale etmeye isteksiz görünüyor.", 3),
    ("sokak", "B", "c2", "They argue that investment is essential for urban renewal.", "Yatırımın kentsel yenilenme için şart olduğunu savunuyorlar.", 4),
    ("sokak", "A", "c2", "But renewal should not come at the cost of displacement.", "Ancak yenilenme, yerinden edilme pahasına olmamalı.", 5),
    ("sokak", "B", "c2", "I agree. Affordable housing policies are clearly needed.", "Katılıyorum. Uygun fiyatlı konut politikalarına açıkça ihtiyaç var.", 6),
    ("sokak", "A", "c2", "Do you think community consultation would make a difference?", "Sence toplumla istişare bir fark yaratır mı?", 7),
    ("sokak", "B", "c2", "It might, provided that the residents' voices are genuinely heard.", "Sakinlerin sesi gerçekten duyulursa, yaratabilir.", 8),

    # ---------- İş Yeri / At Work ----------
    # A1
    ("is", "A", "a1", "Good morning. I am John.", "Günaydın. Ben John.", 1),
    ("is", "B", "a1", "Nice to meet you. I am Mary.", "Tanıştığıma memnun oldum. Ben Mary.", 2),
    ("is", "A", "a1", "Is this your first day here?", "Buradaki ilk gününüz mü?", 3),
    ("is", "B", "a1", "Yes, I started this morning.", "Evet, bu sabah başladım.", 4),
    ("is", "A", "a1", "Where is your desk?", "Masanız nerede?", 5),
    ("is", "B", "a1", "My desk is near the window.", "Masam pencerenin yanında.", 6),
    ("is", "A", "a1", "Do you like your new job?", "Yeni işinizi seviyor musunuz?", 7),
    ("is", "B", "a1", "Yes, I like it very much.", "Evet, çok seviyorum.", 8),
    # A2
    ("is", "A", "a2", "What time do you start work?", "İşe saat kaçta başlıyorsunuz?", 1),
    ("is", "B", "a2", "I start at nine o'clock every morning.", "Her sabah dokuzda başlıyorum.", 2),
    ("is", "A", "a2", "When is your lunch break?", "Öğle aranız ne zaman?", 3),
    ("is", "B", "a2", "My lunch break is at twelve o'clock.", "Öğle aram on ikide.", 4),
    ("is", "A", "a2", "How long is it?", "Ne kadar sürüyor?", 5),
    ("is", "B", "a2", "It lasts about forty-five minutes.", "Yaklaşık kırk beş dakika sürüyor.", 6),
    ("is", "A", "a2", "Do you eat in the office canteen?", "Ofis kantininde mi yiyorsunuz?", 7),
    ("is", "B", "a2", "Sometimes, but I usually bring my own lunch.", "Bazen, ama genellikle kendi yemeğimi getiriyorum.", 8),
    # B1
    ("is", "A", "b1", "Can we schedule a meeting for tomorrow?", "Yarın için bir toplantı planlayabilir miyiz?", 1),
    ("is", "B", "b1", "Yes, how about ten o'clock?", "Evet, ona ne dersiniz?", 2),
    ("is", "A", "b1", "That works for me. I will book the small room.", "Bana uyar. Küçük odayı ayırtırım.", 3),
    ("is", "B", "b1", "Good. Should we invite the design team?", "İyi. Tasarım ekibini davet etmeli miyiz?", 4),
    ("is", "A", "b1", "Definitely. Their feedback is important.", "Kesinlikle. Geri bildirimleri önemli.", 5),
    ("is", "B", "b1", "I will send the invitation this afternoon.", "Davetiyeyi bu öğleden sonra göndereceğim.", 6),
    ("is", "A", "b1", "Please add the agenda as well.", "Lütfen gündemi de ekleyin.", 7),
    ("is", "B", "b1", "Of course. I will share it before the meeting.", "Elbette. Toplantıdan önce paylaşacağım.", 8),
    # B2
    ("is", "A", "b2", "I would like to discuss my promotion.", "Terfimi konuşmak istiyorum.", 1),
    ("is", "B", "b2", "Sure. Why do you think you deserve it?", "Tabii. Neden hak ettiğinizi düşünüyorsunuz?", 2),
    ("is", "A", "b2", "I have exceeded my targets this year.", "Bu yıl hedeflerimi aştım.", 3),
    ("is", "B", "b2", "That is true. Your client results are impressive.", "Doğru. Müşteri sonuçlarınız etkileyici.", 4),
    ("is", "A", "b2", "I have also taken on more responsibility.", "Ayrıca daha fazla sorumluluk üstlendim.", 5),
    ("is", "B", "b2", "We will review it next month.", "Gelecek ay değerlendireceğiz.", 6),
    ("is", "A", "b2", "Could we agree on some clear criteria?", "Bazı net kriterler üzerinde anlaşabilir miyiz?", 7),
    ("is", "B", "b2", "Yes, I will send them to you by Friday.", "Evet, Cuma'ya kadar size göndereceğim.", 8),
    # C1
    ("is", "A", "c1", "Our team needs better communication to meet deadlines.", "Ekibimizin teslim tarihlerine yetişmek için daha iyi iletişime ihtiyacı var.", 1),
    ("is", "B", "c1", "I agree. We should hold short weekly meetings.", "Katılıyorum. Haftalık kısa toplantılar yapmalıyız.", 2),
    ("is", "A", "c1", "That would help us stay aligned and avoid misunderstandings.", "Bu, uyum içinde kalmamıza ve yanlış anlamaları önlememize yardımcı olur.", 3),
    ("is", "B", "c1", "We could also keep a shared progress document.", "Ortak bir ilerleme belgesi de tutabiliriz.", 4),
    ("is", "A", "c1", "Good idea. Who should be responsible for updating it?", "İyi fikir. Güncellemekten kim sorumlu olmalı?", 5),
    ("is", "B", "c1", "Perhaps each team member updates their own section.", "Belki her ekip üyesi kendi bölümünü günceller.", 6),
    ("is", "A", "c1", "That sounds fair. Let's start next week.", "Bu adil görünüyor. Gelecek hafta başlayalım.", 7),
    ("is", "B", "c1", "I will set up the document this afternoon.", "Belgeyi bu öğleden sonra oluşturacağım.", 8),
    # C2
    ("is", "A", "c2", "The quarterly report highlights significant operational inefficiencies.", "Çeyreklik rapor önemli operasyonel verimsizlikleri ortaya koyuyor.", 1),
    ("is", "B", "c2", "We must streamline processes to reduce overhead costs.", "Genel giderleri azaltmak için süreçleri sadeleştirmeliyiz.", 2),
    ("is", "A", "c2", "Automation could eliminate several repetitive tasks.", "Otomasyon birkaç tekrarlayan görevi ortadan kaldırabilir.", 3),
    ("is", "B", "c2", "True, but we should assess the impact on staff first.", "Doğru, ama önce personel üzerindeki etkisini değerlendirmeliyiz.", 4),
    ("is", "A", "c2", "Perhaps a pilot programme in one department?", "Belki bir departmanda pilot program?", 5),
    ("is", "B", "c2", "That would allow us to measure results with limited risk.", "Bu, sınırlı riskle sonuçları ölçmemizi sağlar.", 6),
    ("is", "A", "c2", "I will draft a proposal for the board.", "Yönetim kurulu için bir öneri taslağı hazırlayacağım.", 7),
    ("is", "B", "c2", "Please include a clear timeline and budget estimate.", "Lütfen net bir zaman çizelgesi ve bütçe tahmini ekleyin.", 8),

    # ---------- Yemek Siparişi / Food Ordering ----------
    # A1
    ("yemek", "A", "a1", "I would like a burger, please.", "Bir hamburger istiyorum, lütfen.", 1),
    ("yemek", "B", "a1", "Would you like fries with that?", "Yanında patates kızartması ister misiniz?", 2),
    ("yemek", "A", "a1", "Yes, please. And a cola.", "Evet, lütfen. Bir de kola.", 3),
    ("yemek", "B", "a1", "Small or large?", "Küçük mü büyük mü?", 4),
    ("yemek", "A", "a1", "Large, please.", "Büyük, lütfen.", 5),
    ("yemek", "B", "a1", "Anything else?", "Başka bir şey?", 6),
    ("yemek", "A", "a1", "No, that's all. How much is it?", "Hayır, hepsi bu. Ne kadar?", 7),
    ("yemek", "B", "a1", "That will be nine dollars.", "Dokuz dolar.", 8),
    # A2
    ("yemek", "A", "a2", "Is this dish spicy?", "Bu yemek acı mı?", 1),
    ("yemek", "B", "a2", "No, it is not spicy at all.", "Hayır, hiç acı değil.", 2),
    ("yemek", "A", "a2", "Can I have it without onions?", "Soğansız alabilir miyim?", 3),
    ("yemek", "B", "a2", "Of course, no problem.", "Elbette, sorun değil.", 4),
    ("yemek", "A", "a2", "Does it come with rice or salad?", "Yanında pilav mı salata mı geliyor?", 5),
    ("yemek", "B", "a2", "You can choose either one.", "İkisinden birini seçebilirsiniz.", 6),
    ("yemek", "A", "a2", "I'll have the salad, then.", "O zaman salata alayım.", 7),
    ("yemek", "B", "a2", "Great choice. Your order will be ready soon.", "İyi seçim. Siparişiniz yakında hazır olur.", 8),
    # B1
    ("yemek", "A", "b1", "What is the soup of the day?", "Günün çorbası nedir?", 1),
    ("yemek", "B", "b1", "Today we have lentil soup.", "Bugün mercimek çorbamız var.", 2),
    ("yemek", "A", "b1", "I will have that, please.", "Onu alayım, lütfen.", 3),
    ("yemek", "B", "b1", "Would you like bread with it?", "Yanında ekmek ister misiniz?", 4),
    ("yemek", "A", "b1", "Yes, please. Is the bread fresh?", "Evet, lütfen. Ekmek taze mi?", 5),
    ("yemek", "B", "b1", "We bake it every morning.", "Her sabah pişiriyoruz.", 6),
    ("yemek", "A", "b1", "Perfect. Could I also get some butter?", "Mükemmel. Biraz tereyağı da alabilir miyim?", 7),
    ("yemek", "B", "b1", "Certainly. I will bring it right away.", "Elbette. Hemen getiriyorum.", 8),
    # B2
    ("yemek", "A", "b2", "Do you have any vegetarian options?", "Vejetaryen seçeneğiniz var mı?", 1),
    ("yemek", "B", "b2", "Yes, we have a vegetable pasta.", "Evet, sebzeli makarnamız var.", 2),
    ("yemek", "A", "b2", "Is it dairy-free?", "Süt ürünü içermiyor mu?", 3),
    ("yemek", "B", "b2", "No, it contains cheese.", "Hayır, peynir içeriyor.", 4),
    ("yemek", "A", "b2", "Do you have anything without dairy?", "Süt ürünü olmayan bir şey var mı?", 5),
    ("yemek", "B", "b2", "The grilled tofu salad is completely dairy-free.", "Izgara tofu salatası tamamen sütsüz.", 6),
    ("yemek", "A", "b2", "That sounds good. Does it contain nuts?", "Kulağa hoş geliyor. Kuruyemiş içeriyor mu?", 7),
    ("yemek", "B", "b2", "It does, so I would not recommend it if you have an allergy.", "İçeriyor, bu yüzden alerjiniz varsa önermem.", 8),
    # C1
    ("yemek", "A", "c1", "Could you recommend a dish that is not too salty?", "Çok tuzlu olmayan bir yemek önerir misiniz?", 1),
    ("yemek", "B", "c1", "I would suggest the grilled salmon with steamed vegetables.", "Izgara somon ve buharda sebzeleri öneririm.", 2),
    ("yemek", "A", "c1", "That sounds perfect. I will take it.", "Mükemmel görünüyor. Onu alayım.", 3),
    ("yemek", "B", "c1", "Would you like the sauce served on the side?", "Sosu ayrı olarak getirmemi ister misiniz?", 4),
    ("yemek", "A", "c1", "Yes, please. I am watching my salt intake.", "Evet, lütfen. Tuz alımıma dikkat ediyorum.", 5),
    ("yemek", "B", "c1", "Of course. The salmon is freshly caught today.", "Elbette. Somon bugün taze yakalandı.", 6),
    ("yemek", "A", "c1", "Excellent. Could I also have a glass of sparkling water?", "Harika. Bir de maden suyu alabilir miyim?", 7),
    ("yemek", "B", "c1", "Certainly. I will bring everything shortly.", "Elbette. Her şeyi kısa süre içinde getireceğim.", 8),
    # C2
    ("yemek", "A", "c2", "Before I order, could you clarify how the tasting menu is structured?", "Sipariş vermeden önce tadım menüsünün nasıl yapılandırıldığını açıklar mısınız?", 1),
    ("yemek", "B", "c2", "Of course. It consists of five courses, paired with wines if you wish.", "Elbette. İsterseniz şaraplarla eşleştirilen beş aşamadan oluşuyor.", 2),
    ("yemek", "A", "c2", "Are there any adaptations for dietary restrictions?", "Beslenme kısıtlamalarına yönelik uyarlamalar var mı?", 3),
    ("yemek", "B", "c2", "We can substitute any course for a vegetarian or gluten-free alternative.", "Herhangi bir aşamayı vejetaryen veya glutensiz bir alternatifle değiştirebiliriz.", 4),
    ("yemek", "A", "c2", "That is reassuring. How long does the experience usually last?", "Bu iç rahatlatıcı. Deneyim genellikle ne kadar sürüyor?", 5),
    ("yemek", "B", "c2", "Approximately two and a half hours, allowing time to savour each course.", "Her aşamanın tadını çıkarmak için yaklaşık iki buçuk saat.", 6),
    ("yemek", "A", "c2", "Wonderful. We would also appreciate a quiet table if possible.", "Harika. Mümkünse sessiz bir masa da tercih ederiz.", 7),
    ("yemek", "B", "c2", "I will reserve one by the window and note your preferences.", "Pencerenin yanında bir masa ayırtıp tercihlerinizi not edeceğim.", 8),

    # ---------- Ulaşım / Transportation ----------
    # A1
    ("ulasim", "A", "a1", "Where is the train station?", "Tren istasyonu nerede?", 1),
    ("ulasim", "B", "a1", "It is over there, near the park.", "Şurada, parkın yanında.", 2),
    ("ulasim", "A", "a1", "Is it far?", "Uzak mı?", 3),
    ("ulasim", "B", "a1", "No, it is quite near.", "Hayır, oldukça yakın.", 4),
    ("ulasim", "A", "a1", "How do I get there?", "Oraya nasıl gidebilirim?", 5),
    ("ulasim", "B", "a1", "Walk straight and turn right at the lights.", "Düz yürüyün ve trafik ışıklarında sağa dönün.", 6),
    ("ulasim", "A", "a1", "Thank you. Is there a bus as well?", "Teşekkürler. Otobüs de var mı?", 7),
    ("ulasim", "B", "a1", "Yes, the number five stops in front of it.", "Evet, beş numara önünde duruyor.", 8),
    # A2
    ("ulasim", "A", "a2", "What time does the next train leave?", "Bir sonraki tren saat kaçta kalkıyor?", 1),
    ("ulasim", "B", "a2", "The next train leaves at three o'clock.", "Bir sonraki tren üçte kalkıyor.", 2),
    ("ulasim", "A", "a2", "Where can I buy a ticket?", "Bilet nereden alabilirim?", 3),
    ("ulasim", "B", "a2", "You can buy it at the machine.", "Makineden alabilirsiniz.", 4),
    ("ulasim", "A", "a2", "Does it accept cash?", "Nakit kabul ediyor mu?", 5),
    ("ulasim", "B", "a2", "No, it only takes cards.", "Hayır, sadece kart kabul ediyor.", 6),
    ("ulasim", "A", "a2", "Which platform does the train leave from?", "Tren hangi perondan kalkıyor?", 7),
    ("ulasim", "B", "a2", "Platform two, just across the bridge.", "İkinci peron, köprünün hemen karşısında.", 8),
    # B1
    ("ulasim", "A", "b1", "Is this the right platform for Istanbul?", "Bu peron İstanbul'a giden tren için doğru mu?", 1),
    ("ulasim", "B", "b1", "Yes, platform number three.", "Evet, üç numaralı peron.", 2),
    ("ulasim", "A", "b1", "How long is the journey?", "Yolculuk ne kadar sürüyor?", 3),
    ("ulasim", "B", "b1", "It takes about four hours.", "Yaklaşık dört saat sürüyor.", 4),
    ("ulasim", "A", "b1", "Is there a dining car on board?", "Trende yemekli vagon var mı?", 5),
    ("ulasim", "B", "b1", "Yes, and there is free Wi-Fi too.", "Evet, ücretsiz Wi-Fi de var.", 6),
    ("ulasim", "A", "b1", "Great. Do I need to reserve a seat?", "Harika. Koltuk ayırtmam gerekiyor mu?", 7),
    ("ulasim", "B", "b1", "It is recommended, especially at weekends.", "Özellikle hafta sonları önerilir.", 8),
    # B2
    ("ulasim", "A", "b2", "Has the flight been delayed?", "Uçuş gecikti mi?", 1),
    ("ulasim", "B", "b2", "Yes, by approximately one hour.", "Evet, yaklaşık bir saat.", 2),
    ("ulasim", "A", "b2", "Can I get a refund?", "İade alabilir miyim?", 3),
    ("ulasim", "B", "b2", "Please speak to the customer service desk.", "Lütfen müşteri hizmetleri masasına başvurun.", 4),
    ("ulasim", "A", "b2", "Will they offer a hotel if the delay is longer?", "Gecikme daha uzun olursa otel sağlarlar mı?", 5),
    ("ulasim", "B", "b2", "That depends on the airline's policy.", "Bu, havayolunun politikasına bağlı.", 6),
    ("ulasim", "A", "b2", "Where is the service desk located?", "Hizmet masası nerede?", 7),
    ("ulasim", "B", "b2", "It is on the ground floor, beside the café.", "Zemin katta, kafenin yanında.", 8),
    # C1
    ("ulasim", "A", "c1", "I missed my connection because of the delay.", "Gecikme yüzünden aktarma uçuşumu kaçırdım.", 1),
    ("ulasim", "B", "c1", "We will rebook you on the next available flight.", "Sizi müsait olan bir sonraki uçuşa yeniden rezerve edeceğiz.", 2),
    ("ulasim", "A", "c1", "Will you cover the hotel expenses?", "Otel masraflarını karşılayacak mısınız?", 3),
    ("ulasim", "B", "c1", "Yes, since the delay was our fault.", "Evet, gecikme bizim hatamız olduğu için.", 4),
    ("ulasim", "A", "c1", "What about transport to the hotel?", "Otele ulaşım ne olacak?", 5),
    ("ulasim", "B", "c1", "We will arrange a shuttle and give you meal vouchers.", "Servis ayarlayıp yemek kuponu vereceğiz.", 6),
    ("ulasim", "A", "c1", "How can I claim compensation afterwards?", "Sonrasında tazminatı nasıl talep edebilirim?", 7),
    ("ulasim", "B", "c1", "Submit the form online and keep all your receipts.", "Formu çevrimiçi gönderin ve tüm fişlerinizi saklayın.", 8),
    # C2
    ("ulasim", "A", "c2", "The proposed high-speed line has raised concerns among local residents.", "Önerilen yüksek hızlı hat, yerel sakinler arasında endişe yarattı.", 1),
    ("ulasim", "B", "c2", "Understandably so, given the anticipated noise and vibration.", "Beklenen gürültü ve titreşim göz önüne alındığında bu anlaşılır.", 2),
    ("ulasim", "A", "c2", "Have the environmental impact assessments been published?", "Çevresel etki değerlendirmeleri yayımlandı mı?", 3),
    ("ulasim", "B", "c2", "Only a preliminary summary, not the full technical data.", "Yalnızca bir ön özet, tam teknik veriler değil.", 4),
    ("ulasim", "A", "c2", "Transparency is essential before construction begins.", "İnşaat başlamadan önce şeffaflık şart.", 5),
    ("ulasim", "B", "c2", "Agreed. The consultation period should be extended.", "Katılıyorum. İstişare süresi uzatılmalı.", 6),
    ("ulasim", "A", "c2", "Could mitigation measures make the project acceptable?", "Azaltıcı önlemler projeyi kabul edilebilir kılabilir mi?", 7),
    ("ulasim", "B", "c2", "Possibly, if they are independently monitored and enforced.", "Belki, bağımsız olarak izlenip uygulanırsa.", 8),

    # ---------- Günlük Yaşam / Daily Life ----------
    # A1
    ("gunluk", "A", "a1", "What is your name?", "Adınız nedir?", 1),
    ("gunluk", "B", "a1", "My name is Anna.", "Benim adım Anna.", 2),
    ("gunluk", "A", "a1", "Where are you from?", "Nerelisiniz?", 3),
    ("gunluk", "B", "a1", "I am from Spain.", "İspanya'danım.", 4),
    ("gunluk", "A", "a1", "Do you live here now?", "Şimdi burada mı yaşıyorsunuz?", 5),
    ("gunluk", "B", "a1", "Yes, I live in a small flat.", "Evet, küçük bir dairede yaşıyorum.", 6),
    ("gunluk", "A", "a1", "Do you like the city?", "Şehri seviyor musunuz?", 7),
    ("gunluk", "B", "a1", "I love it. People are very friendly.", "Bayılıyorum. İnsanlar çok cana yakın.", 8),
    # A2
    ("gunluk", "A", "a2", "What do you do on weekends?", "Hafta sonları ne yapıyorsunuz?", 1),
    ("gunluk", "B", "a2", "I usually sleep late and read books.", "Genellikle geç kalkar ve kitap okurum.", 2),
    ("gunluk", "A", "a2", "Do you like cooking?", "Yemek yapmayı seviyor musunuz?", 3),
    ("gunluk", "B", "a2", "Yes, I cook dinner every evening.", "Evet, her akşam akşam yemeği yaparım.", 4),
    ("gunluk", "A", "a2", "What is your favourite dish?", "En sevdiğiniz yemek nedir?", 5),
    ("gunluk", "B", "a2", "I love making vegetable soup.", "Sebze çorbası yapmayı çok severim.", 6),
    ("gunluk", "A", "a2", "Do you ever eat out?", "Hiç dışarıda yemek yer misiniz?", 7),
    ("gunluk", "B", "a2", "Sometimes, but I prefer homemade food.", "Bazen, ama ev yemeğini tercih ederim.", 8),
    # B1
    ("gunluk", "A", "b1", "Have you ever lived in another city?", "Başka bir şehirde hiç yaşadınız mı?", 1),
    ("gunluk", "B", "b1", "Yes, I lived in London for two years.", "Evet, iki yıl Londra'da yaşadım.", 2),
    ("gunluk", "A", "b1", "Did you like it there?", "Orada hoşunuza gitti mi?", 3),
    ("gunluk", "B", "b1", "Yes, but it was very expensive.", "Evet, ama çok pahalıydı.", 4),
    ("gunluk", "A", "b1", "What did you miss most from home?", "Evden en çok neyi özlediniz?", 5),
    ("gunluk", "B", "b1", "I missed my family and the local food.", "Ailemi ve yerel yemekleri özledim.", 6),
    ("gunluk", "A", "b1", "Would you live abroad again?", "Tekrar yurt dışında yaşar mıydınız?", 7),
    ("gunluk", "B", "b1", "Perhaps, if the right opportunity came along.", "Belki, doğru fırsat çıkarsa.", 8),
    # B2
    ("gunluk", "A", "b2", "How do you usually spend your evenings?", "Akşamlarınızı genellikle nasıl geçiriyorsunuz?", 1),
    ("gunluk", "B", "b2", "I like to take a walk and then watch a series.", "Yürüyüşe çıkmayı ve sonra dizi izlemeyi severim.", 2),
    ("gunluk", "A", "b2", "What kind of series do you watch?", "Ne tür diziler izliyorsunuz?", 3),
    ("gunluk", "B", "b2", "I prefer crime dramas and documentaries.", "Polisiye dizileri ve belgeselleri tercih ederim.", 4),
    ("gunluk", "A", "b2", "Do you follow any hobbies?", "Herhangi bir hobiyi sürdürüyor musunuz?", 5),
    ("gunluk", "B", "b2", "I play the guitar, though I am still a beginner.", "Gitar çalıyorum, gerçi hâlâ acemiyim.", 6),
    ("gunluk", "A", "b2", "That sounds relaxing. How often do you practise?", "Kulağa dinlendirici geliyor. Ne sıklıkla çalışıyorsunuz?", 7),
    ("gunluk", "B", "b2", "About three times a week, usually after dinner.", "Haftada yaklaşık üç kez, genellikle akşam yemeğinden sonra.", 8),
    # C1
    ("gunluk", "A", "c1", "I have been thinking about changing my daily routine.", "Günlük rutinimi değiştirmeyi düşünüyorum.", 1),
    ("gunluk", "B", "c1", "What made you consider that?", "Bunu düşünmenize ne sebep oldu?", 2),
    ("gunluk", "A", "c1", "I feel too tired by the end of the day.", "Gün sonunda kendimi çok yorgun hissediyorum.", 3),
    ("gunluk", "B", "c1", "Maybe you should start waking up earlier.", "Belki daha erken kalkmaya başlamalısınız.", 4),
    ("gunluk", "A", "c1", "I have tried, but I struggle to fall asleep at night.", "Denedim, ama geceleri uykuya dalmakta zorlanıyorum.", 5),
    ("gunluk", "B", "c1", "Reducing screen time before bed might help.", "Yatmadan önce ekran süresini azaltmak yardımcı olabilir.", 6),
    ("gunluk", "A", "c1", "That is a fair point. I will give it a try.", "Bu mantıklı bir nokta. Deneyeceğim.", 7),
    ("gunluk", "B", "c1", "Small changes are often easier to sustain than drastic ones.", "Küçük değişiklikleri sürdürmek genellikle radikal olanlardan daha kolaydır.", 8),
    # C2
    ("gunluk", "A", "c2", "Striking a balance between work and personal life remains a challenge.", "İş ve kişisel yaşam arasında denge kurmak hâlâ bir zorluk.", 1),
    ("gunluk", "B", "c2", "Indeed, setting clear boundaries is essential in today's fast-paced world.", "Gerçekten de, günümüzün hızlı dünyasında net sınırlar koymak şart.", 2),
    ("gunluk", "A", "c2", "Yet many workplaces expect constant availability.", "Yine de birçok iş yeri sürekli erişilebilirlik bekliyor.", 3),
    ("gunluk", "B", "c2", "That expectation undermines both well-being and long-term productivity.", "Bu beklenti hem refahı hem de uzun vadeli verimliliği zayıflatıyor.", 4),
    ("gunluk", "A", "c2", "Do you think legislation should protect the right to disconnect?", "Sizce mevzuat bağlantıyı kesme hakkını korumalı mı?", 5),
    ("gunluk", "B", "c2", "It could help, though cultural change matters just as much.", "Yardımcı olabilir, ancak kültürel değişim de aynı derecede önemli.", 6),
    ("gunluk", "A", "c2", "How can individuals push back without damaging their careers?", "Bireyler kariyerlerine zarar vermeden nasıl karşı koyabilir?", 7),
    ("gunluk", "B", "c2", "By communicating expectations openly and protecting focused time.", "Beklentileri açıkça iletmek ve odaklanmış zamanı korumak suretiyle.", 8),

    # ---------- Günlük Konuşmalar / Daily Conversations ----------
    # A1
    ("sohbet", "A", "a1", "Hello! How are you?", "Merhaba! Nasılsın?", 1),
    ("sohbet", "B", "a1", "I am fine, thank you. And you?", "İyiyim, teşekkürler. Sen nasılsın?", 2),
    ("sohbet", "A", "a1", "I am good too. It is a lovely day.", "Ben de iyiyim. Güzel bir gün.", 3),
    ("sohbet", "B", "a1", "Yes, the weather is beautiful.", "Evet, hava çok güzel.", 4),
    ("sohbet", "A", "a1", "Do you have any plans today?", "Bugün planların var mı?", 5),
    ("sohbet", "B", "a1", "I am going to the market.", "Pazara gidiyorum.", 6),
    ("sohbet", "A", "a1", "That sounds nice. Enjoy your day!", "Kulağa hoş geliyor. Gününün tadını çıkar!", 7),
    ("sohbet", "B", "a1", "Thank you. See you later!", "Teşekkürler. Sonra görüşürüz!", 8),
    # A2
    ("sohbet", "A", "a2", "What do you do in your free time?", "Boş zamanlarında ne yaparsın?", 1),
    ("sohbet", "B", "a2", "I like watching movies.", "Film izlemeyi severim.", 2),
    ("sohbet", "A", "a2", "What kind of movies?", "Ne tür filmler?", 3),
    ("sohbet", "B", "a2", "I like comedies and adventure films.", "Komedileri ve macera filmlerini severim.", 4),
    ("sohbet", "A", "a2", "Do you go to the cinema often?", "Sinemaya sık gider misin?", 5),
    ("sohbet", "B", "a2", "About once a month with my friends.", "Arkadaşlarımla ayda yaklaşık bir kez.", 6),
    ("sohbet", "A", "a2", "We should watch a film together sometime.", "Bir ara birlikte film izlemeliyiz.", 7),
    ("sohbet", "B", "a2", "I would like that. Let me know when you are free.", "Çok isterim. Müsait olduğunda haber ver.", 8),
    # B1
    ("sohbet", "A", "b1", "Have you travelled abroad before?", "Daha önce yurt dışına gittiniz mi?", 1),
    ("sohbet", "B", "b1", "Yes, I went to Paris last year.", "Evet, geçen yıl Paris'e gittim.", 2),
    ("sohbet", "A", "b1", "How was it?", "Nasıldı?", 3),
    ("sohbet", "B", "b1", "It was wonderful. I want to go again.", "Harikaydı. Tekrar gitmek istiyorum.", 4),
    ("sohbet", "A", "b1", "What did you enjoy most?", "En çok neyin keyfini aldınız?", 5),
    ("sohbet", "B", "b1", "The museums and the food were amazing.", "Müzeler ve yemekler muhteşemdi.", 6),
    ("sohbet", "A", "b1", "Was it expensive to stay there?", "Orada kalmak pahalı mıydı?", 7),
    ("sohbet", "B", "b1", "Quite expensive, so we booked months in advance.", "Oldukça pahalıydı, bu yüzden aylar öncesinden rezervasyon yaptık.", 8),
    # B2
    ("sohbet", "A", "b2", "What is your opinion about remote work?", "Uzaktan çalışma hakkında ne düşünüyorsunuz?", 1),
    ("sohbet", "B", "b2", "I think it is convenient but can be lonely.", "Bence pratik, ama yalnız hissettirebilir.", 2),
    ("sohbet", "A", "b2", "Do you prefer working from home or the office?", "Evden mi yoksa ofisten mi çalışmayı tercih edersiniz?", 3),
    ("sohbet", "B", "b2", "I prefer a mix of both.", "İkisinin karışımını tercih ederim.", 4),
    ("sohbet", "A", "b2", "How do you stay in touch with your team?", "Ekibinizle nasıl iletişimde kalıyorsunuz?", 5),
    ("sohbet", "B", "b2", "We have a short video call every morning.", "Her sabah kısa bir görüntülü görüşme yapıyoruz.", 6),
    ("sohbet", "A", "b2", "Does that help with collaboration?", "Bu işbirliğine yardımcı oluyor mu?", 7),
    ("sohbet", "B", "b2", "Very much, as long as the calls stay focused.", "Görüşmeler odaklı kaldığı sürece çok yardımcı oluyor.", 8),
    # C1
    ("sohbet", "A", "c1", "How has technology changed the way we communicate?", "Teknoloji iletişim şeklimizi nasıl değiştirdi?", 1),
    ("sohbet", "B", "c1", "It made communication faster but less personal.", "İletişimi daha hızlı ama daha az kişisel hale getirdi.", 2),
    ("sohbet", "A", "c1", "Do you think this is a positive change?", "Sizce bu olumlu bir değişiklik mi?", 3),
    ("sohbet", "B", "c1", "It has both advantages and disadvantages.", "Hem avantajları hem dezavantajları var.", 4),
    ("sohbet", "A", "c1", "Which effect worries you the most?", "Sizi en çok hangi etki endişelendiriyor?", 5),
    ("sohbet", "B", "c1", "The way constant notifications fragment our attention.", "Sürekli bildirimlerin dikkatimizi bölme şekli.", 6),
    ("sohbet", "A", "c1", "Could digital detoxes help restore concentration?", "Dijital detokslar konsantrasyonu geri kazanmaya yardımcı olabilir mi?", 7),
    ("sohbet", "B", "c1", "They can, if they become a habit rather than a one-off.", "Alışkanlık haline gelirse, tek seferlik olmaktan çıkarsa evet.", 8),
    # C2
    ("sohbet", "A", "c2", "In your view, what defines a meaningful conversation?", "Sizce anlamlı bir konuşmayı ne tanımlar?", 1),
    ("sohbet", "B", "c2", "A meaningful conversation involves empathy, active listening, and a genuine exchange of ideas.", "Anlamlı bir konuşma empati, etkin dinleme ve gerçek bir fikir alışverişi içerir.", 2),
    ("sohbet", "A", "c2", "Do digital platforms make such conversations harder?", "Dijital platformlar böyle konuşmaları zorlaştırıyor mu?", 3),
    ("sohbet", "B", "c2", "They can, by rewarding brevity over depth.", "Derinlik yerine kısalığı ödüllendirerek zorlaştırabilirler.", 4),
    ("sohbet", "A", "c2", "How might we resist that tendency?", "Bu eğilime nasıl karşı koyabiliriz?", 5),
    ("sohbet", "B", "c2", "By asking follow-up questions and allowing silence.", "Takip soruları sorarak ve sessizliğe izin vererek.", 6),
    ("sohbet", "A", "c2", "Is silence often misunderstood in conversation?", "Sessizlik konuşmada sık sık yanlış anlaşılır mı?", 7),
    ("sohbet", "B", "c2", "Frequently, though it often signals reflection rather than disinterest.", "Sıklıkla, oysa sessizlik genellikle ilgisizlikten çok düşünmeyi gösterir.", 8),
]


def seed_phrase_data():
    with db_conn() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM phrase_categories").fetchone()[0]
        if existing:
            return existing
        for c in PHRASE_CATEGORIES:
            conn.execute(
                "INSERT INTO phrase_categories (slug, name_tr, name_en, icon, sort_order) "
                "VALUES (?, ?, ?, ?, ?)",
                (c["slug"], c["name_tr"], c["name_en"], c["icon"], c["sort_order"]),
            )
        cat_map = {
            row["slug"]: row["id"]
            for row in conn.execute("SELECT id, slug FROM phrase_categories").fetchall()
        }
        for slug, cefr, en, tr, context in PHRASE_SENTENCES:
            conn.execute(
                "INSERT INTO phrase_sentences (category_id, cefr, en, tr, context) "
                "VALUES (?, ?, ?, ?, ?)",
                (cat_map[slug], cefr, en, tr, context),
            )
        return conn.execute("SELECT COUNT(*) FROM phrase_sentences").fetchone()[0]


def seed_dialogue_data():
    with db_conn() as conn:
        meta = conn.execute(
            "SELECT value FROM app_meta WHERE key = 'dialogue_data_version'"
        ).fetchone()
        current = meta["value"] if meta else ""
        expected = len(DIALOGUE_LINES)
        seeded = conn.execute("SELECT COUNT(*) FROM dialogue_lines").fetchone()[0]
        if current == DIALOGUE_DATA_VERSION:
            return seeded

        # The dialogue data set changed (or this is a fresh database).
        # Rebuild it; old line-based progress cannot be mapped to the new lines.
        conn.execute("DELETE FROM dialogue_progress")
        conn.execute("DELETE FROM dialogue_lines")
        conn.execute("DELETE FROM dialogue_scenarios")

        for c in DIALOGUE_SCENARIOS:
            conn.execute(
                "INSERT INTO dialogue_scenarios (slug, name_tr, name_en, icon, sort_order) "
                "VALUES (?, ?, ?, ?, ?)",
                (c["slug"], c["name_tr"], c["name_en"], c["icon"], c["sort_order"]),
            )
        scen_map = {
            row["slug"]: row["id"]
            for row in conn.execute("SELECT id, slug FROM dialogue_scenarios").fetchall()
        }
        for slug, speaker, cefr, en, tr, order in DIALOGUE_LINES:
            conn.execute(
                "INSERT INTO dialogue_lines (scenario_id, speaker, cefr, en, tr, line_order) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (scen_map[slug], speaker, cefr, en, tr, order),
            )
        conn.execute(
            "INSERT INTO app_meta (key, value) VALUES ('dialogue_data_version', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (DIALOGUE_DATA_VERSION,),
        )
        return conn.execute("SELECT COUNT(*) FROM dialogue_lines").fetchone()[0]


def get_phrase_categories(user_id):
    """List categories with per-user learned/remaining counts."""
    rows = []
    with db_conn() as conn:
        cats = conn.execute(
            "SELECT id, slug, name_tr, name_en, icon, sort_order FROM phrase_categories "
            "ORDER BY sort_order"
        ).fetchall()
        for c in cats:
            total = conn.execute(
                "SELECT COUNT(*) FROM phrase_sentences WHERE category_id = ?",
                (c["id"],),
            ).fetchone()[0]
            learned = conn.execute(
                "SELECT COUNT(*) FROM phrase_progress p "
                "JOIN phrase_sentences s ON s.id = p.sentence_id "
                "WHERE p.user_id = ? AND s.category_id = ? AND p.known = 1",
                (user_id, c["id"]),
            ).fetchone()[0]
            remaining = conn.execute(
                "SELECT COUNT(*) FROM phrase_sentences s "
                "LEFT JOIN phrase_progress p ON p.sentence_id = s.id AND p.user_id = ? "
                "WHERE s.category_id = ? AND (p.id IS NULL OR p.known = 0)",
                (user_id, c["id"]),
            ).fetchone()[0]
            rows.append(
                {
                    "id": c["id"],
                    "slug": c["slug"],
                    "name_tr": c["name_tr"],
                    "name_en": c["name_en"],
                    "icon": c["icon"],
                    "sort_order": c["sort_order"],
                    "total": total,
                    "learned": learned,
                    "remaining": remaining,
                }
            )
    return rows


def get_phrase_all(user_id, categories="", levels=""):
    """Return all sentences for given categories with learned status.

    ``categories``: comma-separated category slugs.
    ``levels``: comma-separated CEFR levels (e.g. "a1,a2").
    At least one of them should be provided.
    """
    with db_conn() as conn:
        conditions = []
        params = [user_id]
        if categories:
            cat_list = [c.strip() for c in categories.split(",") if c.strip()]
            placeholders = ",".join(["?"] * len(cat_list))
            conditions.append(f"c.slug IN ({placeholders})")
            params.extend(cat_list)
        if levels:
            lvl_list = [c.strip().lower() for c in levels.split(",") if c.strip()]
            lvl_placeholders = ",".join(["?"] * len(lvl_list))
            conditions.append(f"s.cefr IN ({lvl_placeholders})")
            params.extend(lvl_list)
        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        rows = conn.execute(
            f"""
            SELECT s.id, s.category_id, s.cefr, s.en, s.tr, s.context,
                   c.slug AS category_slug,
                   COALESCE(p.known, 0) AS known
            FROM phrase_sentences s
            JOIN phrase_categories c ON c.id = s.category_id
            LEFT JOIN phrase_progress p
              ON p.sentence_id = s.id AND p.user_id = ?
            {where}
            ORDER BY c.sort_order, s.id
            """,
            params,
        ).fetchall()
    return [dict(r) for r in rows]


def get_phrase_next(user_id, category="", limit=8, offset=0):
    """Return next unlearned sentences, optionally within one category."""
    try:
        limit = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        limit = 8
    try:
        offset = max(0, int(offset))
    except (TypeError, ValueError):
        offset = 0

    cats = []
    with db_conn() as conn:
        if category:
            rows = conn.execute(
                "SELECT id, slug, name_tr, name_en, icon, sort_order FROM phrase_categories "
                "WHERE slug = ?", (category,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, slug, name_tr, name_en, icon, sort_order FROM phrase_categories "
                "ORDER BY sort_order"
            ).fetchall()

        for c in rows:
            srows = conn.execute(
                """
                SELECT s.id, s.category_id, s.cefr, s.en, s.tr, s.context
                FROM phrase_sentences s
                LEFT JOIN phrase_progress p
                  ON p.sentence_id = s.id AND p.user_id = ?
                WHERE s.category_id = ? AND (p.id IS NULL OR p.known = 0)
                ORDER BY s.cefr, s.id
                LIMIT ? OFFSET ?
                """,
                (user_id, c["id"], limit, offset),
            ).fetchall()
            sentences = [dict(r) for r in srows]
            remaining = conn.execute(
                """
                SELECT COUNT(*) FROM phrase_sentences s
                LEFT JOIN phrase_progress p
                  ON p.sentence_id = s.id AND p.user_id = ?
                WHERE s.category_id = ? AND (p.id IS NULL OR p.known = 0)
                """,
                (user_id, c["id"]),
            ).fetchone()[0]
            total = conn.execute(
                "SELECT COUNT(*) FROM phrase_sentences WHERE category_id = ?",
                (c["id"],),
            ).fetchone()[0]
            learned = conn.execute(
                "SELECT COUNT(*) FROM phrase_progress p "
                "JOIN phrase_sentences s ON s.id = p.sentence_id "
                "WHERE p.user_id = ? AND s.category_id = ? AND p.known = 1",
                (user_id, c["id"]),
            ).fetchone()[0]
            cats.append(
                {
                    "id": c["id"],
                    "slug": c["slug"],
                    "name_tr": c["name_tr"],
                    "name_en": c["name_en"],
                    "icon": c["icon"],
                    "sentences": sentences,
                    "returned": len(sentences),
                    "remaining": remaining,
                    "total": total,
                    "learned": learned,
                }
            )
    return {"categories": cats}


def save_phrase_progress(user_id, sentence_id, known):
    known = 1 if known else 0
    with db_conn() as conn:
        p = conn.execute(
            "SELECT id, times_seen FROM phrase_progress WHERE user_id = ? AND sentence_id = ?",
            (user_id, sentence_id),
        ).fetchone()
        if p:
            conn.execute(
                "UPDATE phrase_progress SET known = ?, times_seen = times_seen + 1, "
                "last_reviewed = ? WHERE id = ?",
                (known, now_iso(), p["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO phrase_progress "
                "(user_id, sentence_id, known, times_seen, last_reviewed) "
                "VALUES (?, ?, ?, 1, ?)",
                (user_id, sentence_id, known, now_iso()),
            )
    return {"known": known}


def phrase_stats(user_id):
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM phrase_sentences").fetchone()[0]
        learned = conn.execute(
            "SELECT COUNT(*) FROM phrase_progress WHERE user_id = ? AND known = 1",
            (user_id,),
        ).fetchone()[0]
        seen = conn.execute(
            "SELECT COUNT(DISTINCT sentence_id) FROM phrase_progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
        by_cat = conn.execute(
            "SELECT c.name_tr, c.slug, COUNT(*) AS n FROM phrase_progress p "
            "JOIN phrase_sentences s ON s.id = p.sentence_id "
            "JOIN phrase_categories c ON c.id = s.category_id "
            "WHERE p.user_id = ? AND p.known = 1 GROUP BY c.id",
            (user_id,),
        ).fetchall()
    return {
        "total": total,
        "learned": learned,
        "seen": seen,
        "by_category": [
            {"slug": r["slug"], "name_tr": r["name_tr"], "n": r["n"]} for r in by_cat
        ],
    }


def get_phrasal_next(user_id, level="", limit=8, offset=0):
    """Return next unlearned phrasal verbs, optionally filtered by CEFR level."""
    try:
        limit = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        limit = 8
    try:
        offset = max(0, int(offset))
    except (TypeError, ValueError):
        offset = 0

    with db_conn() as conn:
        if level:
            rows = conn.execute(
                """
                SELECT p.id, p.word, p.cefr, p.tr, p.en, p.example
                FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE p.cefr = ? AND (pr.id IS NULL OR pr.known = 0)
                ORDER BY p.id
                LIMIT ? OFFSET ?
                """,
                (user_id, level, limit, offset),
            ).fetchall()
            remaining = conn.execute(
                """
                SELECT COUNT(*) FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE p.cefr = ? AND (pr.id IS NULL OR pr.known = 0)
                """,
                (user_id, level),
            ).fetchone()[0]
        else:
            rows = conn.execute(
                """
                SELECT p.id, p.word, p.cefr, p.tr, p.en, p.example
                FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE pr.id IS NULL OR pr.known = 0
                ORDER BY p.cefr, p.id
                LIMIT ? OFFSET ?
                """,
                (user_id, limit, offset),
            ).fetchall()
            remaining = conn.execute(
                """
                SELECT COUNT(*) FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE pr.id IS NULL OR pr.known = 0
                """,
                (user_id,),
            ).fetchone()[0]
        sentences = [dict(r) for r in rows]
        total = conn.execute("SELECT COUNT(*) FROM phrasal_verbs").fetchone()[0]
        learned = conn.execute(
            "SELECT COUNT(*) FROM phrasal_progress WHERE user_id = ? AND known = 1",
            (user_id,),
        ).fetchone()[0]

    return {
        "phrasals": sentences,
        "returned": len(sentences),
        "remaining": remaining,
        "total": total,
        "learned": learned,
    }


def save_phrasal_progress(user_id, phrasal_id, known):
    known = 1 if known else 0
    with db_conn() as conn:
        pr = conn.execute(
            "SELECT id, times_seen FROM phrasal_progress WHERE user_id = ? AND phrasal_id = ?",
            (user_id, phrasal_id),
        ).fetchone()
        if pr:
            conn.execute(
                "UPDATE phrasal_progress SET known = ?, times_seen = times_seen + 1, "
                "last_reviewed = ? WHERE id = ?",
                (known, now_iso(), pr["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO phrasal_progress "
                "(user_id, phrasal_id, known, times_seen, last_reviewed) "
                "VALUES (?, ?, ?, 1, ?)",
                (user_id, phrasal_id, known, now_iso()),
            )
    return {"known": known}


def phrasal_stats(user_id):
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM phrasal_verbs").fetchone()[0]
        learned = conn.execute(
            "SELECT COUNT(*) FROM phrasal_progress WHERE user_id = ? AND known = 1",
            (user_id,),
        ).fetchone()[0]
        seen = conn.execute(
            "SELECT COUNT(DISTINCT phrasal_id) FROM phrasal_progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
        by_level = conn.execute(
            "SELECT p.cefr, COUNT(*) AS n FROM phrasal_progress pr "
            "JOIN phrasal_verbs p ON p.id = pr.phrasal_id "
            "WHERE pr.user_id = ? AND pr.known = 1 GROUP BY p.cefr",
            (user_id,),
        ).fetchall()
    return {
        "total": total,
        "learned": learned,
        "seen": seen,
        "by_level": [
            {"level": r["cefr"], "n": r["n"]} for r in by_level
        ],
    }


def list_phrasal_verbs():
    """Return all phrasal verbs (used for multi-word tokenization in dialogues)."""
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT id, word, cefr, tr, en, example FROM phrasal_verbs ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


def get_phrasal_all(user_id, levels=""):
    """Return all phrasal verbs for given levels with learned status."""
    with db_conn() as conn:
        if levels:
            level_list = [l.strip() for l in levels.split(",") if l.strip()]
            placeholders = ",".join(["?"] * len(level_list))
            rows = conn.execute(
                f"""
                SELECT p.id, p.word, p.cefr, p.tr, p.en, p.example,
                       COALESCE(pr.known, 0) AS known
                FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE p.cefr IN ({placeholders})
                ORDER BY p.cefr, p.id
                """,
                [user_id] + level_list,
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT p.id, p.word, p.cefr, p.tr, p.en, p.example,
                       COALESCE(pr.known, 0) AS known
                FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                ORDER BY p.cefr, p.id
                """,
                (user_id,),
            ).fetchall()
    return [dict(r) for r in rows]


def get_phrasal_categories(user_id):
    """Return CEFR levels as categories with learned/remaining counts."""
    levels = ["a1", "a2", "b1", "b2", "c1", "c2"]
    level_names = {
        "a1": "A1 (Başlangıç)",
        "a2": "A2 (Elementary)",
        "b1": "B1 (Ara Düzey)",
        "b2": "B2 (Üst Ara Düzey)",
        "c1": "C1 (İleri)",
        "c2": "C2 (İleri Düzey)",
    }
    rows = []
    with db_conn() as conn:
        for lvl in levels:
            total = conn.execute(
                "SELECT COUNT(*) FROM phrasal_verbs WHERE cefr = ?", (lvl,)
            ).fetchone()[0]
            learned = conn.execute(
                """
                SELECT COUNT(*) FROM phrasal_progress pr
                JOIN phrasal_verbs p ON p.id = pr.phrasal_id
                WHERE pr.user_id = ? AND p.cefr = ? AND pr.known = 1
                """,
                (user_id, lvl),
            ).fetchone()[0]
            remaining = conn.execute(
                """
                SELECT COUNT(*) FROM phrasal_verbs p
                LEFT JOIN phrasal_progress pr
                  ON pr.phrasal_id = p.id AND pr.user_id = ?
                WHERE p.cefr = ? AND (pr.id IS NULL OR pr.known = 0)
                """,
                (user_id, lvl),
            ).fetchone()[0]
            rows.append(
                {
                    "slug": lvl,
                    "name_tr": level_names[lvl],
                    "name_en": lvl.upper(),
                    "icon": "activity",
                    "sort_order": levels.index(lvl) + 1,
                    "total": total,
                    "learned": learned,
                    "remaining": remaining,
                }
            )
    return rows


def get_dialogue_scenarios(user_id):
    """List dialogue scenarios with per-user learned/remaining counts."""
    rows = []
    with db_conn() as conn:
        cats = conn.execute(
            "SELECT id, slug, name_tr, name_en, icon, sort_order FROM dialogue_scenarios "
            "ORDER BY sort_order"
        ).fetchall()
        for c in cats:
            total = conn.execute(
                "SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ?",
                (c["id"],),
            ).fetchone()[0]
            learned = conn.execute(
                "SELECT COUNT(*) FROM dialogue_progress p "
                "JOIN dialogue_lines l ON l.id = p.line_id "
                "WHERE p.user_id = ? AND l.scenario_id = ? AND p.known = 1",
                (user_id, c["id"]),
            ).fetchone()[0]
            remaining = conn.execute(
                "SELECT COUNT(*) FROM dialogue_lines l "
                "LEFT JOIN dialogue_progress p ON p.line_id = l.id AND p.user_id = ? "
                "WHERE l.scenario_id = ? AND (p.id IS NULL OR p.known = 0)",
                (user_id, c["id"]),
            ).fetchone()[0]
            rows.append(
                {
                    "id": c["id"],
                    "slug": c["slug"],
                    "name_tr": c["name_tr"],
                    "name_en": c["name_en"],
                    "icon": c["icon"],
                    "sort_order": c["sort_order"],
                    "total": total,
                    "learned": learned,
                    "remaining": remaining,
                }
            )
    return rows


def get_dialogue_next(user_id, scenario="", limit=8, offset=0, levels=None):
    """Return complete dialogue blocks of unlearned lines, optionally within one scenario.

    ``limit`` is the maximum number of dialogue blocks (not lines) and ``offset``
    skips that many blocks, so a dialogue is never split across pages.

    ``levels``: list of CEFR levels (e.g. ["a1", "b1"]). If None/empty, all levels.
    """
    try:
        limit = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        limit = 8
    try:
        offset = max(0, int(offset))
    except (TypeError, ValueError):
        offset = 0

    # Normalize levels to a list of lowercase strings
    if levels:
        level_list = [str(l).strip().lower() for l in levels if str(l).strip()]
    else:
        level_list = None

    groups = {}
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT id, slug, name_tr, name_en, icon, sort_order FROM dialogue_scenarios "
            "ORDER BY sort_order"
        ).fetchall()
        for c in rows:
            if scenario and c["slug"] != scenario:
                continue
            if level_list:
                placeholders = ",".join("?" for _ in level_list)
                srows = conn.execute(
                    f"""
                    SELECT l.id, l.scenario_id, l.dialogue_no, l.speaker, l.cefr, l.en, l.tr, l.line_order
                    FROM dialogue_lines l
                    LEFT JOIN dialogue_progress p
                      ON p.line_id = l.id AND p.user_id = ?
                    WHERE l.scenario_id = ? AND l.cefr IN ({placeholders})
                      AND (p.id IS NULL OR p.known = 0)
                    ORDER BY l.id
                    """,
                    (user_id, c["id"], *level_list),
                ).fetchall()
            else:
                srows = conn.execute(
                    """
                    SELECT l.id, l.scenario_id, l.dialogue_no, l.speaker, l.cefr, l.en, l.tr, l.line_order
                    FROM dialogue_lines l
                    LEFT JOIN dialogue_progress p
                      ON p.line_id = l.id AND p.user_id = ?
                    WHERE l.scenario_id = ? AND (p.id IS NULL OR p.known = 0)
                    ORDER BY l.id
                    """,
                    (user_id, c["id"]),
                ).fetchall()

            # A dialogue starts whenever line_order resets to 1 (or goes
            # backwards). Group first, then paginate by whole dialogues.
            all_blocks = []
            current = None
            last_order = None
            for r in srows:
                line = dict(r)
                order = line["line_order"]
                if current is None or last_order is None or order <= last_order:
                    dno = line.get("dialogue_no", 1)
                    tr_first = line.get("tr", "") or ""
                    title_tr = (tr_first[:38] + "…") if len(tr_first) > 38 else tr_first
                    current = {
                        "cefr": line["cefr"],
                        "dialogue_no": dno,
                        "title_tr": title_tr or f"Diyalog {dno}",
                        "lines": [],
                    }
                    all_blocks.append(current)
                current["lines"].append(line)
                last_order = order

            page_blocks = all_blocks[offset:offset + limit]
            lines = [line for block in page_blocks for line in block["lines"]]
            remaining = sum(
                len(block["lines"]) for block in all_blocks[offset + limit:]
            )
            if page_blocks or remaining:
                groups[c["slug"]] = {
                    "id": c["id"],
                    "slug": c["slug"],
                    "name_tr": c["name_tr"],
                    "name_en": c["name_en"],
                    "icon": c["icon"],
                    "sort_order": c["sort_order"],
                    "lines": lines,
                    "blocks": page_blocks,
                    "remaining": remaining,
                    "total": conn.execute(
                        "SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ?",
                        (c["id"],),
                    ).fetchone()[0],
                }
    return groups


def save_dialogue_progress(user_id, line_id, known):
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO dialogue_progress (user_id, line_id, known, times_seen, last_reviewed) "
            "VALUES (?, ?, ?, 1, ?) "
            "ON CONFLICT(user_id, line_id) DO UPDATE SET known = excluded.known, "
            "times_seen = times_seen + 1, last_reviewed = excluded.last_reviewed",
            (user_id, line_id, 1 if known else 0, now_iso()),
        )
    return {"ok": True}


def dialogue_stats(user_id):
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM dialogue_lines").fetchone()[0]
        learned = conn.execute(
            "SELECT COUNT(*) FROM dialogue_progress WHERE user_id = ? AND known = 1",
            (user_id,),
        ).fetchone()[0]
        seen = conn.execute(
            "SELECT COUNT(DISTINCT line_id) FROM dialogue_progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
        by_cat = conn.execute(
            "SELECT c.name_tr, c.slug, COUNT(*) AS n FROM dialogue_progress p "
            "JOIN dialogue_lines l ON l.id = p.line_id "
            "JOIN dialogue_scenarios c ON c.id = l.scenario_id "
            "WHERE p.user_id = ? AND p.known = 1 GROUP BY c.id",
            (user_id,),
        ).fetchall()
    return {
        "total": total,
        "learned": learned,
        "seen": seen,
        "by_category": [
            {"slug": r["slug"], "name_tr": r["name_tr"], "n": r["n"]} for r in by_cat
        ],
    }


def get_vocab_next(user_id, cefr_list=None, limit=8, offset=0, known=None, explicit_unknown=False):
    """Return a stable page of words for the user, grouped by CEFR level.

    ``cefr_list``: list of CEFR levels (e.g. ["a1", "a2"]). If empty/None, all levels.

    ``known`` controls which words are returned:
      * None  -> all words
      * True  -> only words marked as learned
      * False -> only words not learned yet (never seen OR bilmiyorum)

    When ``explicit_unknown`` is True, only words the user explicitly marked
    as "Bilmiyorum" (progress row with known = 0) are returned — never-seen
    words without a progress row are excluded.

    Ordering is stable (word id) so paging with offset never returns the same
    word twice or skips words between requests.
    """
    levels = ["a1", "a2", "b1", "b2", "c1", "c2"]
    if cefr_list:
        levels = [l for l in levels if l in cefr_list]
    try:
        limit = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        limit = 8
    try:
        offset = max(0, int(offset))
    except (TypeError, ValueError):
        offset = 0

    if explicit_unknown:
        filter_sql = " AND p.id IS NOT NULL AND p.known = 0"
    elif known is True:
        filter_sql = " AND p.known = 1"
    elif known is False:
        filter_sql = " AND (p.id IS NULL OR p.known = 0)"
    else:
        filter_sql = ""

    groups = {}
    with db_conn() as conn:
        for level in levels:
            rows = conn.execute(
                f"""
                SELECT w.id, w.word, w.cefr, w.tr, w.en, w.example,
                       COALESCE(p.known, 0) AS known,
                       COALESCE(p.times_seen, 0) AS times_seen
                FROM vocab_words w
                LEFT JOIN vocab_progress p
                  ON p.word_id = w.id AND p.user_id = ?
                WHERE w.cefr = ?{filter_sql}
                ORDER BY w.id
                LIMIT ? OFFSET ?
                """,
                (user_id, level, limit, offset),
            ).fetchall()
            words = [dict(r) for r in rows]
            matching = conn.execute(
                f"""
                SELECT COUNT(*)
                FROM vocab_words w
                LEFT JOIN vocab_progress p
                  ON p.word_id = w.id AND p.user_id = ?
                WHERE w.cefr = ?{filter_sql}
                """,
                (user_id, level),
            ).fetchone()[0]
            remaining = conn.execute(
                """
                SELECT COUNT(*)
                FROM vocab_words w
                LEFT JOIN vocab_progress p
                  ON p.word_id = w.id AND p.user_id = ?
                WHERE w.cefr = ? AND (p.id IS NULL OR p.known = 0)
                """,
                (user_id, level),
            ).fetchone()[0]
            total = conn.execute(
                "SELECT COUNT(*) FROM vocab_words WHERE cefr = ?", (level,)
            ).fetchone()[0]
            learned = conn.execute(
                """
                SELECT COUNT(*) FROM vocab_progress p
                JOIN vocab_words w ON w.id = p.word_id
                WHERE p.user_id = ? AND w.cefr = ? AND p.known = 1
                """,
                (user_id, level),
            ).fetchone()[0]
            groups[level] = {
                "label": level.upper(),
                "words": words,
                "returned": len(words),
                "matching": matching,
                "remaining": remaining,
                "total": total,
                "learned": learned,
            }
    return {"groups": groups}


def create_session(user_id, data):
    persona = (data.get("persona") or "tutor").strip() or "tutor"
    persona_name = (data.get("persona_name") or "").strip() or None
    level = (data.get("level") or "b2").strip() or "b2"
    voice = (data.get("voice") or "af_bella").strip() or "af_bella"
    length = (data.get("length") or "medium").strip() or "medium"
    with db_conn() as conn:
        cur = conn.execute(
            "INSERT INTO dialogue_sessions "
            "(user_id, started_at, persona, persona_name, level, voice, length) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, now_iso(), persona, persona_name, level, voice, length),
        )
        return cur.lastrowid


def add_turn(user_id, session_id, role, content):
    if role not in ("user", "assistant"):
        return False
    content = (content or "").strip()
    if not content:
        return False
    with db_conn() as conn:
        exists = conn.execute(
            "SELECT id FROM dialogue_sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id),
        ).fetchone()
        if not exists:
            return False
        conn.execute(
            "INSERT INTO dialogue_turns (session_id, role, content, created_at) "
            "VALUES (?, ?, ?, ?)",
            (session_id, role, content, now_iso()),
        )
        if role == "user":
            conn.execute(
                "UPDATE dialogue_sessions SET turns = turns + 1 WHERE id = ?",
                (session_id,),
            )
    return True


def end_session(user_id, session_id):
    with db_conn() as conn:
        conn.execute(
            "UPDATE dialogue_sessions SET ended_at = COALESCE(ended_at, ?) "
            "WHERE id = ? AND user_id = ?",
            (now_iso(), session_id, user_id),
        )


def save_pronunciation(user_id, target, heard, score, model):
    with db_conn() as conn:
        cur = conn.execute(
            "INSERT INTO pronunciation_results "
            "(user_id, created_at, target, heard, score, model) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, now_iso(), target, heard, int(score), model),
        )
        return cur.lastrowid


def session_duration(row):
    started = row["started_at"]
    ended = row["ended_at"] or now_iso()
    try:
        a = datetime.fromisoformat(started)
        b = datetime.fromisoformat(ended)
        return max(0, int((b - a).total_seconds()))
    except Exception:
        return 0


def get_session_detail(user_id, session_id):
    with db_conn() as conn:
        row = conn.execute(
            "SELECT * FROM dialogue_sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id),
        ).fetchone()
        if not row:
            return None
        turns = conn.execute(
            "SELECT role, content, created_at FROM dialogue_turns "
            "WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        ).fetchall()
    item = dict(row)
    item["duration_sec"] = session_duration(row)
    item["messages"] = [dict(t) for t in turns]
    return item


def get_stats(user_id):
    today = date.today()
    with db_conn() as conn:
        sessions = conn.execute(
            "SELECT COUNT(*) FROM dialogue_sessions WHERE user_id = ?", (user_id,)
        ).fetchone()[0]
        user_turns = conn.execute(
            "SELECT COUNT(*) FROM dialogue_turns t "
            "JOIN dialogue_sessions s ON s.id = t.session_id "
            "WHERE t.role = 'user' AND s.user_id = ?",
            (user_id,),
        ).fetchone()[0]
        pr = conn.execute(
            "SELECT COUNT(*), AVG(score), MAX(score) FROM pronunciation_results "
            "WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        recent_sessions = conn.execute(
            "SELECT s.*, "
            "  (SELECT COUNT(*) FROM dialogue_turns t WHERE t.session_id = s.id AND t.role = 'user') AS user_turns "
            "FROM dialogue_sessions s WHERE s.user_id = ? ORDER BY s.id DESC LIMIT 6",
            (user_id,),
        ).fetchall()
        recent_pron = conn.execute(
            "SELECT id, created_at, target, heard, score FROM pronunciation_results "
            "WHERE user_id = ? ORDER BY id DESC LIMIT 6",
            (user_id,),
        ).fetchall()

        rows = conn.execute(
            "SELECT d, SUM(n) AS n FROM ("
            "  SELECT substr(t.created_at, 1, 10) AS d, COUNT(*) AS n "
            "    FROM dialogue_turns t JOIN dialogue_sessions s ON s.id = t.session_id "
            "    WHERE t.role = 'user' AND s.user_id = ? GROUP BY d "
            "  UNION ALL "
            "  SELECT substr(created_at, 1, 10) AS d, COUNT(*) AS n "
            "    FROM pronunciation_results WHERE user_id = ? GROUP BY d"
            ") GROUP BY d",
            (user_id, user_id),
        ).fetchall()
        counts = {r["d"]: int(r["n"]) for r in rows}

        date_rows = conn.execute(
            "SELECT DISTINCT substr(t.created_at, 1, 10) AS d "
            "  FROM dialogue_turns t JOIN dialogue_sessions s ON s.id = t.session_id "
            "  WHERE t.role = 'user' AND s.user_id = ? "
            "UNION SELECT DISTINCT substr(created_at, 1, 10) AS d "
            "  FROM pronunciation_results WHERE user_id = ?",
            (user_id, user_id),
        ).fetchall()
        active_dates = {r["d"] for r in date_rows if r["d"]}

        top_personas = conn.execute(
            "SELECT persona, COUNT(*) AS n FROM dialogue_sessions "
            "WHERE user_id = ? GROUP BY persona ORDER BY n DESC LIMIT 4",
            (user_id,),
        ).fetchall()

    # Daily activity for the last 14 days
    activity = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        key = d.isoformat()
        activity.append(
            {
                "date": key,
                "label": d.strftime("%d.%m"),
                "short": d.strftime("%a"),
                "count": counts.get(key, 0),
            }
        )

    # Streak: consecutive active days ending today (or yesterday if today is empty)
    streak = 0
    cursor = today
    if cursor.isoformat() not in active_dates:
        cursor = today - timedelta(days=1)
    while cursor.isoformat() in active_dates:
        streak += 1
        cursor -= timedelta(days=1)

    recent = []
    for row in recent_sessions:
        item = dict(row)
        item["duration_sec"] = session_duration(row)
        recent.append(item)

    return {
        "totals": {
            "sessions": sessions,
            "turns": user_turns,
            "pronunciations": pr[0] or 0,
            "avg_score": round(pr[1]) if pr[1] is not None else None,
            "best_score": pr[2],
        },
        "streak": streak,
        "activity": activity,
        "recent_sessions": recent,
        "recent_pronunciations": [dict(r) for r in recent_pron],
        "top_personas": [dict(r) for r in top_personas],
        "today": today.isoformat(),
    }


def get_history(user_id, limit=30):
    with db_conn() as conn:
        sessions = conn.execute(
            "SELECT s.*, "
            "  (SELECT COUNT(*) FROM dialogue_turns t WHERE t.session_id = s.id AND t.role = 'user') AS user_turns "
            "FROM dialogue_sessions s WHERE s.user_id = ? ORDER BY s.id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        prons = conn.execute(
            "SELECT id, created_at, target, heard, score FROM pronunciation_results "
            "WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    out = []
    for row in sessions:
        item = dict(row)
        item["duration_sec"] = session_duration(row)
        out.append(item)
    return {"sessions": out, "pronunciations": [dict(r) for r in prons]}


def clear_history(user_id):
    with db_conn() as conn:
        conn.execute(
            "DELETE FROM dialogue_turns WHERE session_id IN "
            "(SELECT id FROM dialogue_sessions WHERE user_id = ?)",
            (user_id,),
        )
        conn.execute("DELETE FROM dialogue_sessions WHERE user_id = ?", (user_id,))
        conn.execute(
            "DELETE FROM pronunciation_results WHERE user_id = ?", (user_id,)
        )


# ---------------------------------------------------------------------------
# VoiceStudio proxy helpers
# ---------------------------------------------------------------------------

def vs_request(path, data=None, timeout=1800):
    url = VOICESTUDIO_URL + path
    headers = {}
    if VOICESTUDIO_API_KEY:
        headers["Authorization"] = "Bearer " + VOICESTUDIO_API_KEY
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        url, data=body, headers=headers, method="POST" if body is not None else "GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", "application/json"), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "text/plain"), e.read()
    except Exception as e:
        return 502, "application/json", json.dumps({"error": str(e)}).encode()


def vs_request_raw(path, body, content_type, timeout=1800):
    url = VOICESTUDIO_URL + path
    headers = {"Content-Type": content_type}
    if VOICESTUDIO_API_KEY:
        headers["Authorization"] = "Bearer " + VOICESTUDIO_API_KEY
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", "application/json"), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "text/plain"), e.read()
    except Exception as e:
        return 502, "application/json", json.dumps({"error": str(e)}).encode()


def vs_delete(path, timeout=60):
    url = VOICESTUDIO_URL + path
    headers = {}
    if VOICESTUDIO_API_KEY:
        headers["Authorization"] = "Bearer " + VOICESTUDIO_API_KEY
    req = urllib.request.Request(url, headers=headers, method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", "application/json"), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "text/plain"), e.read()
    except Exception as e:
        return 502, "application/json", json.dumps({"error": str(e)}).encode()


# ---------------------------------------------------------------------------
# Speech engine
# ---------------------------------------------------------------------------

_lock = threading.Lock()
_phoneme = None
_whisper_models = {}

SPEECH_URL = os.environ.get("SPEECH_SERVICE_URL", "http://127.0.0.1:7100").rstrip("/")
if not re.match(r"^http://(127\.0\.0\.1|localhost|\[::1\])(:\d+)?$", SPEECH_URL):
    raise SystemExit("SPEECH_SERVICE_URL must be a loopback http URL")


class SpeechError(RuntimeError):
    """The Ses Stüdyosu (speech-service) is down or refused the request."""


def speech_studio(path, payload=None, timeout=300):
    """Call the Ses Stüdyosu (RFC-007: models live in the studio, no local fallback)."""
    req = urllib.request.Request(
        SPEECH_URL + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        raise SpeechError(f"Ses Stüdyosu: {msg or e.code}") from e
    except (urllib.error.URLError, OSError) as e:
        raise SpeechError(
            f"Ses Stüdyosu çalışmıyor ({SPEECH_URL}); app-monitoring'den speech-service'i başlatın"
        ) from e


def synth_studio(text, language, voice=None):
    payload = {"text": text, "language": language, "response_format": "json"}
    if voice:
        payload["voice"] = voice
    data = speech_studio("/v1/synthesize", payload)
    with wave.open(io.BytesIO(base64.b64decode(data["audio_wav_base64"])), "rb") as w:
        rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2" if width == 2 else "<i4")
    audio = pcm.astype(np.float32) / (32768.0 if width == 2 else 2147483648.0)
    if channels > 1:
        audio = audio.reshape(-1, channels).mean(axis=1)
    words = [
        {"text": w["text"], "start": w["start"], "end": w["end"]}
        for w in (data.get("words") or [])
    ]
    return audio, rate, words


def synth_tr(text):
    return synth_studio(text, "tr")


def synth_en(text, voice="af_heart"):
    return synth_studio(text, "en", f"kokoro:{voice}")


SYNTH = {"tr": synth_tr, "en": synth_en}


def get_whisper(size, compute_type):
    key = (size, compute_type)
    with _lock:
        if key not in _whisper_models:
            from faster_whisper import WhisperModel

            print(f"Whisper {size} ({compute_type}) yükleniyor...")
            _whisper_models[key] = WhisperModel(
                size, device="cpu", compute_type=compute_type
            )
        return _whisper_models[key]


def resample(samples, sample_rate, target=16000):
    if sample_rate == target:
        return samples
    n = int(round(len(samples) * target / sample_rate))
    x_old = np.arange(len(samples))
    x_new = np.linspace(0, len(samples), n, endpoint=False)
    return np.interp(x_new, x_old, samples).astype(np.float32)


def decode_audio(audio_b64):
    raw = base64.b64decode(audio_b64)
    with wave.open(io.BytesIO(raw), "rb") as w:
        sample_rate = w.getframerate()
        frames = w.readframes(w.getnframes())
    pcm = np.frombuffer(frames, dtype="<i2").astype(np.float32) / 32768.0
    return pcm, sample_rate


def transcribe(audio_b64, size, language, compute_type):
    pcm, sample_rate = decode_audio(audio_b64)
    audio = resample(pcm, sample_rate)
    model = get_whisper(size, compute_type)
    segments, info = model.transcribe(
        audio,
        beam_size=5,
        vad_filter=True,
        language=language or None,
    )
    text = "".join(s.text for s in segments).strip()
    return {
        "text": text,
        "language": info.language,
        "language_probability": info.language_probability,
    }


def get_phoneme():
    global _phoneme
    with _lock:
        if _phoneme is None:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

            print(f"Fonem modeli yükleniyor: {PHONEME_MODEL}")
            processor = Wav2Vec2Processor.from_pretrained(PHONEME_MODEL)
            model = Wav2Vec2ForCTC.from_pretrained(PHONEME_MODEL)
            model.eval()
            _phoneme = (processor, model)
        return _phoneme


def phonemize_audio(audio, sample_rate):
    import torch

    processor, model = get_phoneme()
    samples = resample(np.asarray(audio, dtype=np.float32), sample_rate, target=16000)
    inputs = processor(samples, sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = model(inputs.input_values).logits
    predicted_ids = torch.argmax(logits, dim=-1)
    text = processor.batch_decode(predicted_ids)[0]
    return [t for t in text.split(" ") if t]


def _tokens(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def align_words(tw, hw):
    sm = difflib.SequenceMatcher(None, tw, hw)
    t_out = []
    h_out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                t_out.append({"word": tw[i1 + k], "status": "ok", "heard": tw[i1 + k]})
                h_out.append({"status": "ok"})
        elif tag == "replace":
            for k in range(i2 - i1):
                h = hw[j1 + k] if (j1 + k) < j2 else ""
                t_out.append({"word": tw[i1 + k], "status": "wrong" if h else "miss", "heard": h})
            for k in range(j2 - j1):
                h_out.append({"status": "wrong"})
        elif tag == "delete":
            for k in range(i2 - i1):
                t_out.append({"word": tw[i1 + k], "status": "miss", "heard": ""})
        elif tag == "insert":
            for k in range(j2 - j1):
                t_out.append({"word": "", "status": "extra", "heard": hw[j1 + k]})
                h_out.append({"status": "wrong"})
    return t_out, h_out


def align_phones(ref, user):
    sm = difflib.SequenceMatcher(None, ref, user)
    items = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                items.append({"phone": ref[i1 + k], "status": "ok", "heard": ref[i1 + k]})
        elif tag == "replace":
            for k in range(max(i2 - i1, j2 - j1)):
                rp = ref[i1 + k] if (i1 + k) < i2 else ""
                hp = user[j1 + k] if (j1 + k) < j2 else ""
                items.append({"phone": rp, "status": "wrong" if hp else "miss", "heard": hp})
        elif tag == "delete":
            for k in range(i2 - i1):
                items.append({"phone": ref[i1 + k], "status": "miss", "heard": ""})
        elif tag == "insert":
            for k in range(j2 - j1):
                items.append({"phone": "", "status": "extra", "heard": user[j1 + k]})
    ok = sum(1 for it in items if it["status"] == "ok")
    score = round(100 * ok / len(ref)) if ref else 0
    return items, score


def word_phones(text, ref, ref_status):
    processor = get_phoneme()[0]
    out = []
    pos = 0
    for w in _tokens(text):
        ph = [t for t in str(processor.tokenizer.phonemize(w)).split(" ") if t]
        chars = []
        for k in range(len(ph)):
            if pos + k < len(ref_status):
                st = ref_status[pos + k]
                chars.append(
                    {
                        "phone": ref[pos + k],
                        "status": st["status"],
                        "heard": st["heard"] if st["status"] != "ok" else "",
                    }
                )
            else:
                chars.append({"phone": ph[k], "status": "ok", "heard": ""})
        out.append({"word": w, "phones": chars})
        pos += len(ph)
    return out


def pronounce(audio_b64, target, size, compute_type):
    audio, sample_rate = decode_audio(audio_b64)
    model = get_whisper(size, compute_type)
    segments, info = model.transcribe(
        resample(audio, sample_rate),
        beam_size=5,
        vad_filter=True,
        language="en",
        word_timestamps=True,
    )
    whisper_words = []
    for s in segments:
        for w in s.words or []:
            whisper_words.append({"text": w.word, "start": w.start, "end": w.end})
    heard = " ".join(w["text"] for w in whisper_words).strip()
    hw = [t for t in (re.sub(r"[^a-z0-9']", "", w["text"].lower()) for w in whisper_words) if t]
    tw = _tokens(target)
    t_out, h_out = align_words(tw, hw)
    for i, seg in enumerate(whisper_words):
        seg["status"] = h_out[i]["status"] if i < len(h_out) else "ok"
    ref_audio, ref_rate, _ = synth_en(target)
    ref_phones = phonemize_audio(ref_audio, ref_rate)
    user_phones = phonemize_audio(audio, sample_rate)
    phones_items, _ = align_phones(ref_phones, user_phones)
    ref_status = [it for it in phones_items if it["phone"]]
    ok = sum(1 for it in ref_status if it["status"] == "ok")
    score = round(100 * ok / len(ref_phones)) if ref_phones else 0
    return {
        "heard": heard,
        "words": t_out,
        "heard_words": whisper_words,
        "phones": phones_items,
        "word_phones": word_phones(target, ref_phones, ref_status),
        "score": score,
    }


CHAT_SCHEMA = {
    "type": "object",
    "properties": {"reply": {"type": "string"}},
    "required": ["reply"],
}


def chat(messages):
    """The next assistant message, from Hikaye Stüdyosu (story-service, `dialogue_chat`)."""
    body = json.dumps(
        {"inputs": {"messages": messages}, "schema": CHAT_SCHEMA, "strict": True,
         "client": "lang-practice"}
    ).encode()
    req = urllib.request.Request(
        f"{STORY_URL}/v1/tasks/dialogue_chat", data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        try:
            detail = json.load(e)["error"]["message"]
        except Exception:
            detail = f"HTTP {e.code}"
        raise StoryError(detail) from e
    except (urllib.error.URLError, OSError) as e:
        raise StoryError(f"{STORY_URL} yanit vermiyor ({e})") from e
    return str((data.get("result") or {}).get("reply", "")).strip()


def to_wav_bytes(audio, sample_rate):
    pcm = np.clip(audio, -1.0, 1.0)
    pcm = (pcm * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


def port_open(port, host="127.0.0.1"):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.3)
    try:
        return s.connect_ex((host, port)) == 0
    finally:
        s.close()


PUBLIC_API = {
    "/api/health",
    "/api/auth/me",
    "/api/auth/login",
    "/api/auth/register",
    "/api/auth/logout",
}


def needs_auth(path):
    if path in PUBLIC_API:
        return False
    return (
        path.startswith("/api/")
        or path.startswith("/vs/")
        or path in ("/speak", "/transcribe", "/chat", "/pronounce")
    )


# ---------------------------------------------------------------------------
# HTTP server
# ---------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    server_version = "LangPractice/1.0"

    def _send(self, code, body, ctype="text/plain; charset=utf-8", headers=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net 'sha256-qdkj/hNmb8rDAkOYd1Dveaw9Wk+AYjF5XWHsHWPVpyU='; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "media-src 'self' data: blob:; "
            "worker-src 'self' blob:; "
            "connect-src 'self' https://cdn.jsdelivr.net; "
            "base-uri 'self';",
        )
        for name, value in headers or []:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj, headers=None):
        self._send(
            code,
            json.dumps(obj, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8",
            headers,
        )

    # ---- auth helpers ----

    def _cookie(self, name):
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        jar = SimpleCookie()
        try:
            jar.load(raw)
        except Exception:
            return None
        morsel = jar.get(name)
        return morsel.value if morsel else None

    def _auth_user(self):
        return user_for_token(self._cookie(COOKIE_NAME))

    def _session_cookie(self, token):
        return (
            "Set-Cookie",
            f"{COOKIE_NAME}={token}; Path=/; Max-Age={SESSION_DAYS * 86400}; "
            "HttpOnly; SameSite=Lax",
        )

    def _clear_cookie(self):
        return (
            "Set-Cookie",
            f"{COOKIE_NAME}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax",
        )

    def _guard(self, path):
        """Return True when the request may continue."""
        if path == "/api/auth/me":
            if not self.user:
                self._json(200, {"user": None, "preferences": {}})
            else:
                self._json(
                    200,
                    {
                        "user": user_public(self.user),
                        "preferences": get_user_preferences(self.user["id"]),
                    },
                )
            return False
        if needs_auth(path) and not self.user:
            self._json(401, {"error": "Giriş gerekli"})
            return False
        return True

    def _serve_file(self, path):
        full = os.path.normpath(path)
        allowed = (os.path.normpath(STATIC_DIR), os.path.normpath(RESOURCE_DIR))
        if not any(full == r or full.startswith(r + os.sep) for r in allowed):
            self._send(404, "not found")
            return
        if not os.path.isfile(full):
            self._send(404, "not found")
            return
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            self._send(200, f.read(), ctype)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        self.user = self._auth_user()

        if path in ("/", "/index.html"):
            self._serve_file(os.path.join(STATIC_DIR, "index.html"))
            return
        if path == "/favicon.ico":
            self._send(204, b"")
            return
        if path.startswith("/static/"):
            rel = urllib.parse.unquote(path[len("/static/"):])
            self._serve_file(os.path.join(STATIC_DIR, rel))
            return
        if path.startswith("/resources/"):
            rel = urllib.parse.unquote(path[len("/resources/"):])
            self._serve_file(os.path.join(RESOURCE_DIR, rel))
            return

        if not self._guard(path):
            return

        # ---- App API ----
        if path == "/api/health":
            self._json(
                200,
                {
                    "story": port_open(7300),
                    "speech": port_open(7100),
                    "voicestudio": port_open(3900),
                },
            )
            return
        if path == "/api/stats":
            self._json(200, get_stats(self.user["id"]))
            return
        if path == "/api/history":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            try:
                limit = max(1, min(200, int(qs.get("limit", ["30"])[0])))
            except ValueError:
                limit = 30
            self._json(200, get_history(self.user["id"], limit))
            return
        m = re.match(r"^/api/sessions/(\d+)$", path)
        if m:
            detail = get_session_detail(self.user["id"], int(m.group(1)))
            if detail is None:
                self._json(404, {"error": "Oturum bulunamadı"})
            else:
                self._json(200, detail)
            return

        # ---- Vocabulary ----
        if path == "/api/vocab/words":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            try:
                limit = max(1, min(200, int(qs.get("limit", ["50"])[0])))
            except ValueError:
                limit = 50
            try:
                offset = max(0, int(qs.get("offset", ["0"])[0]))
            except ValueError:
                offset = 0
            q = qs.get("q", [""])[0]
            cefr = qs.get("cefr", [""])[0]
            known = qs.get("known", [None])[0]
            known_filter = None if known is None else (known == "1")
            self._json(
                200,
                get_vocab_words(
                    self.user["id"],
                    q=q,
                    cefr=cefr,
                    limit=limit,
                    offset=offset,
                    known=known_filter,
                ),
            )
            return
        if path == "/api/vocab/lookup":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            word = (qs.get("word", [""])[0] or "").strip().lower()
            if not word:
                self._json(400, {"error": "word gerekli"})
                return
            user_id = self.user["id"]
            with db_conn() as conn:
                row = conn.execute(
                    "SELECT w.id, w.word, w.cefr, w.tr, w.en FROM vocab_words w WHERE lower(w.word) = ?",
                    (word,),
                ).fetchone()
                if not row:
                    self._json(200, {"word": word, "found": False, "in_pool": False})
                    return
                word_id = row["id"]
                prog = conn.execute(
                    "SELECT known FROM vocab_progress WHERE user_id = ? AND word_id = ?",
                    (user_id, word_id),
                ).fetchone()
                known = prog["known"] if prog else None
                # in_pool = henüz bilinmeyen veya öğrenilmekte olan kelime
                in_pool = (known is None or known == 0)
            self._json(200, {
                "id": word_id,
                "word": row["word"],
                "cefr": row["cefr"],
                "tr": row["tr"],
                "en": row["en"],
                "found": True,
                "in_pool": in_pool,
                "known": bool(known == 1)
            })
            return

        if path == "/api/vocab/add-to-pool":
            word = (data.get("word") or "").strip().lower()
            if not word:
                self._json(400, {"error": "word gerekli"})
                return
            with db_conn() as conn:
                row = conn.execute("SELECT id FROM vocab_words WHERE lower(word) = ?", (word,)).fetchone()
                if not row:
                    self._json(404, {"error": "Kelime veritabanında yok"})
                    return
                conn.execute(
                    "INSERT INTO vocab_progress (user_id, word_id, known, times_seen, last_reviewed) "
                    "VALUES (?, ?, 0, 0, ?) "
                    "ON CONFLICT(user_id, word_id) DO UPDATE SET known = 0, "
                    "times_seen = times_seen + 1, last_reviewed = excluded.last_reviewed",
                    (self.user["id"], row["id"], now_iso()),
                )
            self._json(200, {"ok": True, "added": True})
            return

        if path == "/api/vocab/add-word":
            word = (data.get("word") or "").strip().lower()
            tr = (data.get("tr") or "").strip()
            cefr = (data.get("cefr") or "a1").strip()
            en = (data.get("en") or "").strip()
            example = (data.get("example") or "").strip()
            if not word or not tr:
                self._json(400, {"error": "word ve tr gerekli"})
                return
            with db_conn() as conn:
                existing = conn.execute(
                    "SELECT id FROM vocab_words WHERE lower(word) = ?", (word,)
                ).fetchone()
                if existing:
                    self._json(
                        200,
                        {"ok": True, "id": existing["id"], "word": word, "tr": tr, "exists": True},
                    )
                    return
                cur = conn.execute(
                    "INSERT INTO vocab_words (word, cefr, tr, en, example) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (word, cefr, tr, en, example),
                )
                word_id = cur.lastrowid
            self._json(
                200,
                {"ok": True, "id": word_id, "word": word, "tr": tr, "exists": False},
            )
            return
        if path == "/api/vocab/progress":
            self._json(200, get_vocab_progress(self.user["id"]))
            return
        if path == "/api/vocab/stats":
            self._json(200, vocab_stats(self.user["id"]))
            return
        if path == "/api/preferences":
            self._json(200, get_user_preferences(self.user["id"]))
            return
        if path == "/api/vocab/next":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            cefr_raw = qs.get("cefr", [""])[0]
            cefr_list = [c.strip() for c in cefr_raw.split(",") if c.strip()] if cefr_raw else []
            known_raw = qs.get("known", [None])[0]
            known = None if known_raw in (None, "") else (known_raw == "1")
            explicit_unknown = qs.get("explicit_unknown", ["0"])[0] == "1"
            try:
                limit = max(1, min(50, int(qs.get("limit", ["8"])[0])))
            except ValueError:
                limit = 8
            try:
                offset = max(0, int(qs.get("offset", ["0"])[0]))
            except ValueError:
                offset = 0
            self._json(
                200,
                get_vocab_next(
                    self.user["id"],
                    cefr_list=cefr_list,
                    limit=limit,
                    offset=offset,
                    known=known,
                    explicit_unknown=explicit_unknown,
                ),
            )
            return
        if path == "/api/phrases/categories":
            self._json(200, get_phrase_categories(self.user["id"]))
            return
        if path == "/api/phrases/all":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            categories = qs.get("categories", [""])[0]
            levels = qs.get("levels", [""])[0]
            self._json(200, get_phrase_all(self.user["id"], categories=categories, levels=levels))
            return
        if path == "/api/phrases/next":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            category = qs.get("category", [""])[0]
            try:
                limit = max(1, min(50, int(qs.get("limit", ["8"])[0])))
            except ValueError:
                limit = 8
            try:
                offset = max(0, int(qs.get("offset", ["0"])[0]))
            except ValueError:
                offset = 0
            self._json(
                200,
                get_phrase_next(self.user["id"], category=category, limit=limit, offset=offset),
            )
            return
        if path == "/api/phrases/stats":
            self._json(200, phrase_stats(self.user["id"]))
            return
        if path == "/api/phrasal-verbs/categories":
            self._json(200, get_phrasal_categories(self.user["id"]))
            return
        if path == "/api/phrasal-verbs/list":
            self._json(200, list_phrasal_verbs())
            return
        if path == "/api/phrasal-verbs/all":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            levels = qs.get("levels", [""])[0]
            self._json(200, get_phrasal_all(self.user["id"], levels=levels))
            return
        if path == "/api/phrasal-verbs/next":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            level = qs.get("level", [""])[0]
            try:
                limit = max(1, min(50, int(qs.get("limit", ["8"])[0])))
            except ValueError:
                limit = 8
            try:
                offset = max(0, int(qs.get("offset", ["0"])[0]))
            except ValueError:
                offset = 0
            self._json(
                200,
                get_phrasal_next(self.user["id"], level=level, limit=limit, offset=offset),
            )
            return
        if path == "/api/phrasal-verbs/stats":
            self._json(200, phrasal_stats(self.user["id"]))
            return
        if path == "/api/phrasal-verbs/progress":
            data = self._read_body()
            phrasal_id = int(data.get("phrasal_id", 0))
            known = bool(data.get("known", False))
            self._json(200, save_phrasal_progress(self.user["id"], phrasal_id, known))
            return

        # ---- Daily Dialogues ----
        if path == "/api/dialogues/scenarios":
            self._json(200, get_dialogue_scenarios(self.user["id"]))
            return
        if path == "/api/dialogues/next":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            scenario = qs.get("scenario", [""])[0]
            # parse_qs may return ["a1,b1"] (comma-joined) or ["a1", "b1"]; flatten both
            levels_raw = qs.get("levels", [])
            levels = []
            for item in levels_raw:
                levels.extend([x.strip() for x in str(item).split(",") if x.strip()])
            try:
                limit = max(1, min(50, int(qs.get("limit", ["8"])[0])))
            except ValueError:
                limit = 8
            try:
                offset = max(0, int(qs.get("offset", ["0"])[0]))
            except ValueError:
                offset = 0
            self._json(
                200,
                get_dialogue_next(self.user["id"], scenario=scenario, limit=limit, offset=offset, levels=levels),
            )
            return
        if path == "/api/dialogues/stats":
            self._json(200, dialogue_stats(self.user["id"]))
            return

        # ---- VoiceStudio proxy (GET) ----
        vs_paths = {
            "/vs/discover": "/.well-known/voicestudio-speech",
            "/vs/voices": "/v1/audio/voices",
            "/vs/models": "/v1/models",
            "/vs/profiles": "/profiles",
        }
        vs_path = vs_paths.get(path)
        if vs_path is not None:
            code, ctype, body = vs_request(vs_path, timeout=15)
            self._send(code, body, ctype)
            return

        self._send(404, "not found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        path = urllib.parse.urlparse(self.path).path
        self.user = self._auth_user()

        try:
            if path == "/vs/profiles":
                if not self.user:
                    self._json(401, {"error": "Giriş gerekli"})
                    return
                ctype = self.headers.get("Content-Type", "")
                code, rct, body = vs_request_raw("/profiles", raw, ctype)
                self._send(code, body, rct)
                return

            try:
                data = json.loads(raw or b"{}")
            except json.JSONDecodeError:
                self._json(400, {"error": "Geçersiz JSON"})
                return
            if not isinstance(data, dict):
                self._json(400, {"error": "JSON nesnesi bekleniyor"})
                return

            # ---- Auth ----
            if path == "/api/auth/register":
                try:
                    row = register_user(data.get("username"), data.get("password"))
                except ValueError as e:
                    self._json(400, {"error": str(e)})
                    return
                token = create_auth_token(row["id"])
                self._json(
                    200,
                    {"user": user_public(row)},
                    headers=[self._session_cookie(token)],
                )
                return

            if path == "/api/auth/login":
                row = authenticate_user(data.get("username"), data.get("password"))
                if row is None:
                    self._json(401, {"error": "Kullanıcı adı veya şifre hatalı."})
                    return
                token = create_auth_token(row["id"])
                self._json(
                    200,
                    {"user": user_public(row)},
                    headers=[self._session_cookie(token)],
                )
                return

            if path == "/api/auth/logout":
                delete_auth_token(self._cookie(COOKIE_NAME))
                self._json(200, {"ok": True}, headers=[self._clear_cookie()])
                return

            if path == "/api/preferences":
                key = data.get("key")
                value = data.get("value")
                if not key:
                    self._json(400, {"error": "key gerekli"})
                    return
                set_user_preference(self.user["id"], key, value)
                self._json(200, {"ok": True})
                return

            # ---- Vocabulary ----
            if path == "/api/vocab/progress":
                word_id = data.get("word_id")
                known = data.get("known", True)
                if not word_id:
                    self._json(400, {"error": "word_id gerekli"})
                    return
                self._json(200, save_vocab_progress(self.user["id"], int(word_id), bool(known)))
                return

            if path == "/api/vocab/add-word":
                word = (data.get("word") or "").strip().lower()
                tr = (data.get("tr") or "").strip()
                cefr = (data.get("cefr") or "a1").strip()
                en = (data.get("en") or "").strip()
                example = (data.get("example") or "").strip()
                if not word or not tr:
                    self._json(400, {"error": "word ve tr gerekli"})
                    return
                with db_conn() as conn:
                    existing = conn.execute(
                        "SELECT id FROM vocab_words WHERE lower(word) = ?", (word,)
                    ).fetchone()
                    if existing:
                        self._json(
                            200,
                            {"ok": True, "id": existing["id"], "word": word, "tr": tr, "exists": True},
                        )
                        return
                    cur = conn.execute(
                        "INSERT INTO vocab_words (word, cefr, tr, en, example) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (word, cefr, tr, en, example),
                    )
                    word_id = cur.lastrowid
                self._json(
                    200,
                    {"ok": True, "id": word_id, "word": word, "tr": tr, "exists": False},
                )
                return

            if path == "/api/phrases/progress":
                sentence_id = data.get("sentence_id")
                known = data.get("known", True)
                if not sentence_id:
                    self._json(400, {"error": "sentence_id gerekli"})
                    return
                self._json(200, save_phrase_progress(self.user["id"], int(sentence_id), bool(known)))
                return
            if path == "/api/phrasal-verbs/progress":
                phrasal_id = data.get("phrasal_id")
                known = data.get("known", True)
                if not phrasal_id:
                    self._json(400, {"error": "phrasal_id gerekli"})
                    return
                self._json(200, save_phrasal_progress(self.user["id"], int(phrasal_id), bool(known)))
                return

            if path == "/api/dialogues/progress":
                line_id = data.get("line_id")
                known = data.get("known", True)
                if not line_id:
                    self._json(400, {"error": "line_id gerekli"})
                    return
                self._json(200, save_dialogue_progress(self.user["id"], int(line_id), bool(known)))
                return

            if not self._guard(path):
                return

            # ---- App API ----
            if path == "/api/sessions":
                sid = create_session(self.user["id"], data)
                self._json(200, {"id": sid})
                return

            m = re.match(r"^/api/sessions/(\d+)/turns$", path)
            if m:
                ok = add_turn(
                    self.user["id"],
                    int(m.group(1)),
                    data.get("role"),
                    data.get("content"),
                )
                self._json(200 if ok else 400, {"ok": ok})
                return

            m = re.match(r"^/api/sessions/(\d+)/end$", path)
            if m:
                end_session(self.user["id"], int(m.group(1)))
                self._json(200, {"ok": True})
                return

            # ---- Speech ----
            if path == "/speak":
                text = (data.get("text") or "").strip()
                if not text:
                    self._json(400, {"error": "Metin gerekli"})
                    return
                lang = data.get("lang") or "tr"
                synth = SYNTH.get(lang)
                if synth is None:
                    self._json(400, {"error": "Bilinmeyen dil"})
                    return
                try:
                    if lang == "en":
                        voice = data.get("voice") or "af_heart"
                        if voice not in KOKORO_VOICES:
                            voice = "af_heart"
                        audio, sample_rate, words = synth_en(text, voice)
                    else:
                        audio, sample_rate, words = synth(text)
                except SpeechError as e:
                    self._json(503, {"error": str(e)})
                    return
                payload = {
                    "audio": base64.b64encode(to_wav_bytes(audio, sample_rate)).decode(),
                    "sample_rate": sample_rate,
                    "duration": len(audio) / sample_rate,
                    "words": words,
                }
                self._json(200, payload)
                return

            if path == "/transcribe":
                result = transcribe(
                    data.get("audio") or "",
                    data.get("model") or DEFAULT_WHISPER,
                    data.get("language") or None,
                    data.get("compute_type") or "int8",
                )
                self._json(200, result)
                return

            if path == "/chat":
                try:
                    reply = chat(data.get("messages") or [])
                except Exception as e:
                    self._json(
                        502,
                        {
                            "error": "Hikaye Stüdyosu'na ulaşılamadı. app-monitoring menüsünden "
                            f"Story Service'i başlat ({e})"
                        },
                    )
                    return
                self._json(200, {"reply": reply})
                return

            if path == "/pronounce":
                target = (data.get("target") or "").strip()
                if not target:
                    self._json(400, {"error": "Hedef metin gerekli"})
                    return
                model = data.get("model") or DEFAULT_WHISPER
                try:
                    result = pronounce(
                        data.get("audio") or "",
                        target,
                        model,
                        data.get("compute_type") or "int8",
                    )
                except SpeechError as e:
                    self._json(503, {"error": str(e)})
                    return
                result["id"] = save_pronunciation(
                    self.user["id"],
                    target,
                    result.get("heard", ""),
                    result.get("score", 0),
                    model,
                )
                result["created_at"] = now_iso()
                self._json(200, result)
                return

            # ---- VoiceStudio proxy (POST) ----
            if path == "/vs/speech":
                payload = {
                    k: data.get(k)
                    for k in (
                        "input", "voice", "model", "response_format",
                        "speed", "language", "instruct", "instructions",
                    )
                    if data.get(k) is not None
                }
                if not payload.get("input"):
                    self._json(400, {"error": "input required"})
                    return
                code, ctype, body = vs_request("/v1/audio/speech", data=payload)
                self._send(code, body, ctype)
                return

            self._send(404, "not found")

        except Exception as e:
            print(f"Hata ({path}): {e}")
            self._json(500, {"error": str(e)})

    def do_DELETE(self):
        path = urllib.parse.urlparse(self.path).path
        self.user = self._auth_user()
        if not self._guard(path):
            return
        if path == "/api/history":
            clear_history(self.user["id"])
            self._json(200, {"ok": True})
            return
        prefix = "/vs/profile/"
        if path.startswith(prefix):
            pid = urllib.parse.quote(urllib.parse.unquote(path[len(prefix):]))
            code, ctype, body = vs_delete("/profiles/" + pid)
            self._send(code, body, ctype)
            return
        self._send(404, "not found")

    def log_message(self, fmt, *args):
        pass


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.2)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


if __name__ == "__main__":
    init_db()

    # HTTPS/SSL destek: sertifika dosyaları varsa otomatik HTTPS
    cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "192.168.1.3+3.pem")
    key_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "192.168.1.3+3-key.pem")
    ssl_ctx = None
    proto = "http"
    if os.path.exists(cert_path) and os.path.exists(key_path):
        ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_ctx.load_cert_chain(cert_path, key_path)
        proto = "https"

    print(f"LinguaLab hazır → {proto}://127.0.0.1:{PORT}/")
    ip = lan_ip()
    if HOST == "0.0.0.0" and ip:
        print(f"Aynı ağdakiler → {proto}://{ip}:{PORT}/")
        if proto == "https":
            print(f"  ⚠️  iPhone mikrofon için: {proto}://{ip}:{PORT}/ (HTTPS gerekli)")
            print(f"     rootCA.pem'i iPhone'a yükleyin: ~/Library/Application Support/mkcert/rootCA.pem")
    print(f"Veritabanı: {DB_PATH}")
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    if ssl_ctx:
        httpd.socket = ssl_ctx.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()
