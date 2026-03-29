import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
BOT_PROXY = os.getenv("BOT_PROXY")


def _shared_root() -> str | None:
    d = (os.getenv("SHARED_DIR") or "").strip()
    if d:
        return d
    default = "/app/shared"
    if os.path.isdir(default):
        return default
    return None


_shared = _shared_root()

if _shared:
    DATABASE_PATH = os.path.join(_shared, "users.db")
    _shared_components = os.path.join(_shared, "components.json")
    COMPONENTS_PATH = (
        _shared_components if os.path.isfile(_shared_components) else "data/components.json"
    )
    TEMP_DIR = os.path.join(_shared, "temp")
else:
    DATABASE_PATH = os.getenv("DATABASE_PATH", "users.db")
    COMPONENTS_PATH = os.getenv("COMPONENTS_PATH", "data/components.json")
    TEMP_DIR = "temp"