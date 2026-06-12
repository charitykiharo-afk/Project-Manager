"""Project model: belongs to a user, has many tasks (many-to-many via contributors)."""


class Project:
    def __init__(self, title, owner, tasks=None):
        self.title = title
        self.owner = owner  # name of the User who owns this project
        # one-to-many: a project has many tasks
        self.tasks = tasks if tasks is not None else []

    def add_task(self, task):
        self.tasks.append(task)

    def find_task(self, title):
        for task in self.tasks:
            if task.title.lower() == title.lower():
                return task
        return None

    def to_dict(self):
        return {
            "title": self.title,
            "owner": self.owner,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        from models.task import Task
        tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return cls(title=data["title"], owner=data["owner"], tasks=tasks)

    def __repr__(self):
        return f"Project(title={self.title!r}, owner={self.owner!r}, tasks={len(self.tasks)})"
