import sys
import os
from pathlib import Path

def peek_file(filepath, lines=50):
    """Reads the first N lines of a file to provide a low-token preview."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = ""
            for _ in range(lines):
                line = f.readline()
                if not line:
                    break
                content += line
        return content
    except Exception as e:
        return f"Error reading file: {e}"

def format_for_agent(filepath):
    """Wraps file content in the standardized XML tags for the agent."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"<context>\nFILE: {filepath}\n---\n{content}\n---\n</context>"
    except Exception as e:
        return f"Error: {e}"

def list_files(target_dir):
    """Lists files in a directory for quick discovery."""
    path = Path(target_dir)
    if not path.exists():
        print(f"Error: {target_dir} does not exist.")
        return
    for p in path.rglob('*'):
        if p.is_file():
            size = p.stat().st_size
            print(f"{p.relative_to(Path.cwd())} ({size} bytes)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fetch_context.py [peek|format|list] [target]")
        sys.exit(1)

    command = sys.argv[1]
    
    if command == "list":
        target = sys.argv[2] if len(sys.argv) > 2 else "."
        list_files(target)
    elif len(sys.argv) < 3:
        print("Error: Missing target argument.")
        sys.exit(1)
    else:
        target = sys.argv[2]
        if command == "peek":
            print(peek_file(target))
        elif command == "format":
            print(format_for_agent(target))
        else:
            print(f"Unknown command: {command}")