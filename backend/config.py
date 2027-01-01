
"""Central application configuration."""

from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

DATABASE_PATH = DATA_DIR / "simplan.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

APP_TIMEZONE = ZoneInfo("America/Toronto")

DEFAULT_DAILY_LIMITS = [
    240,  # Monday
    240,  # Tuesday
    240,  # Wednesday
    240,  # Thursday
    240,  # Friday
    300,  # Saturday
    300,  # Sunday
]

DEFAULT_STUDY_START = "09:00"
DEFAULT_STUDY_END = "23:00"

DEFAULT_MAX_CONTINUOUS_MINUTES = 90
DEFAULT_BREAK_MINUTES = 15

DEFAULT_PLANNING_HORIZON_DAYS = 14
