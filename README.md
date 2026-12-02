# Tournament Lab

Tournament Lab is a local command-line tournament manager for running a small single round-robin esports league. It lets you register teams, generate fixtures, record or simulate match results, view standings, determine a champion, and persist tournament data to a local JSON file.

This project is a Python standard-library CLI application. It is not a web application and does not use a database service.

## Features

- **Team registration**: Register 4 to 8 teams for a tournament.
  - Team names must be strings, cannot be empty or whitespace-only, and are trimmed before registration.
  - Duplicate team names are rejected case-insensitively.
  - Registration is blocked if teams are already registered or if fixtures have already been generated.
- **Single round-robin fixture generation**: Generates one match for every unique team pairing.
  - For `n` teams, the schedule contains `n * (n - 1) / 2` fixtures.
  - Fixtures are created with sequential IDs starting at 1 and begin with `pending` status.
- **Match result recording**: Record results for pending fixtures by fixture ID.
  - Scores must be integers; booleans are rejected.
  - Negative scores are rejected.
  - Fixtures that have already been played cannot be recorded again through the normal result-entry flow.
- **Standings calculation**: Displays a standings table based on completed fixtures.
  - Tracks played, wins, draws, losses, goals for, goals against, goal difference, and points.
  - Points: win = 3, draw = 1, loss = 0.
  - Display order: points descending, goal difference descending, goals for descending, then team name as a case-insensitive final display tie-breaker.
- **Deterministic match simulation**: Simulate a pending fixture with an integer seed.
  - Uses Python's `random.Random(seed)` for reproducible results.
  - Generated scores are integers in the 0-5 range.
  - Simulation records the result through the same result-validation path used for manual entry.
- **Champion determination**: Reports a champion only when all fixtures have been played and the top ranking keys are not tied.
  - Champion comparison uses points, goal difference, and goals scored.
  - The team-name display tie-breaker used in standings does not determine the champion.
  - If fixtures remain, the tournament is reported as in progress.
  - If the top teams are tied on points, goal difference, and goals scored, the tournament is reported as ending in a tie.
- **JSON persistence**: Tournament state is loaded on startup and saved after mutating CLI actions.
  - Saved data is validated before writing and after loading.

## Technology Used

- **Python**: Standard library only (`json`, `pathlib`, `random`, `unittest`, and other built-in modules)
- **Storage**: Local JSON file
- **Interface**: Command-line menu

No third-party packages are required.

## Prerequisites

- Python 3 installed.
- The test suite was verified in this repository using **Python 3.12.3**. This is the verified test environment, not a formally declared minimum supported Python version.

## Setup and Run

1. Clone the repository and change into the project directory:

   ```bash
   git clone <repository-url>
   cd tournament-lab
   ```

2. Run the application from the repository root:

   ```bash
   python main.py
   ```

The CLI loads existing tournament data from `data/tournament.json` on startup when that file is present and valid.

## Test Instructions

Run the full unit test suite from the repository root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

In the current working tree for this repository, with the existing unstaged CLI test changes present, this command was verified to discover and pass **74 tests**. This is a current working-tree test result, not necessarily the committed GitHub test count.

## Example Application Workflow

The CLI menu labels and option numbers below match the current `show_menu()` implementation in `tournament/cli.py`.

1. Start the app: `python main.py`
2. Select **1. Register teams** and enter a team count between 4 and 8.
3. Enter team names when prompted.
4. Select **2. Generate fixtures** to create the round-robin schedule.
5. Select **3. List fixtures** to view pending or played fixtures.
6. Select **4. Record match result** to enter scores for a fixture, or **6. Simulate a match** to generate a reproducible seeded result.
7. Select **5. View standings** to see the current table.
8. Select **7. Show champion** after all fixtures are completed.
9. Select **8. Start a new tournament** if you want to reset the current tournament after confirmation.
10. Select **9. Save tournament** to save explicitly, or **10. Exit** to save and quit.

## Project Structure

```text
.
├── README.md
├── main.py                     # Application entry point
├── data/
│   ├── tournament.json         # Default tournament data file used by the app
│   └── tournament_backup.json  # Committed repository data file; not an app-managed runtime backup
├── docs/
│   ├── ai-learning-log.md      # Placeholder documentation file
│   └── design-decisions.md     # Placeholder documentation file
├── tests/
│   ├── __init__.py
│   ├── test_champion.py
│   ├── test_cli.py
│   ├── test_fixtures.py
│   ├── test_results.py
│   ├── test_simulation.py
│   ├── test_standings.py
│   ├── test_storage.py
│   └── test_teams.py
└── tournament/
    ├── __init__.py
    ├── champion.py             # Champion/tie determination
    ├── cli.py                  # CLI menu and user interaction
    ├── fixtures.py             # Round-robin fixture generation
    ├── results.py              # Result validation and recording
    ├── simulation.py           # Deterministic seeded match simulation
    ├── standings.py            # Standings calculation and sorting
    ├── storage.py              # JSON load/save and data validation
    └── teams.py                # Team registration and validation
```

## Data Persistence

Tournament Lab stores tournament state as JSON.

- **Default file:** `data/tournament.json`
- **Format:** A JSON object with `teams` and `fixtures` keys.
- **Load behavior:** On startup, the CLI attempts to load and validate the saved tournament. If the file does not exist, it starts with an empty tournament. Invalid JSON, invalid text encoding, or invalid tournament data causes a load error to be reported.
- **Save behavior:** The app validates data before saving and writes formatted JSON. Mutating actions such as registering teams, generating fixtures, recording results, simulating matches, and starting a new tournament save the current state. The menu also supports explicit save and saves on exit.
- **Validation:** `StorageManager` checks structure, team count and names, fixture completeness, fixture IDs, team pairings, status/score consistency, and sequential fixture IDs.

`data/tournament_backup.json` is a committed repository file. It is not referenced by the application code as an automatically managed runtime backup, so it should be treated as repository data rather than a runtime backup feature.

## Current Limitations and Possible Improvements

### Current limitations

- **Local CLI only**: No graphical interface, web interface, API, or remote access.
- **JSON file persistence only**: No database, migrations, or multi-user concurrency handling.
- **Single tournament format**: Supports single round-robin fixtures only.
- **Simple champion rule**: If top teams are tied on points, goal difference, and goals scored, the result is reported as a tie rather than applying additional tiebreakers.
- **Minimal documentation files**: `docs/ai-learning-log.md` and `docs/design-decisions.md` are currently placeholders.
- **No packaging/CI metadata**: The repository does not currently include packaging configuration or automated CI workflow files.

### Possible improvements

- Add broader CLI test coverage for additional menu flows and edge cases.
- Add packaging metadata (for example, `pyproject.toml`) and a CI workflow for automated test runs.
- Support additional tournament formats or configurable tiebreaker rules.
- Improve data-file management, such as a configurable storage path or explicit backup/restore commands.
- Expand user-facing documentation and architecture/design notes.
