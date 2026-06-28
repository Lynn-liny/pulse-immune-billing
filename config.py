from pathlib import Path
import os


BASE_URL = "https://hackathon.prod.pulsefoundry.ai"
FACILITY_IDS = (101, 102, 103)

MAX_RETRIES = 5
REQUEST_TIMEOUT_SECONDS = 20
CACHE_DIR = Path("cache/responses")
VERIFY_SSL = os.getenv("PULSE_VERIFY_SSL", "1") != "0"

CONFIDENCE_READY_THRESHOLD = 0.80
CONFIDENCE_LLM_THRESHOLD = 0.55

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")
DASHBOARD_DIR = Path("dashboard")
