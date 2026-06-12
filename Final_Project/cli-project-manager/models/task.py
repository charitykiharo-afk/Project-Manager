"""Task model: belongs to a project, can have multiple contributors (many-to-many)."""

from datetime import datetime


class Task:
    def __init__(self, title, contributors=None, completed=False, created_at=None):
        self.title = title
        # many-to-many: a task can be worked on by multiple contributors (user names)
        self.contributors = contributors if contributors is not None else []
        self.completed = completed
        self.created_at = created_at or datetime.now().isoformat(timespec="seconds")

    def mark_complete(self):
        self.completed = True

    def add_contributor(self, name):
        if name not in self.contributors:
            self.contributors.append(name)

    def to_dict(self):
        return {
            "title": self.title,
            "contributors": self.contributors,
            "completed": self.completed,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            contributors=data.get("contributors", []),
            completed=data.get("completed", False),
            created_at=data.get("created_at"),
        )

    def __repr__(self):
        status = "✔" if self.completed else "✘"
        return f"Task({self.title!r}, done={status}, contributors={self.contributors})"
