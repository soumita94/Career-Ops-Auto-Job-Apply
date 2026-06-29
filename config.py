"""
config.py — Central configuration. Loads .env and exposes all constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── API Keys ──────────────────────────────────────────────────────────────────
BROWSER_USE_API_KEY: str = os.getenv("BROWSER_USE_API_KEY", "")
ANTHROPIC_API_KEY:   str = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY:      str = os.getenv("OPENAI_API_KEY", "")

# ── Path Constants ────────────────────────────────────────────────────────────
BASE_DIR: Path = Path(__file__).parent.resolve()

RAG_DIR:          Path = BASE_DIR / "rag"
DOCUMENTS_DIR:    Path = RAG_DIR / "documents"
USER_DATA_MD:     Path = RAG_DIR / "user_data.md"
CHROMA_STORE_DIR: Path = RAG_DIR / "chroma_store"

JOB_DB_PATH: Path = BASE_DIR / "database" / "career_ops.db"

# ── RAG Settings ──────────────────────────────────────────────────────────────
CHROMA_COLLECTION_NAME: str = "user_profile"
EMBEDDING_MODEL:        str = "openai/text-embedding-3-small"
RAG_TOP_K:              int = 3

# ── Queue / Job Status ────────────────────────────────────────────────────────
STATUS_PENDING: int =  0
STATUS_APPLIED: int =  1
STATUS_FAILED:  int = -1

# ── Browser Use v3 Settings ───────────────────────────────────────────────────
BROWSER_USE_API_URL:       str   = "https://api.browser-use.com/api/v3"
BROWSER_USE_POLL_INTERVAL: float = 5.0     # seconds between status polls
BROWSER_USE_TASK_TIMEOUT:  float = 600.0   # 10 min max per task

# ── Resume Storage — choose ONE provider ─────────────────────────────────────
#
#  Set exactly ONE of these to True in your .env:
#    RESUME_USE_GDRIVE=true    → uses Google Drive public link
#    RESUME_USE_S3=true        → uses AWS S3 public URL
#
#  Only one can be active. If both are True, Google Drive takes priority.
#  If neither is True, resume upload will be skipped (old behaviour).

RESUME_USE_GDRIVE: bool = os.getenv("RESUME_USE_GDRIVE", "false").lower() == "true"
RESUME_USE_S3:     bool = os.getenv("RESUME_USE_S3",     "false").lower() == "true"

# Google Drive — direct download URL
# How to get it:
#   1. Upload your PDF to Google Drive
#   2. Right-click → Share → "Anyone with the link" → Copy
#   3. Your share link looks like:
#        https://drive.google.com/file/d/FILE_ID/view?usp=sharing
#   4. Convert it to a direct download link:
#        https://drive.google.com/uc?export=download&id=FILE_ID
#   5. Paste that converted URL below in your .env as GDRIVE_RESUME_URL
GDRIVE_RESUME_URL: str = os.getenv("GDRIVE_RESUME_URL", "")

# AWS S3 — public object URL
# How to get it:
#   1. Go to AWS S3 Console → your bucket
#   2. Upload your PDF, set Object ACL to "Public Read"
#      (or use a bucket policy that allows s3:GetObject for *)
#   3. Click the uploaded file → copy "Object URL"
#      It looks like: https://your-bucket.s3.amazonaws.com/Soumita_Google.pdf
#   4. Paste that URL below in your .env as S3_RESUME_URL
S3_RESUME_URL: str = os.getenv("S3_RESUME_URL", "")


def get_resume_url() -> str:
    """
    Returns the active resume download URL based on which provider is enabled.

    Priority: Google Drive > S3 > None

    Rules:
      - If RESUME_USE_GDRIVE=true  → returns GDRIVE_RESUME_URL
      - If RESUME_USE_S3=true      → returns S3_RESUME_URL
      - If both are True           → Google Drive wins (logged as warning)
      - If neither is True         → returns "" (resume upload will be skipped)
    """
    if RESUME_USE_GDRIVE and RESUME_USE_S3:
        import logging
        logging.getLogger(__name__).warning(
            "Both RESUME_USE_GDRIVE and RESUME_USE_S3 are True. "
            "Google Drive takes priority. Set the other to false."
        )

    if RESUME_USE_GDRIVE:
        return GDRIVE_RESUME_URL

    if RESUME_USE_S3:
        return S3_RESUME_URL

    return ""


def get_resume_provider_name() -> str:
    """Returns a human-readable name of the active resume provider."""
    if RESUME_USE_GDRIVE:
        return "Google Drive"
    if RESUME_USE_S3:
        return "AWS S3"
    return "None (resume upload will be skipped)"


# ── Validation ────────────────────────────────────────────────────────────────
def validate_config() -> None:
    """Raise on missing required keys at startup."""
    missing = []

    if not BROWSER_USE_API_KEY:
        missing.append("BROWSER_USE_API_KEY")
    if not OPENAI_API_KEY:
        missing.append("OPENAI_API_KEY")

    # Validate resume URL is set if a provider is enabled
    if RESUME_USE_GDRIVE and not GDRIVE_RESUME_URL:
        missing.append("GDRIVE_RESUME_URL (you set RESUME_USE_GDRIVE=true but left the URL empty)")
    if RESUME_USE_S3 and not S3_RESUME_URL:
        missing.append("S3_RESUME_URL (you set RESUME_USE_S3=true but left the URL empty)")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables:\n"
            + "\n".join(f"  • {m}" for m in missing)
            + "\nCopy .env.example → .env and fill in the values."
        )
