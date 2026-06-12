"""Unit tests for the project management CLI tool.
Run with: pytest
"""

import os
import sys
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import load_users, save_users
import main as cli


def test_task_to_dict_and_back():
    task = Task(title="Write docs", contributors=["Alex"])
    data = task.to_dict()
    restored = Task.from_dict(data)
    assert restored.title == task.title
    assert restored.contributors == task.contributors
    assert restored.completed is False


def test_task_mark_complete():
    task = Task(title="Fix bug")
    assert task.completed is False
    task.mark_complete()
    assert task.completed is True


def test_project_add_and_find_task():
    project = Project(title="CLI Tool", owner="Alex")
    project.add_task(Task(title="Implement add-task"))
    found = project.find_task("implement add-task")  # case-insensitive
    assert found is not None
    assert found.title == "Implement add-task"


def test_user_add_project_and_serialization():
    user = User(name="Alex")
    project = Project(title="CLI Tool", owner="Alex")
    project.add_task(Task(title="Setup repo", contributors=["Alex"]))
    user.add_project(project)

    data = user.to_dict()
    restored = User.from_dict(data)

    assert restored.name == "Alex"
    assert len(restored.projects) == 1
    assert restored.projects[0].title == "CLI Tool"
    assert restored.projects[0].tasks[0].title == "Setup repo"


def test_save_and_load_users_roundtrip():
    user = User(name="Sam")
    project = Project(title="Website", owner="Sam")
    project.add_task(Task(title="Design homepage"))
    user.add_project(project)

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "data.json")
        save_users([user], path=path)

        assert os.path.exists(path)
        with open(path) as f:
            raw = json.load(f)
        assert raw[0]["name"] == "Sam"

        loaded = load_users(path=path)
        assert len(loaded) == 1
        assert loaded[0].name == "Sam"
        assert loaded[0].projects[0].title == "Website"


def test_load_users_missing_file_returns_empty_list():
    loaded = load_users(path="/tmp/does_not_exist_12345.json")
    assert loaded == []


def test_find_user_and_find_project_helpers():
    user = User(name="Jordan")
    project = Project(title="Mobile App", owner="Jordan")
    user.add_project(project)
    users = [user]

    assert cli.find_user(users, "jordan") is user
    found_user, found_project = cli.find_project(users, "mobile app")
    assert found_user is user
    assert found_project is project

    assert cli.find_user(users, "nobody") is None
    none_user, none_project = cli.find_project(users, "nothing")
    assert none_user is None and none_project is None
