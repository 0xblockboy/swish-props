import os
from dotenv import load_dotenv

load_dotenv()

ODDS_API_KEY = os.getenv("ODDS_API_KEY")
DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/projections.db")
EDGE_THRESHOLD = float(os.getenv("EDGE_THRESHOLD", "0.5"))
PACE_FACTOR_RANGE = (
    float(os.getenv("PACE_FACTOR_MIN", "0.9")),
    float(os.getenv("PACE_FACTOR_MAX", "1.1")),
)
DEFENSIVE_EFFICIENCY_RANGE = (
    float(os.getenv("DEFENSIVE_EFFICIENCY_MIN", "0.9")),
    float(os.getenv("DEFENSIVE_EFFICIENCY_MAX", "1.1")),
)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
