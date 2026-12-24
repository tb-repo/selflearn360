from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    model: str
    workspace: Path


def load_settings() -> Settings:
    load_dotenv()
    model = os.getenv("AIPLF_MODEL", "").strip()
    workspace = Path(os.getenv("AIPLF_WORKSPACE", "./subjects")).expanduser().resolve()
    return Settings(model=model, workspace=workspace)
