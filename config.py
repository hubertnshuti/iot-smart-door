"""
Central configuration for the Lab Access Control system.

Hardware and tuning values live here. Secrets (email, Telegram, SMS) are
read only from environment variables or a .env file in the project root;
see .env.example. An alert channel is enabled only when its credentials
are set.
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
except ImportError:
    pass


def _env(name, default=""):
    return os.environ.get(name, default).strip()


# ---------- GPIO PINS (BCM numbering) ----------
SERVO_PIN = 18
BUZZER_PIN = 17

# ---------- SERVO ANGLES ----------
SERVO_LOCKED_ANGLE = 125
SERVO_OPEN_ANGLE = 0
RELOCK_DELAY_SECONDS = 5

# ---------- FACE RECOGNITION ----------
FACE_MODEL = "buffalo_sc"
MATCH_THRESHOLD = 0.45
RECOGNIZE_EVERY_N_FRAMES = 10
COOLDOWN_SECONDS = 15

# ---------- CAMERA ----------
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# ---------- WEB SERVER ----------
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
SECRET_KEY = _env("SECRET_KEY", "dev-only-secret-key-change-me")

# ---------- ADMIN SEED ----------
DEFAULT_ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin1234")

# ---------- DEMO STUDENT CREDENTIALS (documented in SETUP.md) ----------
DEMO_STUDENT_REG      = "DEMO/2024/001"
DEMO_STUDENT_PASSWORD = "demo1234"

# ---------- EMAIL (SMTP, e.g. Gmail with an App Password) ----------
SMTP_SERVER    = _env("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT      = int(_env("SMTP_PORT", "587"))
EMAIL_FROM     = _env("EMAIL_FROM")
EMAIL_PASSWORD = _env("EMAIL_PASSWORD")
EMAIL_TO       = _env("EMAIL_TO")
EMAIL_ENABLED  = bool(EMAIL_FROM and EMAIL_PASSWORD and EMAIL_TO)

# ---------- TELEGRAM ----------
TELEGRAM_BOT_TOKEN = _env("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID   = _env("TELEGRAM_CHAT_ID")
TELEGRAM_ENABLED   = bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)

# ---------- SMS (Infobip) ----------
INFOBIP_BASE_URL = _env("INFOBIP_BASE_URL")   # e.g. xxxxxx.api.infobip.com
INFOBIP_API_KEY  = _env("INFOBIP_API_KEY")
SMS_SENDER       = _env("SMS_SENDER", "ServiceSMS")   # Infobip trial sender
SMS_TO           = _env("SMS_TO")                     # international format, no +
SMS_ENABLED      = bool(INFOBIP_BASE_URL and INFOBIP_API_KEY and SMS_TO)

# ---------- GRANT DURATION PRESETS (minutes) ----------
GRANT_DURATION_PRESETS = [30, 60, 90, 120, 180, 240]

# ---------- FILE UPLOADS ----------
MAX_UPLOAD_BYTES = 5 * 1024 * 1024   # 5 MB per file

# ---------- PATHS ----------
# Runtime data (database, photos, uploads) lives in <project>/data/,
# which is ignored by git.
PROJECT_ROOT        = os.path.dirname(os.path.abspath(__file__))
DATA_DIR            = os.environ.get("DATA_DIR", os.path.join(PROJECT_ROOT, "data"))
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH             = os.path.join(DATA_DIR, "data.db")
KNOWN_FACES_DIR     = os.path.join(DATA_DIR, "known_faces")
SNAPSHOTS_DIR       = os.path.join(DATA_DIR, "snapshots")
STUDENT_PHOTOS_DIR  = os.path.join(DATA_DIR, "student_photos")
STAFF_PHOTOS_DIR    = os.path.join(DATA_DIR, "staff_photos")
UPLOADS_DIR         = os.path.join(DATA_DIR, "uploads")
UPLOADS_CARDS_DIR   = os.path.join(UPLOADS_DIR, "cards")
UPLOADS_RECO_DIR    = os.path.join(UPLOADS_DIR, "reco")

# Link included in alert messages
DASHBOARD_URL = _env("DASHBOARD_URL", f"http://localhost:{WEB_PORT}")
