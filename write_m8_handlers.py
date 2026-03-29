"""
M8.7: Migrate all handler files from tkinter to PyQt6.
Strategy:
  - base_handler.py     : replace tk.Widget type hints + messagebox calls
  - file_handler.py     : replace filedialog + messagebox with PyQt6
  - project_handler.py  : remove tk import (only `tk.Widget` type hints)
  - add_partner_handler.py  : stub dialog classes, remove tk
  - edit_partner_handler.py : stub dialog classes, remove tk
  - add_workpackage_handler.py : stub dialog classes, remove tk
  - edit_workpackage_handler.py : stub dialog classes, remove tk
  - p1_manager_handler.py : stub dialog classes, remove tk
  - budget_overview_format.py : remove tk + ScreenInfo
  - pm_overview_format.py : remove tk + ScreenInfo
  - update_budget_overview_handler*.py : remove tk + ScreenInfo
  - update_pm_overview_handler.py : remove tk
  - backup_handler.py    : no tkinter (was already clean)
"""
import pathlib
import re

SRC = pathlib.Path(__file__).parent / "src"
HANDLERS = SRC / "handlers"


def read(path):
    return path.read_text(encoding="utf-8")


def write(path, text):
    path.write_text(text, encoding="utf-8")
    print(f"  migrated {path.relative_to(SRC.parent)}")


# ─────────────────────────────────────────────────────────────────────────────
# base_handler.py
# ─────────────────────────────────────────────────────────────────────────────
p = HANDLERS / "base_handler.py"
text = read(p)

# Remove tkinter import
text = text.replace("import tkinter as tk\n", "")

# Replace type hint tk.Widget with QWidget (Optional import handled below)
text = re.sub(r"parent_window: Optional\[tk\.Widget\]", "parent_window: Optional['QWidget']", text)
text = re.sub(r"parent_window: tk\.Widget", "parent_window: Optional['QWidget']", text)

# Replace all lazy tkinter messagebox calls in show_error/show_warning/show_success/show_confirmation
old_show_error = '''    def show_error(self, message: str, title: str = "Error") -> None:
        """
        Show consistent error message.
        
        Args:
            message: Error message
            title: Dialog title
        """
        if self.parent:
            from tkinter import messagebox
            messagebox.showerror(title, message)
        self.logger.error(message)'''
new_show_error = '''    def show_error(self, message: str, title: str = "Error") -> None:
        """Show consistent error message.

        Args:
            message: Error message
            title: Dialog title
        """
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.critical(self.parent, title, message)
        self.logger.error(message)'''
text = text.replace(old_show_error, new_show_error)

old_show_success = '''    def show_success(self, message: str, title: str = "Success") -> None:
        """
        Show consistent success message.
        
        Args:
            message: Success message
            title: Dialog title
        """
        if self.parent:
            from tkinter import messagebox
            messagebox.showinfo(title, message)
        self.logger.info(message)'''
new_show_success = '''    def show_success(self, message: str, title: str = "Success") -> None:
        """Show consistent success message.

        Args:
            message: Success message
            title: Dialog title
        """
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self.parent, title, message)
        self.logger.info(message)'''
text = text.replace(old_show_success, new_show_success)

old_show_warning = '''    def show_warning(self, message: str, title: str = "Warning") -> None:
        """
        Show consistent warning message.
        
        Args:
            message: Warning message
            title: Dialog title
        """
        if self.parent:
            from tkinter import messagebox
            messagebox.showwarning(title, message)
        self.logger.warning(message)'''
new_show_warning = '''    def show_warning(self, message: str, title: str = "Warning") -> None:
        """Show consistent warning message.

        Args:
            message: Warning message
            title: Dialog title
        """
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(self.parent, title, message)
        self.logger.warning(message)'''
text = text.replace(old_show_warning, new_show_warning)

old_show_confirm = '''    def show_confirmation(self, message: str, title: str = "Confirm") -> bool:
        """
        Show confirmation dialog.
        
        Args:
            message: Confirmation message
            title: Dialog title
            
        Returns:
            bool: True if confirmed, False otherwise
        """
        if self.parent:
            from tkinter import messagebox
            return messagebox.askyesno(title, message)
        else:
            # For automatic operations, log the confirmation request and return True
            self.logger.info(f"Auto-confirmation: {message}")
            return True'''
new_show_confirm = '''    def show_confirmation(self, message: str, title: str = "Confirm") -> bool:
        """Show confirmation dialog.

        Args:
            message: Confirmation message
            title: Dialog title

        Returns:
            bool: True if confirmed, False otherwise
        """
        from PyQt6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self.parent, title, message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes'''
text = text.replace(old_show_confirm, new_show_confirm)

