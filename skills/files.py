import os

MAX_READ_CHARS = 4000


def read_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        if len(content) > MAX_READ_CHARS:
            content = content[:MAX_READ_CHARS] + "\n... (file truncated)"
        return content
    except UnicodeDecodeError:
        return "File is not text or not UTF-8."
    except Exception as e:
        return f"Could not read file: {e}"


def write_file(path: str, content: str) -> str:
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Wrote {os.path.abspath(path)} ({len(content)} characters)."
    except Exception as e:
        return f"Could not write file: {e}"


def list_directory(path: str = ".") -> str:
    try:
        items = sorted(os.listdir(path))
        if not items:
            return f"{path} is empty."
        lines = []
        for item in items[:60]:
            full = os.path.join(path, item)
            tag = "/" if os.path.isdir(full) else ""
            lines.append(item + tag)
        result = "\n".join(lines)
        if len(items) > 60:
            result += f"\n... and {len(items) - 60} more items"
        return result
    except Exception as e:
        return f"Could not list directory: {e}"
