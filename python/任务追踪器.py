import sys
import json
import os
from datetime import datetime

TASKS_FILE = "tasks.json"

def load_tasks():
    """从 JSON 文件加载任务。如果文件不存在，返回空列表."""
    if not os.path.exists(TASKS_FILE):
        return []
    try:
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error reading tasks file: {e}", file=sys.stderr)
        sys.exit(1)

def save_tasks(tasks):
    """将任务保存到 JSON 文件."""
    try:
        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Error writing tasks file: {e}", file=sys.stderr)
        sys.exit(1)

def generate_id(tasks):
    """根据现有任务生成一个新的唯一ID."""
    if not tasks:
        return 1
    return max(task.get('id', 0) for task in tasks) + 1

def now_iso():
    """以ISO格式返回当前日期和时间."""
    return datetime.now().isoformat()

def add_task(description):
    """添加一个带有描述的新任务."""
    if not description:
        print("Error: Description cannot be empty.", file=sys.stderr)
        sys.exit(1)
    tasks = load_tasks()
    new_task = {
        "id": generate_id(tasks),
        "description": description,
        "status": "todo",
        "createdAt": now_iso(),
        "updatedAt": now_iso()
    }
    tasks.append(new_task)
    save_tasks(tasks)
    print(f"Task added successfully (ID: {new_task['id']})")

def update_task(task_id, new_description):
    """更新现有任务的描述."""
    if not new_description:
        print("Error: Description cannot be empty.", file=sys.stderr)
        sys.exit(1)
    tasks = load_tasks()
    for task in tasks:
        if task['id'] == task_id:
            task['description'] = new_description
            task['updatedAt'] = now_iso()
            save_tasks(tasks)
            print(f"Task {task_id} updated successfully.")
            return
    print(f"Error: Task with ID {task_id} not found.", file=sys.stderr)
    sys.exit(1)

def delete_task(task_id):
    """通过ID删除任务."""
    tasks = load_tasks()
    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            del tasks[i]
            save_tasks(tasks)
            print(f"Task {task_id} deleted successfully.")
            return
    print(f"Error: Task with ID {task_id} not found.", file=sys.stderr)
    sys.exit(1)

def mark_task(task_id, status):
    """给任务标记一个新状态（进行中或已完成）."""
    valid_statuses = {'in-progress', 'done'}
    if status not in valid_statuses:
        print(f"Error: Invalid status '{status}'. Use 'in-progress' or 'done'.", file=sys.stderr)
        sys.exit(1)
    tasks = load_tasks()
    for task in tasks:
        if task['id'] == task_id:
            task['status'] = status
            task['updatedAt'] = now_iso()
            save_tasks(tasks)
            print(f"Task {task_id} marked as {status}.")
            return
    print(f"Error: Task with ID {task_id} not found.", file=sys.stderr)
    sys.exit(1)

def list_tasks(status_filter=None):
    """列出任务。如果给了 status_filter，就按那个状态筛选."""
    tasks = load_tasks()
    if status_filter:
        tasks = [t for t in tasks if t.get('status') == status_filter]
    if not tasks:
        print("No tasks found.")
        return
    # Print header
    print(f"{'ID':<4} {'Status':<12} {'Description'}")
    print("-" * 50)
    for task in tasks:
        print(f"{task['id']:<4} {task['status']:<12} {task['description']}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python task_cli.py <command> [arguments]")
        print("Commands: add, update, delete, mark-in-progress, mark-done, list")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "add":
        if len(sys.argv) < 3:
            print("Error: Missing description. Usage: task-cli add \"description\"", file=sys.stderr)
            sys.exit(1)
        description = sys.argv[2]
        add_task(description)

    elif command == "update":
        if len(sys.argv) < 4:
            print("Error: Missing arguments. Usage: task-cli update <id> \"new description\"", file=sys.stderr)
            sys.exit(1)
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error: Task ID must be an integer.", file=sys.stderr)
            sys.exit(1)
        new_description = sys.argv[3]
        update_task(task_id, new_description)

    elif command == "delete":
        if len(sys.argv) < 3:
            print("Error: Missing task ID. Usage: task-cli delete <id>", file=sys.stderr)
            sys.exit(1)
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error: Task ID must be an integer.", file=sys.stderr)
            sys.exit(1)
        delete_task(task_id)

    elif command == "mark-in-progress":
        if len(sys.argv) < 3:
            print("Error: Missing task ID. Usage: task-cli mark-in-progress <id>", file=sys.stderr)
            sys.exit(1)
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error: Task ID must be an integer.", file=sys.stderr)
            sys.exit(1)
        mark_task(task_id, "in-progress")

    elif command == "mark-done":
        if len(sys.argv) < 3:
            print("Error: Missing task ID. Usage: task-cli mark-done <id>", file=sys.stderr)
            sys.exit(1)
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error: Task ID must be an integer.", file=sys.stderr)
            sys.exit(1)
        mark_task(task_id, "done")

    elif command == "list":
        if len(sys.argv) >= 3:
            status = sys.argv[2].lower()
            if status not in ("done", "todo", "in-progress"):
                print("Error: Invalid status. Use 'done', 'todo', or 'in-progress'.", file=sys.stderr)
                sys.exit(1)
            list_tasks(status)
        else:
            list_tasks()

    else:
        print(f"Error: Unknown command '{command}'.", file=sys.stderr)
        print("Available commands: add, update, delete, mark-in-progress, mark-done, list", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
