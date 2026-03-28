# App Requirements Document (ARD) - NBA Player Prop Projection System

## 1. Table of Contents
- [2. Objective](#2-objective)
- [3. Background](#3-background)
- [4. Requirements](#4-requirements)
- [5. Design & System Architecture](#5-design--system-architecture)
- [6. Technical Implementation](#6-technical-implementation)
- [7. Testing & Debugging](#7-testing--debugging)
- [8. Additional Considerations](#8-additional-considerations)

---

## 2. Objective

**Primary Goal:**  
Build a high-accuracy CLI application that produces daily NBA player prop projections using a hybrid statistical model blending bottom-up play-by-play data with top-down market benchmarking.

**Problem Solved:**  
Provides data-driven, statistically rigorous player prop recommendations that outperform naive averages by accounting for opponent defensive efficiency, pace, missing players, and correlation between teammates—enabling smarter betting decisions.

---

## 3. Background

**Context:**  
Player prop markets are inefficient. Most bettors rely on simple season averages. This app differentiates by:
- Parsing granular play-by-play (PBP) data to build bottom-up projections
- Applying sport-appropriate statistical distributions (CMP for under-dispersed data, Bayesian models for points)
- Dynamically reallocating usage when players are ruled out
- Blending projections with market prices to calculate edge scores

**Target Audience:**  
- Sports bettors seeking quantitative edges
- Developers/researchers interested in sports analytics modeling

---

## 4. Requirements

### Functional Features
| Priority | Feature | Description |
|----------|---------|-------------|
| **P0** | Fetch Today's Games | Retrieve current day's NBA schedule via `nba_api.live.nba.endpoints.scoreboard` |
| **P0** | Play-by-Play Data Extraction | Query `nba_api.stats.endpoints.playbyplayv2` for historical PBP data |
| **P0** | Market Odds Retrieval | Fetch player prop odds via The Odds API |
| **P0** | Bottom-Up Projections | Generate projections for Points, Rebounds, Assists, Threes Made using CMP, Bayesian, and Logistic+Poisson models |
| **P1** | Usage Reallocation | Adjust projections when players are ruled out (DNP) |
| **P1** | Pace & Defensive Adjustments | Apply pace factor and opponent defensive efficiency weighting |
| **P1** | Edge Score Calculation | Blend bottom-up (W_BU) and top-down (W_TD) projections into final projection |
| **P1** | Historical Tracking | Store all projections/results in SQLite for accuracy analysis |
| **P2** | Garbage Time Filtering | Exclude final 5 mins when lead > 15 pts from efficiency calculations |
| **P2** | Output Summary | Display player, stat type, projection, line, edge, and recommendation |

### System Steps
```
User runs app → Fetch today's games → Fetch player props odds from The Odds API
                    ↓
            For each active player:
                    ↓
            Fetch 15-game rolling PBP data → Calculate base projection by stat type
                    ↓
            Apply pace adjustment → Apply opponent defensive efficiency weighting
                    ↓
            Check for DNPs → Reallocate usage if needed
                    ↓
            Fetch market lines → Calculate Edge Score (blend BU + TD)
                    ↓
            Output recommendation (Over/Under/No Bet)
                    ↓
            Store projection to SQLite database
```

---

## 5. Design & System Architecture

### Recommended Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Language** | Python 3.11+ | Best ecosystem for statistical modeling (`scipy`, `numpy`) |
| **NBA Data** | `nba_api` v1.11.4 | Free, official NBA.com API client (MIT licensed) |
| **Betting Odds** | The Odds API | Covers 40+ bookmakers including DraftKings, FanDuel, Pinnacle |
| **Database** | SQLite | Portable, file-based, zero-config for local CLI app |
| **Statistical Models** | `scipy.stats`, `numpy` | CMP distribution (rebound/assists), Binomial (threes), customized Bayesian for points |
| **Async HTTP** | `aiohttp` or `httpx` | Efficient API polling (optional optimization) |
| **Config Management** | `.env` file | Store API keys securely, keep out of version control |

### Directory Structure
```
swish-props/
├── .env                      # API keys (not committed)
├── .gitignore                # Exclude .env, __pycache__, *.db
├── requirements.txt          # Python dependencies
├── pyproject.toml            # Project metadata (optional)
├── APPREQS.md                # This document
├── ALGOBUILD.md              # Algorithm specification
├── main.py                   # CLI entry point
├── config.py                 # Load config from .env
├── data/
│   ├── __init__.py
│   ├── nba_client.py         # nba_api wrapper functions
│   ├── odds_client.py        # The Odds API wrapper functions
│   └── storage.py            # SQLite CRUD operations
├── models/
│   ├── __init__.py
│   ├── distributions.py      # CMP, Bayesian Bivariate, Logistic+Poisson
│   └── projections.py        # Build projection for each stat category
├── logic/
│   ├── __init__.py
│   ├── usage_realloc.py      # Usage reallocation protocol
│   ├── adjustments.py        # Pace & defensive efficiency adjustments
│   └── ensemble.py           # Edge score calculation (W_BU, W_TD)
├── utils/
│   ├── __init__.py
│   ├── garbage_time.py       # Filter garbage time plays
│   └── formatting.py         # CLI output formatting
└── tests/
    ├── __init__.py
    ├── test_models.py
    ├── test_logic.py
    └── test_data.py
```

### UI/Front End
- **CLI-First:** Terminal output using `rich` or `tabulate` for formatted tables
- **Output Structure:**
  ```
  ╔══════════════════════════════════════════════════════════════════╗
  ║ NBA Player Prop Projections - 2026-03-27                        ║
  ╠══════════════════════════════════════════════════════════════════╣
  ║ Player: LeBron James (LAL) vs BOS                                ║
  ║ ─────────────────────────────────────────────────────────────── ║
  ║ Stat       │ Proj │ Line │ Edge  │ Conf │ Rec                  ║
  ║ ───────────┼──────┼──────┼───────┼──────┼────────────────────── ║
  ║ Points     │ 27.3 │ 25.5 │ +1.8  │ High │ OVER (Edge > 1.5)     ║
  ║ Rebounds   │ 7.2  │ 7.5  │ -0.3  │ Med  │ NO BET                ║
  ║ Assists    │ 8.1  │ 7.5  │ +0.6  │ Med  | NO BET                ║
  ║ Threes     │ 2.4  │ 2.5  │ -0.1  │ Low  │ NO BET                ║
  ╚══════════════════════════════════════════════════════════════════╝
  ```

---

## 6. Technical Implementation

### Data Models

#### SQLite Schema
```sql
-- Players table
CREATE TABLE players (
    id INTEGER PRIMARY KEY,
    nba_player_id INTEGER UNIQUE NOT NULL,
    name TEXT NOT NULL,
    team_id INTEGER,
    position TEXT,
    is_active BOOLEAN DEFAULT 1
);

-- Teams table
CREATE TABLE teams (
    id INTEGER PRIMARY KEY,
    nba_team_id INTEGER UNIQUE NOT NULL,
    abbreviation TEXT NOT NULL,
    name TEXT NOT NULL
);

-- Games table
CREATE TABLE games (
    id INTEGER PRIMARY KEY,
    nba_game_id TEXT UNIQUE NOT NULL,
    date TEXT NOT NULL,
    home_team_id INTEGER REFERENCES teams(id),
    away_team_id INTEGER REFERENCES teams(id),
    status TEXT
);

-- Projections table
CREATE TABLE projections (
    id INTEGER PRIMARY KEY,
    player_id INTEGER REFERENCES players(id),
    game_id INTEGER REFERENCES games(id),
    stat_type TEXT NOT NULL,  -- 'points', 'rebounds', 'assists', 'threes'
    projected_value REAL NOT NULL,
    market_line REAL,
    edge_score REAL,
    confidence TEXT,  -- 'High', 'Medium', 'Low'
    recommendation TEXT,  -- 'OVER', 'UNDER', 'NO_BET'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Results table (for accuracy tracking)
CREATE TABLE results (
    id INTEGER PRIMARY KEY,
    projection_id INTEGER REFERENCES projections(id),
    actual_value REAL,
    result TEXT,  -- 'Win', 'Loss', 'Push'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Defensive efficiency ratings (cached)
CREATE TABLE defensive_ratings (
    id INTEGER PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id),
    stat_type TEXT NOT NULL,
    rating REAL NOT NULL,
    season TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### API Layer

#### `nba_client.py`
```python
"""
NBA API Client Wrapper
Responsibilities:
  - Fetch today's games (scoreboard)
  - Fetch play-by-play data (playbyplayv2)
  - Fetch player game logs
  - Static data (players, teams)
"""
from nba_api.stats.endpoints import playbyplayv2
from nba_api.live.nba.endpoints import scoreboard

def get_todays_games():
    """Return list of today's NBA games with team info."""
    board = scoreboard.ScoreBoard()
    return board.get_dict()

def get_play_by_play(game_id: str):
    """Return PBP data for a given game, cleaned of garbage time."""
    pbp = playbyplayv2.PlayByPlayV2(game_id=game_id)
    return pbp.get_data_frame()
```

#### `odds_client.py`
```python
"""
The Odds API Client Wrapper
Responsibilities:
  - Fetch player prop odds for NBA
  - Parse market lines by bookmaker
  - Calculate no-vig fair prices
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

ODDS_API_KEY = os.getenv("ODDS_API_KEY")
BASE_URL = "https://api.the-odds-api.com/v4"

def get_nba_player_props():
    """
    Fetch player prop odds from The Odds API.
    Returns dict of player -> {stat_type: {line: x, over_odds: y, under_odds: z}}
    """
    url = f"{BASE_URL}/sports/basketball_nba/odds/"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "us",
        "markets": "player_points,player_rebounds,player_assists",
        "oddsFormat": "decimal"
    }
    resp = requests.get(url, params=params)
    # Parse and return structured data
    return resp.json()
```

### Statistical Models

#### `models/distributions.py`
```python
"""
Statistical distribution implementations for player props.
"""
import numpy as np
from scipy.stats import poisson, binom
from scipy.special import factorial

def conway_maxwell_poisson_pmf(k, lambda_param, nu_param):
    """
    Conway-Maxwell-Poisson PMF for under-dispersed data.
    Used for rebounds and assists where variance < mean.
    
    PMF: P(X=k) = (lambda^k / (k!)^nu) / Z(lambda, nu)
    where Z is the normalizing constant.
    """
    numerator = (lambda_param ** k) / (factorial(k) ** nu_param)
    # Approximate Z via truncated sum
    Z = sum([(lambda_param ** i) / (factorial(i) ** nu_param) for i in range(50)])
    return numerator / Z

def logistic_poisson_threes(
    avg_three_attempts: float,
    three_pct: float,
    sample_size: int = 15
) -> tuple:
    """
    Logistic regression for probability of attempt + Poisson for count.
    Returns (expected_value, variance)
    """
    # Probability player takes a three in a given possession
    p_attempt = avg_three_attempts * three_pct
    
    # Poisson model for makes (given attempts)
    expected_makes = avg_three_attempts * three_pct
    variance = expected_makes * (1 + expected_makes)  # Overdispersion adjustment
    
    return expected_makes, variance

def bayesian_points_projection(
    recent_games: list,
    pace_factor: float,
    defensive_rating: float
) -> tuple:
    """
    Bayesian Bivariate CMP for points projection.
    Incorporates teammate correlation and pace.
    
    Returns (projected_points, confidence_interval)
    """
    # Implementation would use MCMC or conjugate priors
    # Simplified: weighted recent average with regression to mean
    n_games = len(recent_games)
    weight = pace_factor * (1 - defensive_rating / 100)
    projected = np.mean(recent_games) * weight
    ci = (projected - 3, projected + 3)  # Placeholder CI
    return projected, ci
```

---

## 7. Testing & Debugging

### Critical Test Cases

| Test ID | Scenario | Expected Behavior |
|---------|----------|-------------------|
| **TC-01** | Fetch games for non-game day | Returns empty list, exits gracefully |
| **TC-02** | Player listed as OUT | Usage reallocation protocol triggered for teammates |
| **TC-03** | Missing odds data | Fallback to projection-only mode, flags "No Market Data" |
| **TC-04** | Garbage time filter | Final 5 minutes (lead > 15) excluded from averages |
| **TC-05** | Edge threshold | Lines with < 0.5 edge marked as "NO BET" |

### Testing Tools
| Tool | Purpose |
|------|---------|
| **pytest** | Unit and integration tests |
| **pytest-cov** | Code coverage reporting |
| **hypothesis** | Property-based testing for statistical models |
| **unittest.mock** | Mock API responses for offline testing |

### Test Commands
```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=. tests/

# Run specific test file
pytest tests/test_models.py -v
```

### Evaluation Loop
```
1. Run projection on game day
2. Store projection + market line in SQLite
3. After game, fetch actual player stats
4. Insert actuals into results table
5. Calculate Hit Rate % by stat type, confidence level
6. Generate weekly accuracy report
7. Adjust model parameters if Hit Rate < 55%
```

---

## 8. Additional Considerations

### Privacy & Security
| Item | Implementation |
|------|----------------|
| **API Keys** | Stored in `.env` file, excluded from git via `.gitignore` |
| **Database** | SQLite file in `/data/` directory, excluded from git |
| **Rate Limiting** | Respect `nba_api` rate limits (no official docs, use conservative delays) |
| **The Odds API Quota** | Monitor `x-requests-remaining` header |

### Performance Strategies
| Strategy | Description |
|----------|-------------|
| **Caching** | Cache static player/team data for 24 hours |
| **Batch Requests** | Fetch all player props in single API call |
| **Lazy Loading** | Only fetch PBP for active players, not all games |
| **Indexing** | Index `projections.player_id` and `projections.game_id` |

### Deployment & Maintenance
| Environment | Setup |
|-------------|-------|
| **Local Development** | `python -m venv venv && source venv/bin/activate && pip install -r requirements.txt` |
| **Running** | `python main.py --date today` or `python main.py --date 2026-03-27` |
| **Scheduling** | Can be wrapped in cron job or scheduled task for daily automation |
| **Monitoring** | Check `logs/` for error logs, SQLite for projection history |

### Future Enhancements (Out of Scope for MVP)
- Web UI with Flask/FastAPI
- Real-time line movement alerts
- Same-Game Parlay correlation modeling (Copula)
- Machine learning model for injury impact

---

## Environment Setup

### `.env` File
```bash
# The Odds API Key (get from https://the-odds-api.com)
ODDS_API_KEY=your_api_key_here

# Optional: Custom database path
DATABASE_PATH=./data/projections.db
```

### `.gitignore`
```
.env
__pycache__/
*.pyc
*.db
*.sqlite
logs/
```

### `requirements.txt`
```
nba_api>=1.11.4
requests>=2.28.0
aiohttp>=3.9.0
numpy>=1.24.0
scipy>=1.11.0
python-dotenv>=1.0.0
rich>=13.0.0
pytest>=7.4.0
pytest-cov>=4.1.0
hypothesis>=6.82.0
```

---

## Acceptance Criteria

- [ ] App runs from command line: `python main.py` outputs today's projections
- [ ] Each player displays: name, team, opponent, stat type, projection, line, edge, recommendation
- [ ] Projections are stored in SQLite database
- [ ] Results can be inserted post-game for accuracy tracking
- [ ] At least 3 unit tests pass for core logic
- [ ] API keys are loaded from `.env` and never committed to git
- [ ] Garbage time data is filtered from calculations
- [ ] Missing player handling (DNP) triggers usage reallocation