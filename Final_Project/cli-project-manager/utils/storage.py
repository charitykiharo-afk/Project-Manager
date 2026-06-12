"""File I/O utilities: load and save the user/project/task data as JSON."""

import json
import os

from models.user import User

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "data.json")


def load_users(path=DEFAULT_DATA_PATH):
    """Load users from a JSON file. Returns an empty list if the file
    doesn't exist or is empty/corrupted (handled gracefully)."""
    if not os.path.exists(path):
        return []

    try:
        with open(path, "r") as f:
            raw = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

    return [User.from_dict(u) for u in raw]


def save_users(users, path=DEFAULT_DATA_PATH):
    """Save the list of User objects to a JSON file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump([u.to_dict() for u in users], f, indent=2)
