# Load .env from project root so ENGINE, DATABASE_*, etc. are available
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

from .local import *
