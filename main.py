from pathlib import Path
import customtkinter as ctk
from tkinter import simpledialog, messagebox

from core.fs_ops import (
    list_directory,
    make_folder,
    rename_item,
    trash_item,
    open_default,
    format_size,
)
from core.searcher import search_in_background
from ui.preview import CodePreviewPane
from ui.theme import (
    BG_DARK,
    PANEL_DARK,
    ROW_HOVER,
    PY_BLUE,
    PY_BLUE_HOVER,
    PY_YELLOW,
    TEXT_MAIN,
    TEXT_MUTED,
    JSON_BLUE,
    DANGER_BG,
    DANGER_HOVER,
    MONO_FONT,
    MONO_BOLD,
)

PREVIEW_EXTS = {".py", ".json", ".txt", ".md", ".csv", ".ini", ".toml", ".yaml", ".yml", ".js", ".html", ".css"}


class PyFilesApp(ctk.CTk):
    def __init__(self, start_dir: Path | None = None) -> None:
        super().__init__()
        self.title("PyFiles")
        self.geometry("1120x680")
        self.configure(fg_color=BG_DARK)
        ctk.set_appearance_mode("dark")

        self.current_dir = (start_dir or Path("D:\\")).resolve()
        if not self.current_dir.exists():
            self.current_dir = Path.home().resolve()

        self.sort_mode = "name"
        self.status_text = "Ready"

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        # Top terminal path bar
        top_bar = ctk.CTkFrame(self, fg_color=PANEL_DARK, corner_radius=8)
        top_bar.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkButton(
            top_bar,
            text=".. (up)",
            width=82,
            fg_color=PY_BLUE,
            hover_color=PY_BLUE_HOVER,
            font=MONO_BOLD,
            command=self.go_up,
        ).pack(side="left", padx=8, pady=8)

        self.path_label = ctk.CTkLabel(
            top_bar,
            text="",
            font=MONO_BOLD,
            text_color=PY_YELLOW,
            anchor="w",
        )
        self.path_label.pack(side="left", fill="x", expand=True, padx=8)

        # Action toolbar
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=6)

        ctk.CTkButton(
            actions,
            text="mkdir()",
            width=100,
            fg_color=PY_BLUE,
            hover_color=PY_BLUE_HOVER,
            font=MONO_FONT,
            command=self.action_mkdir,
        ).pack(side="left", padx=(0, 8))

        self.sort_btn = ctk.CTkButton(
            actions,
            text="sort_files(name)",
            width=165,
            fg_color=PANEL_DARK,
            border_width=1,
            border_color=PY_BLUE,
            hover_color=ROW_HOVER,
            font=MONO_FONT,
            command=self.action_sort,
        )
        self.sort_btn.pack(side="left", padx=(0, 8))

        self.search_entry = ctk.CTkEntry(
            actions,
            placeholder_text="Search filename...",
            width=260,
            font=MONO_FONT,
        )
        self.search_entry.pack(side="left", padx=(8, 6))
        self.search_entry.bind("<Return>", lambda _e: self.action_find())

        ctk.CTkButton(
            actions,
            text="find()",
            width=90,
            fg_color=PY_BLUE,
            hover_color=PY_BLUE_HOVER,
            font=MONO_FONT,
            command=self.action_find,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="refresh()",
            width=100,
            fg_color=PANEL_DARK,
            border_width=1,
            border_color=TEXT_MUTED,
            hover_color=ROW_HOVER,
            font=MONO_FONT,
            command=self.refresh,
        ).pack(side="left")

        # Main split area: file list + code preview
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=12, pady=(6, 6))

        self.list_frame = ctk.CTkScrollableFrame(body, fg_color=PANEL_DARK, corner_radius=8)
        self.list_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.preview = CodePreviewPane(body, width=400, corner_radius=8)
        self.preview.pack(side="right", fill="both")

        # Status bar
        self.status_bar = ctk.CTkLabel(
            self,
            text="Ready",
            font=MONO_FONT,
            text_color=TEXT_MUTED,
            anchor="w",
        )
        self.status_bar.pack(fill="x", padx=16, pady=(0, 8))

    def _badge_for(self, item: dict) -> tuple[str, str]:
        if item["is_dir"]:
            return "[DIR]", PY_YELLOW
        if item["ext"] == ".py":
            return "🐍", PY_YELLOW
        if item["ext"] == ".json":
            return "{ }", JSON_BLUE
        return "📄", TEXT_MAIN

    def refresh(self, custom_items: list[dict] | None = None) -> None:
        self.path_label.configure(text=f">>> {self.current_dir}")
        self.sort_btn.configure(text=f"sort_files({self.sort_mode})")

        for widget in self.list_frame.winfo_children():
            widget.destroy()

        try:
            items = (
                custom_items
                if custom_items is not None
                else list_directory(self.current_dir, self.sort_mode)
            )
        except OSError as exc:
            messagebox.showerror("PyFiles Error", str(exc))
            return

        if not items:
            ctk.CTkLabel(
                self.list_frame,
                text="(empty)",
                font=MONO_FONT,
                text_color=TEXT_MUTED,
            ).pack(pady=16)

        for item in items:
            badge, color = self._badge_for(item)
            row = ctk.CTkFrame(self.list_frame, fg_color=BG_DARK, corner_radius=6)
            row.pack(fill="x", pady=2, padx=4)

            size_text = "" if item["is_dir"] else format_size(item["size"])
            btn = ctk.CTkButton(
                row,
                text=f"{badge}  {item['name']}",
                anchor="w",
                fg_color="transparent",
                hover_color=ROW_HOVER,
                text_color=color,
                font=MONO_FONT,
                command=lambda p=item: self.on_select(p),
            )
            btn.pack(side="left", fill="x", expand=True, padx=4, pady=2)

            if size_text:
                ctk.CTkLabel(
                    row,
                    text=size_text,
                    width=72,
                    anchor="e",
                    font=MONO_FONT,
                    text_color=TEXT_MUTED,
                ).pack(side="left", padx=4)

            ctk.CTkButton(
                row,
                text="ren",
                width=46,
                fg_color=PANEL_DARK,
                hover_color=ROW_HOVER,
                font=MONO_FONT,
                command=lambda p=item["path"]: self.action_rename(p),
            ).pack(side="left", padx=2, pady=2)

            ctk.CTkButton(
                row,
                text="trash",
                width=58,
                fg_color=DANGER_BG,
                hover_color=DANGER_HOVER,
                font=MONO_FONT,
                command=lambda p=item["path"]: self.action_trash(p),
            ).pack(side="left", padx=(2, 4), pady=2)

        self.status_bar.configure(text=f"{len(items)} item(s)  |  mode: {self.sort_mode}")

    def go_up(self) -> None:
        if self.current_dir.parent != self.current_dir:
            self.current_dir = self.current_dir.parent
            self.refresh()

    def on_select(self, item: dict) -> None:
        path: Path = item["path"]
        if item["is_dir"]:
            self.current_dir = path
            self.refresh()
            return

        if item["ext"] in PREVIEW_EXTS:
            self.preview.show_file(path)
        else:
            open_default(path)

    def action_mkdir(self) -> None:
        name = simpledialog.askstring("mkdir()", "New folder name:", parent=self)
        if not name:
            return
        try:
            make_folder(self.current_dir, name)
            self.refresh()
        except OSError as exc:
            messagebox.showerror("mkdir() failed", str(exc))

    def action_rename(self, target: Path) -> None:
        new_name = simpledialog.askstring(
            "rename()", f"Rename '{target.name}' to:", initialvalue=target.name, parent=self
        )
        if not new_name or new_name == target.name:
            return
        try:
            rename_item(target, new_name)
            self.refresh()
        except OSError as exc:
            messagebox.showerror("rename() failed", str(exc))

    def action_sort(self) -> None:
        order = ["name", "ext", "size"]
        self.sort_mode = order[(order.index(self.sort_mode) + 1) % len(order)]
        self.refresh()

    def action_trash(self, target: Path) -> None:
        try:
            trash_item(target)
            self.refresh()
        except Exception as exc:
            messagebox.showerror("send2trash failed", str(exc))

    def action_find(self) -> None:
        query = self.search_entry.get().strip()
        if not query:
            self.refresh()
            return

        self.status_bar.configure(text=f"Searching for '{query}'...")

        def on_done(matches: list[dict]) -> None:
            self.after(0, lambda: self._show_search_results(query, matches))

        search_in_background(self.current_dir, query, on_done)

    def _show_search_results(self, query: str, matches: list[dict]) -> None:
        self.refresh(matches)
        self.status_bar.configure(text=f"find('{query}') -> {len(matches)} match(es)")


if __name__ == "__main__":
    app = PyFilesApp()
    app.mainloop()