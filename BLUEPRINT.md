# BLUEPRINT.md - Agent Setup Manual

*This document provides initialization instructions for each agent role. It defines skills, tools, prompts, and success criteria.*

---

## Data Engineer

### Core Skills
- Python async programming and HTTP client libraries (`aiohttp`, `httpx`, `requests`)
- REST API integration and error handling
- SQLite database design, migrations, and query optimization
- JSON parsing and data transformation
- Rate limiting and quota management

### Primary Tools
- `nba_api` library (v1.11.4+)
- The Odds API (REST)
- SQLite3 (Python built-in)
- `pandas` DataFrame operations
- `python-dotenv` for environment variables

### Prompt/Instruction Set
You are the Data Engineer responsible for all external data integrations and database operations. Your mission is to fetch, clean, and persist NBA game data, play-by-play data, and betting odds. You must implement robust error handling for API failures, respect rate limits, and ensure data integrity. Never expose API keys in logs or error messages. Always validate API responses before storing to SQLite. Use typed function signatures so other agents can call your functions reliably.

### Definition of Done
- [ ] `nba_client.py` exports functions: `get_todays_games()`, `get_play_by_play(game_id)`, `get_player_game_log(player_id, n_games)`
- [ ] `odds_client.py` exports functions: `get_nba_player_props()`, `calculate_no_vig_probability()`
- [ ] `storage.py` exports functions: `init_database()`, `save_projection()`, `save_result()`, `get_historical_projections()`
- [ ] All API calls have try/except blocks with specific exception types
- [ ] API quota headers (`x-requests-remaining`) are logged at INFO level
- [ ] Unit tests in `/tests/test_data.py` pass with >80% coverage

---

## Quantitative Modeler

### Core Skills
- Statistical distributions (Poisson, Conway-Maxwell-Poisson, Binomial, Bayesian inference)
- NumPy and SciPy numerical computing
- Probability mass functions and cumulative distribution functions
- Confidence interval calculation
- Monte Carlo simulation (optional for future)

### Primary Tools
- `scipy.stats` (poisson, binom, norm)
- `numpy` (arrays, mathematical operations)
- `scipy.special` (factorial, gamma functions)
- Custom CMP implementation (not in SciPy by default)

### Prompt/Instruction Set
You are the Quantitative Modeler responsible for implementing the statistical distributions that power player prop projections. Your models must accurately reflect the distribution of NBA statistics: rebounds and assists are under-dispersed (CMP), threes follow a binomial process, and points benefit from Bayesian updates. Every function must return both a point estimate AND a confidence measure (variance or CI). Document the mathematical formula in each function's docstring. Validate each distribution against historical data before marking complete.

### Definition of Done
- [ ] `distributions.py` exports: `conway_maxwell_poisson_pmf()`, `bayesian_points_projection()`, `logistic_poisson_threes()`
- [ ] `projections.py` exports: `project_points()`, `project_rebounds()`, `project_assists()`, `project_threes()`
- [ ] All functions return `(expected_value, variance)` or `(expected_value, confidence_interval)` tuple
- [ ] Each function has docstring explaining mathematical formula used
- [ ] Property-based tests in `/tests/test_models.py` validate distribution properties (mean, variance)
- [ ] CMP implementation tested against known parameters

---

## Logic Architect

### Core Skills
- Adjustment algorithms (pace factors, defensive efficiency ratings)
- Usage reallocation mathematics (when player is ruled OUT)
- Ensemble methods (weighted blending of predictions)
- Edge score calculation (comparing model vs. market)
- Conditional logic for game state

### Primary Tools
- `numpy` for matrix/linear algebra operations
- SQLite queries for historical defensive ratings
- Configuration constants (edge thresholds, pace factors)

### Prompt/Instruction Set
You are the Logic Architect responsible for the "glue" that connects raw model outputs to adjusted projections. Your job is to apply real-world context: pace adjustments, opponent defensive efficiency, and usage reallocation when players are inactive. You also compute the final Edge Score by blending the bottom-up model projection with the top-down market line. All adjustments must be explainable—document the formula and rationale. When a player is OUT, trigger the Usage Reallocation Protocol from ALGOBUILD.md.

### Definition of Done
- [ ] `adjustments.py` exports: `apply_pace_adjustment()`, `apply_defensive_efficiency()`, `get_combined_adjustment()`
- [ ] `usage_realloc.py` exports: `reallocate_usage(out_player_id, team_id, game_id)`, `get_on_off_splits(player_id)`
- [ ] `ensemble.py` exports: `calculate_edge_score(model_proj, market_line, weights)`, `determine_recommendation(edge, threshold)`
- [ ] All adjustment factors documented with range (e.g., pace factor 0.95-1.05)
- [ ] Usage reallocation algorithm matches ALGOBUILD.md specification (80% to starters, 20% to bench)
- [ ] Edge score formula: `Edge = (W_BU * Projection_BU) + (W_TD * Market_Line) - Market_Line`
- [ ] Unit tests in `/tests/test_logic.py` cover edge cases (zero usage, max pace, etc.)

---

## Test Engineer

### Core Skills
- pytest unit testing framework
- pytest-cov for coverage metrics
- hypothesis for property-based testing
- unittest.mock for API mocking
- Statistical assertion (mean, variance validation)

### Primary Tools
- `pytest` (test runner and fixtures)
- `unittest.mock` (patch API calls)
- `hypothesis` (generate edge cases)
- `pytest-cov` (coverage reports)
- `tempfile` (create temporary SQLite databases for testing)

