"""
Project Management CLI Tool
============================
Manage users, projects, and tasks from the command line.

Examples:
    python main.py add-user --name "Alex"
    python main.py add-project --user "Alex" --title "CLI Tool"
    python main.py add-task --project "CLI Tool" --title "Implement add-task" --contributor "Alex"
    python main.py list-users
    python main.py list-projects --user "Alex"
    python main.py list-tasks --project "CLI Tool"
    python main.py complete-task --project "CLI Tool" --title "Implement add-task"
"""

import argparse
import sys

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import load_users, save_users

try:
    from rich.console import Console
    from rich.table import Table
    RICH_AVAILABLE = True
    console = Console()
except ImportError:
    RICH_AVAILABLE = False
    console = None


# ---------------------------------------------------------------------------
# Helper / lookup functions
# ---------------------------------------------------------------------------

def find_user(users, name):
    for user in users:
        if user.name.lower() == name.lower():
            return user
    return None


def find_project(users, title):
    """Search across all users for a project with this title.
    Returns (user, project) tuple or (None, None)."""
    for user in users:
        for project in user.projects:
            if project.title.lower() == title.lower():
                return user, project
    return None, None


def print_message(msg, style=None):
    if RICH_AVAILABLE and style:
        console.print(msg, style=style)
    else:
        print(msg)


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

def cmd_add_user(args, users):
    if find_user(users, args.name):
        print_message(f"Error: user '{args.name}' already exists.", "bold red")
        return
    users.append(User(name=args.name))
    save_users(users)
    print_message(f"User '{args.name}' created.", "bold green")


def cmd_list_users(args, users):
    if not users:
        print_message("No users found.", "yellow")
        return

    if RICH_AVAILABLE:
        table = Table(title="Users")
        table.add_column("Name", style="cyan")
        table.add_column("Projects", style="magenta")
        for user in users:
            table.add_row(user.name, str(len(user.projects)))
        console.print(table)
    else:
        for user in users:
            print(f"- {user.name} ({len(user.projects)} project(s))")


def cmd_add_project(args, users):
    user = find_user(users, args.user)
    if not user:
        print_message(f"Error: user '{args.user}' not found.", "bold red")
        return

    _, existing = find_project(users, args.title)
    if existing:
        print_message(f"Error: project '{args.title}' already exists.", "bold red")
        return

    project = Project(title=args.title, owner=user.name)
    user.add_project(project)
    save_users(users)
    print_message(f"Project '{args.title}' added to user '{user.name}'.", "bold green")


def cmd_list_projects(args, users):
    if args.user:
        user = find_user(users, args.user)
        if not user:
            print_message(f"Error: user '{args.user}' not found.", "bold red")
            return
        projects = [(user, p) for p in user.projects]
        title = f"Projects for {user.name}"
    else:
        projects = [(u, p) for u in users for p in u.projects]
        title = "All Projects"

    if not projects:
        print_message("No projects found.", "yellow")
        return

    if RICH_AVAILABLE:
        table = Table(title=title)
        table.add_column("Title", style="cyan")
        table.add_column("Owner", style="magenta")
        table.add_column("Tasks", style="green")
        for owner, project in projects:
            table.add_row(project.title, owner.name, str(len(project.tasks)))
        console.print(table)
    else:
        for owner, project in projects:
            print(f"- {project.title} (owner: {owner.name}, {len(project.tasks)} task(s))")


def cmd_add_task(args, users):
    _, project = find_project(users, args.project)
    if not project:
        print_message(f"Error: project '{args.project}' not found.", "bold red")
        return

    if project.find_task(args.title):
        print_message(f"Error: task '{args.title}' already exists in '{project.title}'.", "bold red")
        return

    contributors = args.contributor if args.contributor else []
    task = Task(title=args.title, contributors=contributors)
    project.add_task(task)
    save_users(users)
    print_message(f"Task '{args.title}' added to project '{project.title}'.", "bold green")


def cmd_list_tasks(args, users):
    _, project = find_project(users, args.project)
    if not project:
        print_message(f"Error: project '{args.project}' not found.", "bold red")
        return

    if not project.tasks:
        print_message("No tasks found for this project.", "yellow")
        return

    if RICH_AVAILABLE:
        table = Table(title=f"Tasks for {project.title}")
        table.add_column("Title", style="cyan")
        table.add_column("Completed", style="green")
        table.add_column("Contributors", style="magenta")
        for task in project.tasks:
            table.add_row(
                task.title,
                "Yes" if task.completed else "No",
                ", ".join(task.contributors) or "-",
            )
        console.print(table)
    else:
        for task in project.tasks:
            status = "✔" if task.completed else "✘"
            contributors = ", ".join(task.contributors) or "-"
            print(f"- [{status}] {task.title} (contributors: {contributors})")


def cmd_complete_task(args, users):
    _, project = find_project(users, args.project)
    if not project:
        print_message(f"Error: project '{args.project}' not found.", "bold red")
        return

    task = project.find_task(args.title)
    if not task:
        print_message(f"Error: task '{args.title}' not found in '{project.title}'.", "bold red")
        return

    task.mark_complete()
    save_users(users)
    print_message(f"Task '{args.title}' marked as complete.", "bold green")


def cmd_add_contributor(args, users):
    _, project = find_project(users, args.project)
    if not project:
        print_message(f"Error: project '{args.project}' not found.", "bold red")
        return

    task = project.find_task(args.task)
    if not task:
        print_message(f"Error: task '{args.task}' not found in '{project.title}'.", "bold red")
        return

    task.add_contributor(args.name)
    save_users(users)
    print_message(f"'{args.name}' added as contributor to task '{task.title}'.", "bold green")


# ---------------------------------------------------------------------------
# Argument parser setup
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="project-cli",
        description="A command-line project management tool for teams.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add-user
    p = subparsers.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True, help="Name of the user")
    p.set_defaults(func=cmd_add_user)

    # list-users
    p = subparsers.add_parser("list-users", help="List all users")
    p.set_defaults(func=cmd_list_users)

    # add-project
    p = subparsers.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True, help="Name of the owning user")
    p.add_argument("--title", required=True, help="Project title")
    p.set_defaults(func=cmd_add_project)

    # list-projects
    p = subparsers.add_parser("list-projects", help="List projects (optionally filter by user)")
    p.add_argument("--user", help="Filter projects by user name")
    p.set_defaults(func=cmd_list_projects)

    # add-task
    p = subparsers.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--title", required=True, help="Task title")
    p.add_argument("--contributor", action="append", help="Contributor name (repeatable)")
    p.set_defaults(func=cmd_add_task)

    # list-tasks
    p = subparsers.add_parser("list-tasks", help="List tasks for a project")
    p.add_argument("--project", required=True, help="Project title")
    p.set_defaults(func=cmd_list_tasks)

    # complete-task
    p = subparsers.add_parser("complete-task", help="Mark a task as complete")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--title", required=True, help="Task title")
    p.set_defaults(func=cmd_complete_task)

    # add-contributor
    p = subparsers.add_parser("add-contributor", help="Add a contributor to a task")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--task", required=True, help="Task title")
    p.add_argument("--name", required=True, help="Contributor name")
    p.set_defaults(func=cmd_add_contributor)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    users = load_users()
    args.func(args, users)


if __name__ == "__main__":
    main(sys.argv[1:])