# Fix ExcelOperationHandler constructor signature
text = text.replace(
    "    def __init__(self, parent_window: tk.Widget, workbook_path: str):",
    "    def __init__(self, parent_window, workbook_path: str):",
)
text = text.replace(
    "    def __init__(self, parent_window: tk.Widget, dialog_class: type):",
    "    def __init__(self, parent_window, dialog_class: type):",
)
text = text.replace(
    "    def __init__(self, parent_window: tk.Widget, items:",
    "    def __init__(self, parent_window, items:",
)

write(p, text)


# ─────────────────────────────────────────────────────────────────────────────
# file_handler.py
# ─────────────────────────────────────────────────────────────────────────────
p = HANDLERS / "file_handler.py"
text = read(p)

# Remove tkinter imports
text = text.replace("from tkinter import filedialog\n", "")
text = text.replace("from tkinter import messagebox\n", "")

# Add PyQt6 imports after openpyxl import
text = text.replace(
    "import openpyxl\n",
    "import openpyxl\nfrom PyQt6.QtWidgets import QFileDialog, QMessageBox\n",
)

# Replace filedialog.askopenfilename
text = text.replace(
    """filepath = filedialog.askopenfilename(
        title="Open Budgetinator File",
        filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
    )""",
    """filepath, _ = QFileDialog.getOpenFileName(
        None,
        "Open Budgetinator File",
        "",
        "Excel files (*.xlsx);;All files (*.*)",
    )""",
)

# Replace filedialog.asksaveasfilename (two occurrences)
text = text.replace(
    """filepath = filedialog.asksaveasfilename(
            title="Save Budgetinator File As",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )""",
    """filepath, _ = QFileDialog.getSaveFileName(
            None,
            "Save Budgetinator File As",
            "",
            "Excel files (*.xlsx);;All files (*.*)",
        )""",
)

# Replace messagebox.showerror
text = text.replace(
    'messagebox.showerror("Security Error", f"Cannot open file: {error_msg}")',
    'QMessageBox.critical(None, "Security Error", f"Cannot open file: {error_msg}")',
)
text = text.replace(
    'messagebox.showerror("Security Error", str(e))',
    'QMessageBox.critical(None, "Security Error", str(e))',
)

# Replace messagebox.showinfo
text = re.sub(
    r'messagebox\.showinfo\("Success",\s*(f?"[^"]*")\)',
    r'QMessageBox.information(None, "Success", \1)',
    text,
)

write(p, text)


# ─────────────────────────────────────────────────────────────────────────────
# project_handler.py
# ─────────────────────────────────────────────────────────────────────────────
p = HANDLERS / "project_handler.py"
text = read(p)
text = text.replace("import tkinter as tk\n", "")
text = text.replace("from tkinter import filedialog\n", "")
# Fix root type reference (not a public API — just used as self.root attribute)
write(p, text)


# ─────────────────────────────────────────────────────────────────────────────
# backup_handler.py  (no tkinter — skip if not needed)
# ─────────────────────────────────────────────────────────────────────────────
p = HANDLERS / "backup_handler.py"
if p.exists():
    text = read(p)
    if "import tkinter" in text or "from tkinter" in text:
        text = re.sub(r"^import tkinter.*\n", "", text, flags=re.MULTILINE)
        text = re.sub(r"^from tkinter import.*\n", "", text, flags=re.MULTILINE)
        write(p, text)
    else:
        print(f"  skipped (no tkinter): {p.name}")


# ─────────────────────────────────────────────────────────────────────────────
# Handlers with dialog stubs: add_partner, edit_partner,
# add_workpackage, edit_workpackage, p1_manager
# ─────────────────────────────────────────────────────────────────────────────

DIALOG_STUB_TEMPLATE = '''
class {classname}(QDialog):
    """PyQt6 stub for {classname} — full implementation in M10.

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent=None, *args, **kwargs) -> None:
        super().__init__(parent)
        self.setWindowTitle("{title}")
        self.result = None
        self.resize(400, 300)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "{classname} — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logging.getLogger(__name__).warning(
            "{classname}: full implementation deferred to M10"
        )
'''

PYQT6_DIALOG_IMPORTS = (
    "import logging\n"
    "from PyQt6.QtWidgets import QDialog, QLabel, QVBoxLayout\n"
    "from PyQt6.QtCore import Qt\n"
)


