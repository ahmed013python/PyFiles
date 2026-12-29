from pathlib import Path
import customtkinter as ctk
from pygments import lex
from pygments.lexers import get_lexer_for_filename, TextLexer
from pygments.token import Token
from ui.theme import PANEL_DARK, MONO_SMALL, TEXT_MAIN

TOKEN_COLORS = {
    Token.Keyword: "#C678DD",
    Token.Keyword.Namespace: "#C678DD",
    Token.Name.Function: "#61AFEF",
    Token.Name.Class: "#FFD43B",
    Token.Name.Builtin: "#56B6C2",
    Token.String: "#98C379",
    Token.Number: "#D19A66",
    Token.Comment: "#6B7280",
    Token.Operator: "#56B6C2",
    Token.Punctuation: "#ABB2BF",
}


class CodePreviewPane(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=PANEL_DARK, **kwargs)

        self.header = ctk.CTkLabel(
            self,
            text="preview() — select a code/text file",
            font=MONO_SMALL,
            text_color="#94A3B8",
            anchor="w",
        )
        self.header.pack(fill="x", padx=10, pady=(8, 4))

        self.textbox = ctk.CTkTextbox(
            self,
            font=MONO_SMALL,
            fg_color="#181A1B",
            text_color=TEXT_MAIN,
            wrap="none",
        )
        self.textbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Configure color tags on the underlying tkinter Text widget
        inner = self.textbox._textbox
        for token_type, color in TOKEN_COLORS.items():
            inner.tag_configure(str(token_type), foreground=color)

    def show_file(self, path: Path) -> None:
        self.header.configure(text=f"preview({path.name})")
        try:
            content = path.read_text(encoding="utf-8", errors="replace")[:12000]
        except OSError as exc:
            self.textbox.delete("1.0", "end")
            self.textbox.insert("1.0", f"Cannot read file:\n{exc}")
            return

        try:
            lexer = get_lexer_for_filename(path.name, stripall=False)
        except Exception:
            lexer = TextLexer()

        self.textbox.delete("1.0", "end")
        inner = self.textbox._textbox
        for token_type, value in lex(content, lexer):
            tag = self._resolve_tag(token_type)
            if tag:
                inner.insert("end", value, tag)
            else:
                inner.insert("end", value)

    def _resolve_tag(self, token_type) -> str | None:
        current = token_type
        while current is not None:
            key = str(current)
            if current in TOKEN_COLORS:
                return key
            current = current.parent
        return None