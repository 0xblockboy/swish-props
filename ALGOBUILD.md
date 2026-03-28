This document provides a technical blueprint for an autonomous agent to initialize, maintain, and execute a high-frequency NBA Player Prop Projection System. The architecture prioritizes play-by-play (PBP) granularity for bottom-up originating and uses a Top-Down Ensemble for market benchmarking.

---

## 1. Market Scope
* **Primary:** NBA Player Props (Points, Rebounds, Assists, Threes Made).
* **Secondary:** Correlation-based markets (Same-Game Parlays) and "Combo" props (Points + Rebounds + Assists - PRA).

---

## 2. Data Architecture

### A. Data Retrieval (The "Bottom-Up" Stack)
The agent must interface with the `nba_api` (Python) to extract raw play-by-play data.
* **Source:** `nba_api.stats.endpoints.playbyplayv2`.
* **Key Fields:**
    * `EVENTMSGTYPE`: Identification of shots (1, 2), fouls (6), rebounds (4), and assists (via `PLAYER2_ID`).
    * `PERIOD` & `PCTIMESTRING`: Real-time clock tracking for substitution patterns and rotation modeling.
    * `HOMEDESCRIPTION` / `VISITORDESCRIPTION`: Regex parsing to identify "And-1" opportunities and transition vs. half-court buckets.

### B. Market Data (The "Top-Down" Stack)
* **Source:** The Odds API (via API Key).
* **Benchmark Sportsbooks:** Priority given to "Market Makers" (Pinnacle, BetOnline, Circa) for "No-Vig" fair price calculation.
* **Frequency:** Polling every 60 seconds to detect "Steam" or line movement caused by injury news.

---

## 3. Algorithm & Methodology

The system uses specific statistical models tailored to the distribution of each market:

| Market | Method | Rationale |
| :--- | :--- | :--- |
| **Points** | Bayesian Bivariate CMP | Accounts for correlation between teammates and the "clumpy" nature of scoring. |
| **Rebounds / Assists** | Conway-Maxwell-Poisson (CMP) | Best for "Under-dispersed" data where variance is less than the mean (e.g., role players with fixed roles). |
| **Threes Made** | Logistic Regression + Poisson | Models the probability of an attempt (Logistic) and the count of successes (Poisson). |
| **Correlations (SGP)** | Copula-based Simulation | Models the joint probability of X and Y (e.g., if Player A assists, Player B must score). |

### Missing Player & Usage Correction
When a player is ruled out, the agent must trigger the **Usage Reallocation Protocol**:
* **Identify Vacated Usage:** Calculate the DNP player's 15-game rolling Usage Rate and Minutes Played.
* **On/Off Analysis:** Query `pbpstats` or internal DB for "On/Off" splits to see who benefits most when the star is off the floor.
* **Redistribution:** Reallocate 80% of vacated usage to the remaining 4 starters based on their historical "usage-with-star-off" profiles; 20% to the bench "Next Man Up".

---

## 4. Market Benchmarking (The Ensemble Logic)

The system calculates an **Edge Score** by blending the internal Bottom-Up projection with the Top-Down Market Price.

* **$W_{BU}$ (Bottom-Up Weight):** Higher (0.7) for high-volume players with stable 30-game samples.
* **$W_{TD}$ (Top-Down Weight):** Higher (0.8) in the 30 minutes before tip-off or when sharp market movement is detected.

---

## 5. Implementation Workflow

### Step 1: Initialization & Cleanup
* **Data Cleaning:** Remove "Garbage Time" (final 5 mins if lead > 15 pts) to prevent skewed efficiency stats.
* **Standardization:** Normalize all naming conventions (e.g., "Nic Claxton" vs "Nicolas Claxton").

### Step 2: Running Projections
* **Pace Adjustment:** Adjust raw averages by the Geometric Mean of the Team and Opponent Pace.
* **Defensive Weighting:** Multiply projected stats by the opponent's Defensive Efficiency Rank for that specific stat (e.g., Points allowed to Centers).

---

## 6. Developer Guidelines for Human Readability

* **Naming:** Use `snake_case` for variables and `PascalCase` for classes. Variable names must be descriptive (e.g., `proj_pts_adj_for_pace` instead of `p1`).
* **Structure:**
    * `/data`: Raw JSON/CSV from APIs.
    * `/models`: Mathematical scripts (Poisson, CMP).
    * `/logic`: Usage reallocation and pace adjustment modules.
    * `/main.py`: Central execution loop.
* **Documentation:** Every function must include a docstring explaining the mathematical formula being applied.

---

### Research Resources
* [Understanding Correlation in Player Prop Betting](https://www.youtube.com/watch?v=5KkNL5clhH8)