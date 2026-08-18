import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import string
import subprocess
import sys


# ============================================================
# COLORS
# ============================================================

BG = "#111827"
CARD = "#1F2937"
CARD_DARK = "#182230"
BORDER = "#374151"

TEXT = "#F9FAFB"
TEXT_SECONDARY = "#9CA3AF"

BLUE = "#3B82F6"
BLUE_HOVER = "#2563EB"

GREEN = "#22C55E"
RED = "#EF4444"

INPUT_BG = "#111827"

# High-contrast micro:bit drive dropdown
COMBO_BG = "#243B53"
COMBO_BORDER = "#4B5563"
COMBO_TEXT = "#FFFFFF"


# ============================================================
# MICRO:BIT DRIVE DETECTION
# ============================================================

def list_microbit_drives():
    """Detect MICROBIT drives by signature files."""

    drives = []

    for letter in string.ascii_uppercase:

        root = f"{letter}:\\"

        if not os.path.exists(root):
            continue

        if (
            os.path.exists(
                os.path.join(root, "DETAILS.TXT")
            )
            or
            os.path.exists(
                os.path.join(root, "MICROBIT.HTM")
            )
        ):
            drives.append(root)

    return drives


def read_details_summary(drive_root: str) -> str:
    """Read useful information from DETAILS.TXT."""

    path = os.path.join(
        drive_root,
        "DETAILS.TXT"
    )

    if not os.path.exists(path):
        return ""

    try:

        with open(
            path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            lines = file.read().splitlines()

        wanted = []

        for key in (
            "Unique ID:",
            "Version:",
            "Board ID:",
            "Interface Version:",
            "Build:",
            "Device:"
        ):

            for line in lines:

                if line.startswith(key):

                    wanted.append(
                        line.strip()
                    )

                    break

        return " | ".join(
            wanted[:2]
        )

    except Exception:
        return ""


# ============================================================
# UFLASH
# ============================================================

def uflash_flash_cli(
    py_path: str,
    microbit_drive: str
) -> str:
    """
    Flash a Python file to the selected micro:bit.

    Correct uflash syntax:

        python -m uflash main.py D:\\

    IMPORTANT:
        -m means "minify" in uflash.
        It does NOT mean "micro:bit drive".
    """

    py_path = os.path.abspath(
        py_path
    )

    if not py_path.lower().endswith(".py"):

        raise RuntimeError(
            "Selected file must end in .py"
        )

    if not os.path.isfile(py_path):

        raise RuntimeError(
            f"Python file not found:\n{py_path}"
        )

    drv = microbit_drive.strip()

    if not drv:

        raise RuntimeError(
            "No micro:bit drive was selected."
        )

    if not drv.endswith("\\"):

        drv += "\\"

    # --------------------------------------------------------
    # Check that uflash is installed
    # --------------------------------------------------------

    check_cmd = [
        sys.executable,
        "-c",
        "import uflash; print(uflash.__file__)"
    ]

    check = subprocess.run(
        check_cmd,
        capture_output=True,
        text=True
    )

    if check.returncode != 0:

        raise RuntimeError(
            "uflash is not installed in this Python environment.\n\n"
            f"Python:\n{sys.executable}\n\n"
            "Install it with:\n"
            f'"{sys.executable}" -m pip install uflash'
        )

    # --------------------------------------------------------
    # Correct uflash command
    # --------------------------------------------------------

    cmd = [
        sys.executable,
        "-m",
        "uflash",
        py_path,
        drv
    ]

    try:

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

    except Exception as error:

        raise RuntimeError(
            f"Could not start uflash:\n{error}"
        )

    stdout = (
        result.stdout or ""
    ).strip()

    stderr = (
        result.stderr or ""
    ).strip()

    output = stdout

    if stderr:

        if output:
            output += "\n\n"

        output += stderr

    if result.returncode != 0:

        raise RuntimeError(
            output or
            "uflash failed with no output."
        )

    return output


# ============================================================
# APPLICATION
# ============================================================

class App(tk.Tk):

    def __init__(self):

        super().__init__()

        # ----------------------------------------------------
        # WINDOW
        # ----------------------------------------------------

        self.title(
            "micro:bit Flasher"
        )

        self.geometry(
            "860x520"
        )

        self.minsize(
            780,
            480
        )

        self.configure(
            bg=BG
        )

        self.center_window()

        # ----------------------------------------------------
        # VARIABLES
        # ----------------------------------------------------

        self.py_file = tk.StringVar(
            value=""
        )

        self.drive_choice = tk.StringVar(
            value=""
        )

        self.status = tk.StringVar(
            value="Ready"
        )

        self.uploading = False

        self.drive_map = {}

        # ----------------------------------------------------
        # STYLE
        # ----------------------------------------------------

        self.setup_styles()

        # ----------------------------------------------------
        # BUILD UI
        # ----------------------------------------------------

        self.build_ui()

        # ----------------------------------------------------
        # DETECT MICRO:BIT
        # ----------------------------------------------------

        self.refresh_drives()


    # ========================================================
    # CENTER WINDOW
    # ========================================================

    def center_window(self):

        self.update_idletasks()

        width = 860
        height = 520

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = int(
            (screen_width - width) / 2
        )

        y = int(
            (screen_height - height) / 2
        )

        self.geometry(
            f"{width}x{height}+{x}+{y}"
        )


    # ========================================================
    # STYLES
    # ========================================================

    def setup_styles(self):

        style = ttk.Style(self)

        try:

            style.theme_use(
                "clam"
            )

        except Exception:
            pass

        # ----------------------------------------------------
        # General
        # ----------------------------------------------------

        style.configure(
            ".",
            background=BG,
            foreground=TEXT,
            font=(
                "Segoe UI",
                10
            )
        )

        # ----------------------------------------------------
        # Title
        # ----------------------------------------------------

        style.configure(
            "Title.TLabel",
            background=BG,
            foreground=TEXT,
            font=(
                "Segoe UI Semibold",
                22
            )
        )

        # ----------------------------------------------------
        # Subtitle
        # ----------------------------------------------------

        style.configure(
            "Subtitle.TLabel",
            background=BG,
            foreground=TEXT_SECONDARY,
            font=(
                "Segoe UI",
                10
            )
        )

        # ----------------------------------------------------
        # Section headings
        # ----------------------------------------------------

        style.configure(
            "Section.TLabel",
            background=CARD,
            foreground=TEXT,
            font=(
                "Segoe UI Semibold",
                11
            )
        )

        # ----------------------------------------------------
        # Secondary labels
        # ----------------------------------------------------

        style.configure(
            "Normal.TLabel",
            background=CARD,
            foreground=TEXT_SECONDARY,
            font=(
                "Segoe UI",
                9
            )
        )

        # ----------------------------------------------------
        # Status
        # ----------------------------------------------------

        style.configure(
            "Status.TLabel",
            background=CARD_DARK,
            foreground=TEXT,
            font=(
                "Segoe UI Semibold",
                10
            )
        )

        # ----------------------------------------------------
        # Entry
        # ----------------------------------------------------

        style.configure(
            "Modern.TEntry",
            fieldbackground=INPUT_BG,
            background=INPUT_BG,
            foreground=TEXT,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=9
        )

        # ----------------------------------------------------
        # HIGH-CONTRAST COMBOBOX
        # ----------------------------------------------------

        style.configure(
            "Modern.TCombobox",
            fieldbackground=COMBO_BG,
            background=COMBO_BG,
            foreground=COMBO_TEXT,
            bordercolor=COMBO_BORDER,
            lightcolor=COMBO_BORDER,
            darkcolor=COMBO_BORDER,
            arrowcolor=COMBO_TEXT,
            padding=8
        )

        style.map(
            "Modern.TCombobox",

            fieldbackground=[
                (
                    "readonly",
                    COMBO_BG
                ),
                (
                    "disabled",
                    COMBO_BG
                )
            ],

            foreground=[
                (
                    "readonly",
                    COMBO_TEXT
                ),
                (
                    "disabled",
                    COMBO_TEXT
                )
            ],

            background=[
                (
                    "readonly",
                    COMBO_BG
                ),
                (
                    "disabled",
                    COMBO_BG
                )
            ],

            arrowcolor=[
                (
                    "readonly",
                    COMBO_TEXT
                ),
                (
                    "disabled",
                    COMBO_TEXT
                )
            ]
        )

        # ----------------------------------------------------
        # Primary button
        # ----------------------------------------------------

        style.configure(
            "Primary.TButton",
            background=BLUE,
            foreground="white",
            borderwidth=0,
            padding=10,
            font=(
                "Segoe UI Semibold",
                10
            )
        )

        style.map(
            "Primary.TButton",

            background=[
                (
                    "active",
                    BLUE_HOVER
                ),
                (
                    "disabled",
                    "#374151"
                )
            ],

            foreground=[
                (
                    "disabled",
                    "#9CA3AF"
                )
            ]
        )

        # ----------------------------------------------------
        # Secondary button
        # ----------------------------------------------------

        style.configure(
            "Secondary.TButton",
            background="#374151",
            foreground=TEXT,
            borderwidth=0,
            padding=9,
            font=(
                "Segoe UI Semibold",
                9
            )
        )

        style.map(
            "Secondary.TButton",

            background=[
                (
                    "active",
                    "#4B5563"
                )
            ]
        )

        # ----------------------------------------------------
        # Progress bar
        # ----------------------------------------------------

        style.configure(
            "Modern.Horizontal.TProgressbar",
            troughcolor="#111827",
            background=BLUE,
            bordercolor="#111827",
            lightcolor=BLUE,
            darkcolor=BLUE,
            thickness=7
        )


    # ========================================================
    # BUILD UI
    # ========================================================

    def build_ui(self):

        main = tk.Frame(
            self,
            bg=BG
        )

        main.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=24
        )

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        header = tk.Frame(
            main,
            bg=BG
        )

        header.pack(
            fill="x",
            pady=(0, 20)
        )

        logo = tk.Label(
            header,
            text="μ",
            bg=BLUE,
            fg="white",
            font=(
                "Segoe UI Semibold",
                22
            ),
            width=2,
            height=1
        )

        logo.pack(
            side="left",
            padx=(0, 14)
        )

        title_area = tk.Frame(
            header,
            bg=BG
        )

        title_area.pack(
            side="left"
        )

        ttk.Label(
            title_area,
            text="micro:bit Flasher",
            style="Title.TLabel"
        ).pack(
            anchor="w"
        )

        ttk.Label(
            title_area,
            text=(
                "Upload MicroPython programs directly "
                "to your micro:bit"
            ),
            style="Subtitle.TLabel"
        ).pack(
            anchor="w",
            pady=(2, 0)
        )

        # ----------------------------------------------------
        # PYTHON FILE CARD
        # ----------------------------------------------------

        file_card = tk.Frame(
            main,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        file_card.pack(
            fill="x",
            pady=(0, 14)
        )

        file_content = tk.Frame(
            file_card,
            bg=CARD
        )

        file_content.pack(
            fill="x",
            padx=18,
            pady=16
        )

        ttk.Label(
            file_content,
            text="Python program",
            style="Section.TLabel"
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w"
        )

        ttk.Label(
            file_content,
            text=(
                "Select the .py file you want to upload."
            ),
            style="Normal.TLabel"
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(2, 10)
        )

        file_content.columnconfigure(
            0,
            weight=1
        )

        self.file_entry = ttk.Entry(
            file_content,
            textvariable=self.py_file,
            style="Modern.TEntry"
        )

        self.file_entry.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 10)
        )

        self.browse_btn = ttk.Button(
            file_content,
            text="Browse...",
            style="Secondary.TButton",
            command=self.browse
        )

        self.browse_btn.grid(
            row=2,
            column=1,
            sticky="e"
        )

        # ----------------------------------------------------
        # MICRO:BIT DEVICE CARD
        # ----------------------------------------------------

        device_card = tk.Frame(
            main,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        device_card.pack(
            fill="x",
            pady=(0, 14)
        )

        device_content = tk.Frame(
            device_card,
            bg=CARD
        )

        device_content.pack(
            fill="x",
            padx=18,
            pady=16
        )

        ttk.Label(
            device_content,
            text="Target micro:bit",
            style="Section.TLabel"
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w"
        )

        ttk.Label(
            device_content,
            text=(
                "Choose the MICROBIT drive to flash."
            ),
            style="Normal.TLabel"
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(2, 10)
        )

        device_content.columnconfigure(
            0,
            weight=1
        )

        self.combo = ttk.Combobox(
            device_content,
            textvariable=self.drive_choice,
            state="readonly",
            style="Modern.TCombobox"
        )

        self.combo.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 10)
        )

        self.refresh_btn = ttk.Button(
            device_content,
            text="⟳  Refresh",
            style="Secondary.TButton",
            command=self.refresh_drives
        )

        self.refresh_btn.grid(
            row=2,
            column=1,
            sticky="e"
        )

        # ----------------------------------------------------
        # UPLOAD BUTTON
        # ----------------------------------------------------

        action_frame = tk.Frame(
            main,
            bg=BG
        )

        action_frame.pack(
            fill="x",
            pady=(2, 12)
        )

        self.btn = ttk.Button(
            action_frame,
            text="Upload to micro:bit",
            style="Primary.TButton",
            command=self.upload
        )

        self.btn.pack(
            side="left"
        )

        # ----------------------------------------------------
        # STATUS CARD
        # ----------------------------------------------------

        status_card = tk.Frame(
            main,
            bg=CARD_DARK,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        status_card.pack(
            fill="x"
        )

        status_content = tk.Frame(
            status_card,
            bg=CARD_DARK
        )

        status_content.pack(
            fill="x",
            padx=16,
            pady=12
        )

        status_top = tk.Frame(
            status_content,
            bg=CARD_DARK
        )

        status_top.pack(
            fill="x"
        )

        ttk.Label(
            status_top,
            text="STATUS",
            style="Status.TLabel"
        ).pack(
            side="left"
        )

        self.status_label = tk.Label(
            status_top,
            textvariable=self.status,
            bg=CARD_DARK,
            fg=TEXT_SECONDARY,
            font=(
                "Segoe UI",
                9
            )
        )

        self.status_label.pack(
            side="right"
        )

        self.pbar = ttk.Progressbar(
            status_content,
            mode="indeterminate",
            style="Modern.Horizontal.TProgressbar"
        )

        self.pbar.pack(
            fill="x",
            pady=(10, 0)
        )

        # ----------------------------------------------------
        # FOOTER
        # ----------------------------------------------------

        footer = tk.Label(
            main,
            text="Ready • uflash MicroPython uploader",
            bg=BG,
            fg="#6B7280",
            font=(
                "Segoe UI",
                8
            )
        )

        footer.pack(
            anchor="w",
            pady=(10, 0)
        )


    # ========================================================
    # BROWSE
    # ========================================================

    def browse(self):

        path = filedialog.askopenfilename(
            title="Select Python program",
            filetypes=[
                (
                    "Python files",
                    "*.py"
                ),
                (
                    "All files",
                    "*.*"
                )
            ]
        )

        if path:

            self.py_file.set(
                os.path.abspath(path)
            )

            self.set_status(
                "Python file selected.",
                TEXT_SECONDARY
            )


    # ========================================================
    # REFRESH MICRO:BIT DRIVES
    # ========================================================

    def refresh_drives(self):

        drives = list_microbit_drives()

        self.drive_map = {}

        if not drives:

            self.combo["values"] = [
                "(No MICROBIT drive found)"
            ]

            self.drive_choice.set(
                "(No MICROBIT drive found)"
            )

            self.set_status(
                (
                    "No micro:bit detected. "
                    "Connect it and click Refresh."
                ),
                TEXT_SECONDARY
            )

            return

        labels = []

        for drive in drives:

            info = read_details_summary(
                drive
            )

            if info:

                label = (
                    f"{drive}   {info}"
                )

            else:

                label = drive

            labels.append(
                label
            )

            self.drive_map[
                label
            ] = drive

        self.combo["values"] = labels

        self.drive_choice.set(
            labels[0]
        )

        if len(drives) == 1:

            self.set_status(
                f"Micro:bit detected on {drives[0]}",
                GREEN
            )

        else:

            self.set_status(
                f"{len(drives)} micro:bit drives detected.",
                GREEN
            )


    # ========================================================
    # STATUS
    # ========================================================

    def set_status(
        self,
        text,
        color=TEXT_SECONDARY
    ):

        self.status.set(
            text
        )

        self.status_label.configure(
            fg=color
        )


    # ========================================================
    # UPLOAD
    # ========================================================

    def upload(self):

        if self.uploading:
            return

        # ----------------------------------------------------
        # Validate Python file
        # ----------------------------------------------------

        py_path = self.py_file.get().strip()

        if not py_path:

            messagebox.showerror(
                "Missing file",
                "Please select a Python file first."
            )

            return

        py_path = os.path.abspath(
            py_path
        )

        if not py_path.lower().endswith(".py"):

            messagebox.showerror(
                "Invalid file",
                "Please select a .py Python file."
            )

            return

        if not os.path.isfile(py_path):

            messagebox.showerror(
                "File not found",
                f"Cannot find:\n{py_path}"
            )

            return

        # ----------------------------------------------------
        # Validate drive
        # ----------------------------------------------------

        choice = self.drive_choice.get().strip()

        if choice.startswith(
            "(No MICROBIT"
        ):

            messagebox.showerror(
                "No micro:bit",
                (
                    "No MICROBIT drive was detected.\n\n"
                    "Connect your micro:bit "
                    "and click Refresh."
                )
            )

            return

        drv = self.drive_map.get(
            choice
        )

        if not drv:

            messagebox.showerror(
                "Drive error",
                (
                    "The selected micro:bit drive "
                    "could not be found.\n\n"
                    "Click Refresh and try again."
                )
            )

            return

        # ----------------------------------------------------
        # Start upload
        # ----------------------------------------------------

        self.uploading = True

        self.btn.configure(
            state="disabled"
        )

        self.browse_btn.configure(
            state="disabled"
        )

        self.refresh_btn.configure(
            state="disabled"
        )

        # IMPORTANT:
        # Keep the combobox readonly rather than disabled.
        # This keeps the selected drive text bright and readable.
        self.combo.configure(
            state="readonly"
        )

        self.pbar.start(
            10
        )

        self.set_status(
            (
                f"Uploading "
                f"{os.path.basename(py_path)} "
                f"to {drv}..."
            ),
            BLUE
        )

        threading.Thread(
            target=self._worker,
            args=(
                py_path,
                drv
            ),
            daemon=True
        ).start()


    # ========================================================
    # BACKGROUND UPLOAD
    # ========================================================

    def _worker(
        self,
        py_path,
        drv
    ):

        try:

            output = uflash_flash_cli(
                py_path,
                drv
            )

            self.after(
                0,
                self._done_ok,
                output,
                drv
            )

        except Exception as error:

            self.after(
                0,
                self._done_err,
                str(error)
            )


    # ========================================================
    # UPLOAD SUCCESS
    # ========================================================

    def _done_ok(
        self,
        output,
        drv
    ):

        self.pbar.stop()

        self.uploading = False

        self.btn.configure(
            state="normal"
        )

        self.browse_btn.configure(
            state="normal"
        )

        self.refresh_btn.configure(
            state="normal"
        )

        self.combo.configure(
            state="readonly"
        )

        self.set_status(
            f"Upload complete • {drv}",
            GREEN
        )


    # ========================================================
    # UPLOAD ERROR
    # ========================================================

    def _done_err(
        self,
        error
    ):

        self.pbar.stop()

        self.uploading = False

        self.btn.configure(
            state="normal"
        )

        self.browse_btn.configure(
            state="normal"
        )

        self.refresh_btn.configure(
            state="normal"
        )

        self.combo.configure(
            state="readonly"
        )

        self.set_status(
            "Upload failed.",
            RED
        )

        messagebox.showerror(
            "Upload failed",
            error
        )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    app = App()

    app.mainloop()