def migrate_dialog_handler(filename, dialog_classes):
    """Strip tkinter, insert PyQt6 imports + stubs for dialog_classes."""
    path = HANDLERS / filename
    text = read(path)

    # Remove tkinter imports (including multi-line from tkinter import (...))
    text = re.sub(r"^from tkinter import \(\n(?:[^)]*\n)+\)\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^import tkinter as tk\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^from tkinter import.*\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"import tkinter\.dnd.*\n", "", text)

    # Remove ScreenInfo lazy imports
    text = re.sub(r"[ \t]*from \.\.utils\.window_positioning import ScreenInfo\n", "", text)
    text = re.sub(r"[ \t]*from utils\.window_positioning import ScreenInfo\n", "", text)
    text = re.sub(r"[ \t]*if not ScreenInfo\._shared_root:.*\n", "", text)
    text = re.sub(r"[ \t]*ScreenInfo\._shared_root = .*\n", "", text)
    text = re.sub(r"[ \t]*ScreenInfo\._shared_root\.withdraw\(\).*\n", "", text)

    # Add PyQt6 imports just before the first import/class if not already present
    if "from PyQt6" not in text:
        text = PYQT6_DIALOG_IMPORTS + "\n" + text

    # For each dialog class, replace its definition with a stub
    for classname, title in dialog_classes:
        # Build a pattern that matches the class definition block until the next
        # top-level class or def (or end of file)
        # We'll use a simpler approach: find the start of the class and replace
        # everything until the next class/def at indent 0
        pattern = rf"^class {classname}\b.*?(?=^class |\Z)"
        stub = DIALOG_STUB_TEMPLATE.format(classname=classname, title=title).lstrip("\n")
        new_text, count = re.subn(pattern, stub, text, flags=re.MULTILINE | re.DOTALL)
        if count:
            text = new_text
        else:
            # Class not found — append stub at end
            text = text.rstrip() + "\n\n" + stub

    write(path, text)


# add_partner_handler.py
migrate_dialog_handler("add_partner_handler.py", [
    ("PartnerInputDialog", "Partner Input"),
    ("PartnerDialog", "Partner Details"),
])

# edit_partner_handler.py
migrate_dialog_handler("edit_partner_handler.py", [
    ("EditPartnerDialog", "Edit Partner"),
])

# add_workpackage_handler.py
migrate_dialog_handler("add_workpackage_handler.py", [
    ("WorkpackageDialog", "Add Workpackage"),
    ("WorkpackageInputDialog", "Workpackage Input"),
])

# edit_workpackage_handler.py
migrate_dialog_handler("edit_workpackage_handler.py", [
    ("EditWorkpackageDialog", "Edit Workpackage"),
])

# p1_manager_handler.py
migrate_dialog_handler("p1_manager_handler.py", [
    ("P1ManagerDialog", "P1 Manager"),
    ("P1InputDialog", "P1 Input"),
])


# ─────────────────────────────────────────────────────────────────────────────
# budget_overview_format.py, pm_overview_format.py, and update_* handlers
# These only use tk for ScreenInfo lazy imports + messagebox
# ─────────────────────────────────────────────────────────────────────────────

def migrate_overview_handler(filename):
    path = HANDLERS / filename
    if not path.exists():
        print(f"  skipped (not found): {filename}")
        return
    text = read(path)

    # Remove all tkinter imports
    text = re.sub(r"^import tkinter as tk\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^from tkinter import.*\n", "", text, flags=re.MULTILINE)

    # Remove ScreenInfo lazy imports / usage blocks
    text = re.sub(r"[ \t]*from \.\.utils\.window_positioning import ScreenInfo\n", "", text)
    text = re.sub(r"[ \t]*from utils\.window_positioning import ScreenInfo\n", "", text)
    # Remove ScreenInfo._shared_root blocks
    text = re.sub(
        r"[ \t]*if not ScreenInfo\._shared_root:.*?\n[ \t]*ScreenInfo\._shared_root\.withdraw\(\)\n",
        "",
        text,
        flags=re.DOTALL,
    )
    text = re.sub(r"[ \t]*ScreenInfo\._shared_root = tk\.Tk\(\)\n", "", text)
    text = re.sub(r"[ \t]*root = ScreenInfo\._shared_root\n", "", text)

    # Replace tk.messagebox / messagebox
    if "messagebox" in text:
        if "from PyQt6" not in text:
            text = "from PyQt6.QtWidgets import QMessageBox\n" + text
        text = text.replace("messagebox.showerror(", "QMessageBox.critical(None, ")
        text = text.replace("messagebox.showinfo(", "QMessageBox.information(None, ")
        text = text.replace("messagebox.showwarning(", "QMessageBox.warning(None, ")

    write(path, text)


for fname in [
    "budget_overview_format.py",
    "pm_overview_format.py",
    "update_budget_overview_handler.py",
    "update_budget_overview_handler_fixed.py",
    "update_budget_overview_handler_formula.py",
    "update_budget_overview_handler_simple.py",
    "update_pm_overview_handler.py",
]:
    migrate_overview_handler(fname)

print("Done.")
