from pathlib import Path
from langchain.tools import tool

WORKSPACE = Path(__file__).resolve().parent.parent / "workspace"


def safe_path(file_path: str) -> Path:
    root = WORKSPACE.resolve()
    target = (root / file_path).resolve()

    if not target.is_relative_to(root):
        raise ValueError("Access outside workspace is not allowed.")

    return target


@tool
def list_project_files(directory: str = ".") -> str:
    """List files and directories inside the selected project workspace."""

    path = safe_path(directory)

    if not path.is_dir():
        return "Directory does not exist."

    items = []

    for item in path.iterdir():
        items.append(
            f"{'[DIR]' if item.is_dir() else '[FILE]'} {item.name}"
        )

    return "\n".join(items) or "Directory is empty."


@tool
def read_project_file(file_path: str) -> str:
    """Read the contents of a source code or configuration file."""

    path = safe_path(file_path)

    if not path.is_file():
        return "File does not exist."

    if path.stat().st_size > 200_000:
        return "File is too large to read."

    return path.read_text(encoding="utf-8", errors="replace")


@tool
def search_project_files(search_term: str) -> str:
    """Search for a text string inside project files."""

    results = []

    for path in WORKSPACE.rglob("*"):
        if not path.is_file():
            continue

        if any(part.startswith(".") or part in {
            "node_modules", "venv", "bin", "obj", "__pycache__"
        } for part in path.relative_to(WORKSPACE).parts):
            continue

        try:
            if path.stat().st_size > 200_000:
                continue

            content = path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            for line_number, line in enumerate(content.splitlines(), 1):
                if search_term.lower() in line.lower():
                    relative = path.relative_to(WORKSPACE)
                    results.append(f"{relative}:{line_number}: {line.strip()}")

        except OSError:
            continue

    return "\n".join(results[:100]) or "No matches found."