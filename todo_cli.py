"""
Simple To-Do List CLI app.
Features: add, list, delete, mark done/undone. Persist in tasks.json.
"""

import json
import os
import tempfile
from typing import List, Dict, Optional

TASKS_FILE = "tasks.json"


def load_tasks(path: str = TASKS_FILE) -> List[Dict]:
    """Load tasks from JSON file. Return empty list if file missing or corrupted."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            # If data not list, return empty (avoid crash)
            return []
    except json.JSONDecodeError:
        print("Warning: tasks file is corrupted. Starting with an empty list.")
        return []


def save_tasks(tasks: List[Dict], path: str = TASKS_FILE) -> None:
    """Save tasks atomically (write to temp file then replace)."""
    dirpath = os.path.dirname(os.path.abspath(path)) or "."
    # create a temp file in same dir to allow atomic replace across filesystems
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=dirpath, delete=False) as tf:
        json.dump(tasks, tf, indent=2, ensure_ascii=False)
        tf.flush()
        os.fsync(tf.fileno())
        temp_name = tf.name
    os.replace(temp_name, path)


def next_id(tasks: List[Dict]) -> int:
    """Return next unique id for a new task."""
    if not tasks:
        return 1
    return max(t.get("id", 0) for t in tasks) + 1


def add_task(tasks: List[Dict], title: str) -> Dict:
    """Add a new task and return it."""
    task = {"id": next_id(tasks), "title": title.strip(), "done": False}
    tasks.append(task)
    return task


def list_tasks(tasks: List[Dict]) -> None:
    """Print tasks with 1-based index, done marker, and id."""
    if not tasks:
        print("No tasks — your list is empty.")
        return
    print("\nYour tasks:")
    for i, t in enumerate(tasks, start=1):
        mark = "x" if t.get("done") else " "
        print(f"{i:2}. [{mark}] {t.get('title')} (id:{t.get('id')})")
    print()


def delete_task(tasks: List[Dict], index: int) -> Optional[Dict]:
    """Delete task by 1-based index. Return removed task or None if invalid."""
    if 1 <= index <= len(tasks):
        return tasks.pop(index - 1)
    return None


def toggle_done(tasks: List[Dict], index: int) -> Optional[Dict]:
    """Toggle done/undone for a task by 1-based index. Return task or None."""
    if 1 <= index <= len(tasks):
        tasks[index - 1]["done"] = not tasks[index - 1].get("done", False)
        return tasks[index - 1]
    return None


def prompt_int(prompt: str) -> Optional[int]:
    """Read an integer from input; return None if invalid."""
    val = input(prompt).strip()
    if not val:
        return None
    try:
        return int(val)
    except ValueError:
        return None


def show_menu() -> None:
    print("=== To-Do CLI ===")
    print("(A)dd  (L)ist  (D)elete  (M)ark done/undone  (Q)uit")


def main() -> None:
    tasks = load_tasks()
    while True:
        show_menu()
        choice = input("Choose: ").strip().lower()
        if choice in ("a", "add"):
            title = input("Task title: ").strip()
            if title:
                task = add_task(tasks, title)
                save_tasks(tasks)
                print(f"Added: {task['title']} (id:{task['id']})\n")
            else:
                print("Empty title — not added.\n")

        elif choice in ("l", "list"):
            list_tasks(tasks)

        elif choice in ("d", "delete"):
            if not tasks:
                print("No tasks to delete.\n")
                continue
            list_tasks(tasks)
            idx = prompt_int("Enter task number to delete (blank to cancel): ")
            if idx is None:
                print("Delete cancelled.\n")
                continue
            removed = delete_task(tasks, idx)
            if removed:
                save_tasks(tasks)
                print(f"Deleted: {removed['title']}\n")
            else:
                print("Invalid task number.\n")

        elif choice in ("m", "mark"):
            if not tasks:
                print("No tasks to mark.\n")
                continue
            list_tasks(tasks)
            idx = prompt_int("Enter task number to toggle done (blank to cancel): ")
            if idx is None:
                print("Operation cancelled.\n")
                continue
            t = toggle_done(tasks, idx)
            if t:
                save_tasks(tasks)
                status = "done" if t["done"] else "not done"
                print(f"Task '{t['title']}' marked {status}.\n")
            else:
                print("Invalid task number.\n")

        elif choice in ("q", "quit"):
            print("Goodbye!")
            break

        else:
            print("Unknown option — try A/L/D/M/Q.\n")


if __name__ == "__main__":
    main()