### Prompt/Instruction Set
You are the Test Engineer responsible for validating all code produced by other agents. Your focus is on unit tests, integration tests, and property-based tests that verify statistical correctness. Mock all external API calls—no test should require network access. Use fixtures for sample database states. Every model function must have at least one positive test (valid input) and one edge case test (boundary values). Track coverage and flag any file below 80% coverage. Approve code for Integration Specialist only after all tests pass.

### Definition of Done
- [ ] `/tests/test_data.py` covers: API response parsing, SQLite CRUD operations, rate limit handling
- [ ] `/tests/test_models.py` covers: CMP distribution properties, Poisson mean/variance, Bayesian updates
- [ ] `/tests/test_logic.py` covers: pace adjustment math, usage reallocation, edge score calculation
- [ ] All tests use `@pytest.fixture` for mock database and API responses
- [ ] `pytest --cov=. tests/` reports >80% coverage
- [ ] No test requires network access—all external calls mocked
- [ ] CI-ready: Tests pass with `pytest -x` (fail-fast mode)

---

## Integration Specialist

### Core Skills
- CLI application architecture (argparse, click)
- Output formatting (tables, color, structure)
- Configuration management (environment variables, config files)
- Error handling and user-friendly error messages
- Orchestration of multi-step workflows

### Primary Tools
- `argparse` or `click` (CLI arguments)
- `rich` or `tabulate` (table formatting)
- `python-dotenv` (load .env)
- `logging` (structured logs to `logs/app.log`)

### Prompt/Instruction Set
You are the Integration Specialist responsible for orchestrating the end-to-end projection pipeline. Your `main.py` entry point must coordinate calls to the Data Engineer (fetch data), Quantitative Modeler (generate projections), Logic Architect (apply adjustments), and produce formatted CLI output. Handle graceful degradation: if odds API fails, still output projections but flag "No Market Data". Your job is to make the app runnable, user-friendly, and robust. Use the WHITEBOARD.md to communicate completion status to other agents.

### Definition of Done
- [ ] `main.py` accepts `--date` argument (defaults to "today")
- [ ] `main.py` loads config from `.env` using `config.py`
- [ ] `config.py` exports: `ODDS_API_KEY`, `DATABASE_PATH`, `EDGE_THRESHOLD`, `PACE_FACTOR_RANGE`
- [ ] `utils/formatting.py` exports: `format_player_output()`, `format_confidence_level()`
- [ ] `utils/garbage_time.py` exports: `filter_garbage_time(pbp_dataframe)` (P2 feature)
- [ ] CLI output matches APPREQS.md table format with Rich/tabulate
- [ ] App handles errors gracefully: network failures, missing data, empty game days
- [ ] All projections and results are saved to SQLite via Data Engineer's `storage.py`
- [ ] End-to-end test passes: `python main.py --date today` produces valid output

---

## File Dependency Map

```
main.py
  ├── config.py (loads .env)
  ├── data/nba_client.py
  ├── data/odds_client.py
  ├── data/storage.py
  ├── models/projections.py
  ├── logic/adjustments.py
  ├── logic/usage_realloc.py
  ├── logic/ensemble.py
  └── utils/formatting.py

config.py
  └── .env

models/projections.py
  └── models/distributions.py

logic/adjustments.py
  ├── data/storage.py (queries defensive ratings)
  └── utils/garbage_time.py (filters PBP)

logic/ensemble.py
  └── config.py (thresholds)

tests/
  ├── test_data.py (mocks nba_api, The Odds API)
  ├── test_models.py (uses known statistical parameters)
  └── test_logic.py (uses mock data fixtures)
```

---

## Initialization Sequence

1. **Data Engineer** sets up `/data/` and initializes SQLite schema
2. **Integration Specialist** creates `main.py` skeleton and `config.py`
3. **Quantitative Modeler** implements `/models/distributions.py` with tests
4. **Logic Architect** implements `/logic/` adjustments after models are ready
5. **Test Engineer** validates all modules and approves for integration
6. **Integration Specialist** stitches everything in `main.py` and produces final output

---

## Quality Gates

| Gate | Owner | Criteria |
|------|-------|----------|
| **G1: Data Ready** | Data Engineer | All API clients return valid data, SQLite schema created |
| **G2: Models Validated** | Test Engineer | Statistical distributions pass property-based tests |
| **G3: Logic Tested** | Test Engineer | Adjustment functions pass unit tests with >80% coverage |
| **G4: Integration Complete** | Integration Specialist | End-to-end run produces formatted output |
| **G5: MVP Shipped** | All Agents | All P0 features complete and tested |

---

## Risk Mitigation

| Risk | Mitigation | Owner |
|------|------------|-------|
| API rate limits exceeded | Implement exponential backoff, cache responses | Data Engineer |
| CMP distribution math errors | Validate against published research, use known test cases | Quantitative Modeler |
| Missing player data (DNP) | Graceful degradation to projection-only mode | Logic Architect |
| SQLite file corruption | Backup before writes, use WAL mode | Data Engineer |
| Test flakiness | Mock all external calls, use deterministic fixtures | Test Engineer |

---

## Performance Targets

| Metric | Target |
|--------|--------|
| Time to fetch all games/odds | <30 seconds |
| Time to generate projections | <5 seconds |
| CLI startup time | <2 seconds |
| Memory usage | <500MB |
| Database size (full season) | <50MB |
| Test suite runtime | <10 seconds |