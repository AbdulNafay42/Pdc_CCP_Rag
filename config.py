"""All settings in one place. Change these during tuning and record the results."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

TOPIC = "Parallel and Distributed Computing"
DATA_DIR = ROOT / "data"
DB_DIR = ROOT / "chroma_db"
COLLECTION = "course_material"

# all-MiniLM-L6-v2 ignores text past 256 tokens (about 180 words), so keep chunks below that.
EMBED_MODEL = "all-MiniLM-L6-v2"
CHUNK_WORDS = 160
CHUNK_OVERLAP = 30

TOP_K = 8
# Cosine distance: 0 is identical. Chunks further than this count as off-topic.
MAX_DISTANCE = 0.75

LLM_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
TEMPERATURE = 0.1
