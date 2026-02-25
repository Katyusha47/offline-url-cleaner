import os
import sys
import customtkinter as ctk
import pyperclip
from urllib.parse import urlparse, parse_qsl, urlunparse, urlencode


def resource_path(relative: str) -> str:
    """Resolve asset paths for both dev mode and PyInstaller --onefile bundles."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)

# ==============================================================================
# TRACKER PARAMETER BLOCKLIST
# ==============================================================================

TRACKER_PARAMS: set[str] = {
    # Meta / Facebook
    "fbclid",
    # Google Ads
    "gclid",
    "_gl",
    "dclid",
    # Instagram
    "igshid",
    # Microsoft Ads
    "msclkid",
    # Mailchimp
    "mc_eid",
    "mc_cid",
    # Yandex
    "yclid",
    # Generic referral / tracking
    "ref",
    "ref_src",
    "ref_url",
    # Spotify / YouTube / misc
    "si",
    "feature",
}

UTM_PREFIX = "utm_"

def clean_url(dirty_url: str) -> tuple[str, str]:
    """
    Parse, filter tracking parameters, and reconstruct a clean URL.

    Returns a tuple: (clean_url: str, error_message: str)
    On success: (clean_url, "")
    On failure: ("", error_message)
    """
    stripped = dirty_url.strip()

    if not stripped:
        return "", "Input is empty. Paste a URL first."

    parsed = urlparse(stripped)

    if parsed.scheme not in ("http", "https"):
        return "", "Invalid URL — must start with http:// or https://"

    if not parsed.netloc:
        return "", "Invalid URL — missing domain."

    original_params = parse_qsl(parsed.query, keep_blank_values=True)

    filtered_params = [
        (key, value)
        for key, value in original_params
        if not _is_tracker(key)
    ]

    clean_query = urlencode(filtered_params)

    clean = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        clean_query,
        parsed.fragment,
    ))

    return clean, ""


def _is_tracker(param_name: str) -> bool:
    """Return True if the parameter is a known tracking key."""
    lower = param_name.lower()
    return lower.startswith(UTM_PREFIX) or lower in TRACKER_PARAMS


class URLCleanerApp(ctk.CTk):

    WINDOW_TITLE  = "Offline URL Cleaner"
    WINDOW_WIDTH  = 700
    WINDOW_HEIGHT = 280

    PAD_X = 20
    PAD_Y = 10

    COLOR_SUCCESS = "#2ecc71"
    COLOR_ERROR   = "#e74c3c"
    COLOR_NEUTRAL = "#a0a0a0"

    def __init__(self) -> None:
        super().__init__()

        self._configure_window()
        self._build_ui()

    def _configure_window(self) -> None:
        self.title(self.WINDOW_TITLE)
        self.resizable(True, False)
        self.minsize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self._center_on_screen()
        try:
            self.iconbitmap(resource_path("img/reimu.ico"))
        except Exception:
            pass

    def _center_on_screen(self) -> None:
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - self.WINDOW_WIDTH) // 2
        y = (screen_h - self.WINDOW_HEIGHT) // 2
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self._label_dirty = ctk.CTkLabel(
            self,
            text="Dirty URL",
            anchor="w",
            text_color=self.COLOR_NEUTRAL,
        )
        self._label_dirty.grid(
            row=0, column=0,
            padx=self.PAD_X, pady=(self.PAD_Y * 2, 2),
            sticky="ew",
        )

        self._entry_dirty = ctk.CTkEntry(
            self,
            placeholder_text="Paste dirty URL here...",
            height=40,
            font=ctk.CTkFont(size=13),
        )
        self._entry_dirty.grid(
            row=1, column=0,
            padx=self.PAD_X, pady=(0, self.PAD_Y),
            sticky="ew",
        )
        self._entry_dirty.bind("<Return>", lambda _event: self._on_clean())
        self._label_clean = ctk.CTkLabel(
            self,
            text="Clean URL",
            anchor="w",
            text_color=self.COLOR_NEUTRAL,
        )
        self._label_clean.grid(
            row=2, column=0,
            padx=self.PAD_X, pady=(self.PAD_Y, 2),
            sticky="ew",
        )

        self._entry_clean = ctk.CTkEntry(
            self,
            placeholder_text="Cleaned URL will appear here...",
            height=40,
            font=ctk.CTkFont(size=13),
            state="disabled",
        )
        self._entry_clean.grid(
            row=3, column=0,
            padx=self.PAD_X, pady=(0, self.PAD_Y),
            sticky="ew",
        )
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.grid(
            row=4, column=0,
            padx=self.PAD_X, pady=(self.PAD_Y, self.PAD_Y * 2),
            sticky="ew",
        )
        bottom_frame.grid_columnconfigure(0, weight=1)

        self._btn_clean = ctk.CTkButton(
            bottom_frame,
            text="Clean & Copy to Clipboard",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_clean,
        )
        self._btn_clean.grid(row=0, column=0, sticky="ew", padx=(0, 12))

        self._label_status = ctk.CTkLabel(
            bottom_frame,
            text="Ready",
            text_color=self.COLOR_NEUTRAL,
            font=ctk.CTkFont(size=12),
            width=160,
            anchor="w",
        )
        self._label_status.grid(row=0, column=1, sticky="w")
        
    def _on_clean(self) -> None:
        """Main action: clean URL, update output field, copy to clipboard."""
        dirty = self._entry_dirty.get()
        clean, error = clean_url(dirty)

        if error:
            self._set_clean_field("")
            self._set_status(error, success=False)
            return

        self._set_clean_field(clean)

        try:
            pyperclip.copy(clean)
            self._set_status("Copied!", success=True)
        except pyperclip.PyperclipException:
            # Clipboard unavailable (rare on Windows; possible in CI)
            self._set_status("Cleaned — clipboard unavailable.", success=False)

    def _set_clean_field(self, text: str) -> None:
        """Write text into the read-only clean URL entry."""
        self._entry_clean.configure(state="normal")
        self._entry_clean.delete(0, "end")
        if text:
            self._entry_clean.insert(0, text)
        self._entry_clean.configure(state="disabled")

    def _set_status(self, message: str, *, success: bool = True) -> None:
        colour = self.COLOR_SUCCESS if success else self.COLOR_ERROR
        self._label_status.configure(text=message, text_color=colour)



if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = URLCleanerApp()
    app.mainloop()
