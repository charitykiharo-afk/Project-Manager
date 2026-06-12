# Project Management CLI Tool

A command-line interface (CLI) for managing a multi-user project tracker.
Admins can create users, assign projects to users, add tasks to projects,
mark tasks complete, and persist everything to a local JSON file.

## Features

- **Users → Projects → Tasks** relationships (one-to-many, with many-to-many
  contributors on tasks).
- Persistent storage via JSON (`data/data.json`).
- Built with `argparse` subcommands for a clean, discoverable CLI.
- Pretty terminal output via [`rich`](https://github.com/Textualize/rich)
  (falls back to plain text if `rich` isn't installed).

## Project Structure

```
cli-project-manager/
├── main.py              # CLI entry point (argparse subcommands)
├── models/
│   ├── user.py          # User class
│   ├── project.py       # Project class
│   └── task.py          # Task class
├── utils/
│   └── storage.py        # JSON load/save helpers
├── data/
│   └── data.json         # Persisted data (auto-created/updated)
├── tests/
│   └── test_cli.py        # pytest unit tests
├── requirements.txt
└── README.md
```

## Setup

```bash
git clone <your-repo-url>
cd cli-project-manager
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

### Users

```bash
python main.py add-user --name "Alex"
python main.py list-users
```

### Projects

```bash
python main.py add-project --user "Alex" --title "CLI Tool"
python main.py list-projects                # all projects
python main.py list-projects --user "Alex"  # only Alex's projects
```

### Tasks

```bash
python main.py add-task --project "CLI Tool" --title "Implement add-task" --contributor "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py complete-task --project "CLI Tool" --title "Implement add-task"
python main.py add-contributor --project "CLI Tool" --task "Implement add-task" --name "Sam"
```

### Help

Every command supports `-h` / `--help`:

```bash
python main.py --help
python main.py add-task --help
```

## Running Tests

```bash
pytest
```

## Data Persistence

All data is stored in `data/data.json` as a list of users, each containing
nested projects, each containing nested tasks. The file is created
automatically on first write and updated after every command that modifies
state.

## Notes

- Names are matched case-insensitively for lookups (e.g. `--user "alex"`
  will match a user created as `"Alex"`).
- A task can have multiple contributors; use `add-contributor` to add more
  people to an existing task.
