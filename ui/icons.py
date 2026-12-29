from pathlib import Path
import customtkinter as ctk
from PIL import Image, ImageDraw
from ui.theme import PY_BLUE, PY_YELLOW, JSON_BLUE, TEXT_MAIN


def _make_badge_image(bg_color: str, accent_color: str, shape: str, size: int = 20) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if shape == "folder":
        # Tab + folder body
        draw.rounded_rectangle([2, 4, 10, 8], radius=2, fill=accent_color)
        draw.rounded_rectangle([2, 6, size - 2, size - 3], radius=3, fill=bg_color)
    elif shape == "py":
        # Two-tone Python-inspired block
        draw.rounded_rectangle([3, 2, size - 3, 10], radius=3, fill=bg_color)
        draw.rounded_rectangle([3, 10, size - 3, size - 2], radius=3, fill=accent_color)
    elif shape == "json":
        draw.rounded_rectangle([3, 3, size - 3, size - 3], radius=4, outline=accent_color, width=2)
    else:
        draw.rounded_rectangle([4, 2, size - 4, size - 2], radius=2, fill=accent_color)

    return img


class IconManager:
    def __init__(self, assets_dir: Path | None = None, size: tuple[int, int] = (20, 20)) -> None:
        self.assets_dir = assets_dir or Path("D:/PyFiles/assets")
        self.size = size
        self._cache: dict[str, ctk.CTkImage] = {}

    def _load_or_generate(self, key: str, fallback_img: Image.Image) -> ctk.CTkImage:
        if key in self._cache:
            return self._cache[key]

        custom_path = self.assets_dir / f"{key}.png"
        if custom_path.exists():
            pil_img = Image.open(custom_path).convert("RGBA")
        else:
            pil_img = fallback_img

        ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=self.size)
        self._cache[key] = ctk_img
        return ctk_img

    def get_icon(self, item: dict) -> ctk.CTkImage:
        if item["is_dir"]:
            return self._load_or_generate(
                "folder", _make_badge_image(PY_YELLOW, "#D9A81E", "folder")
            )
        if item["ext"] == ".py":
            return self._load_or_generate(
                "py", _make_badge_image(PY_BLUE, PY_YELLOW, "py")
            )
        if item["ext"] == ".json":
            return self._load_or_generate(
                "json", _make_badge_image("transparent", JSON_BLUE, "json")
            )
        return self._load_or_generate(
            "file", _make_badge_image("transparent", TEXT_MAIN, "file")
        )