from pathlib import Path
import os
import shutil
from send2trash import send2trash


def format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    size = float(num_bytes)
    for unit in ("KB", "MB", "GB", "TB"):
        size /= 1024.0
        if size < 1024.0:
            return f"{size:.1f} {unit}"
    return f"{size:.1f} PB"


def list_directory(folder: Path, sort_by: str = "name") -> list[dict]:
    items: list[dict] = []
    with os.scandir(folder) as entries:
        for entry in entries:
            path = Path(entry.path)
            is_dir = entry.is_dir(follow_symlinks=False)
            try:
                stat = entry.stat(follow_symlinks=False)
                size = 0 if is_dir else stat.st_size
                mtime = stat.st_mtime
            except OSError:
                size = 0
                mtime = 0.0

            items.append({
                "name": entry.name,
                "path": path,
                "is_dir": is_dir,
                "ext": "" if is_dir else path.suffix.lower(),
                "size": size,
                "mtime": mtime,
            })

    if sort_by == "ext":
        items.sort(key=lambda x: (not x["is_dir"], x["ext"], x["name"].lower()))
    elif sort_by == "size":
        items.sort(key=lambda x: (not x["is_dir"], -x["size"], x["name"].lower()))
    else:
        items.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))

    return items


def make_folder(parent: Path, folder_name: str) -> Path:
    target = parent / folder_name.strip()
    target.mkdir(parents=False, exist_ok=False)
    return target


def rename_item(target: Path, new_name: str) -> Path:
    destination = target.with_name(new_name.strip())
    return target.rename(destination)


def copy_item(src: Path, dest_dir: Path) -> Path:
    dest = dest_dir / src.name
    if src.is_dir():
        shutil.copytree(src, dest)
    else:
        shutil.copy2(src, dest)
    return dest


def move_item(src: Path, dest_dir: Path) -> Path:
    dest = dest_dir / src.name
    return Path(shutil.move(str(src), str(dest)))


def trash_item(target: Path) -> None:
    send2trash(str(target))


def open_default(target: Path) -> None:
    if os.name == "nt":
        os.startfile(str(target))  # type: ignore[attr-defined]