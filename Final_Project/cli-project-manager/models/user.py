"""User model: represents a person who owns one or more projects."""


class User:
    def __init__(self, name, projects=None):
        self.name = name
        # one-to-many: a user has many projects (stored as Project objects)
        self.projects = projects if projects is not None else []

    def add_project(self, project):
        self.projects.append(project)

    def to_dict(self):
        return {
            "name": self.name,
            "projects": [p.to_dict() for p in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        from models.project import Project
        projects = [Project.from_dict(p) for p in data.get("projects", [])]
        return cls(name=data["name"], projects=projects)

    def __repr__(self):
        return f"User(name={self.name!r}, projects={len(self.projects)})"
