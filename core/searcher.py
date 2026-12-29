from pathlib import Path
import os
import threading
from typing import Callable


def search_in_background(
    root: Path,
    query: str,
    on_done: Callable[[list[dict]], None],
) -> threading.Thread:
    query_lower = query.strip().lower()

    def worker() -> None:
        matches: list[dict] = []
        for dirpath, dirnames, filenames in os.walk(root):
            # Skip noisy virtual env / git folders to stay fast
            dirnames[:] = [d for d in dirnames if d not in {".git", ".venv", "__pycache__"}]
            for fname in filenames:
                if query_lower in fname.lower():
                    full = Path(dirpath) / fname
                    try:
                        size = full.stat().st_size
                    except OSError:
                        size = 0
                    matches.append({
                        "name": str(full.relative_to(root)),
                        "path": full,
                        "is_dir": False,
                        "ext": full.suffix.lower(),
                        "size": size,
                        "mtime": 0.0,
                    })
        on_done(matches)

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return thread