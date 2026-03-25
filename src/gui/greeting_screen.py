"""Greeting screen for ProjectBudgetinator.

Implements the §9 greeting screen presented after the startup checklist
completes.  Two variants:

* **Welcome** (first-time user; ``onboarding_complete`` absent or ``false``):
  Steps → Welcome message → directory creation notice → OK to continue.
* **Welcome Back** (returning user; ``onboarding_complete: true``):
  Steps → Welcome Back message → recent-activity summary (stub) → OK.

The Welcome Back screen is suppressed when ``show_welcome_back`` is ``false``
in the user config.

Canonical import form::

    from src.gui.greeting_screen import GreetingScreenDialog
"""

from __future__ import annotations

import logging
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

_log = logging.getLogger(__name__)


class GreetingScreenDialog(QDialog):
    """Greeting screen dialog for ProjectBudgetinator (§9).

    Shows either a Welcome (first-time) or Welcome Back (returning-user)
    screen after the startup checklist completes.

    Attributes:
        confirmed: ``True`` if the user clicked OK/Continue; ``False`` if
                   they closed the dialog via the window's X button.

    Example::

        dlg = GreetingScreenDialog(username="alice", onboarding_complete=False)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            pass  # proceed to main window
    """

    # Welcome variant: 3 steps.
    _WELCOME_STEPS = [
        "Preparing your workspace…",
        "Creating required directories…",
        "Ready — click OK to continue.",
    ]

    # Welcome Back variant: 3 steps.
    _WELCOME_BACK_STEPS = [
        "Loading your preferences…",
        "Checking recent activity…",
        "Ready — click OK to continue.",
    ]

    def __init__(
        self,
        username: str,
        onboarding_complete: bool = False,
        show_welcome_back: bool = True,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialise the greeting screen.

        Args:
            username: The authenticated username.
            onboarding_complete: ``True`` for Welcome Back; ``False`` / absent
                                 for Welcome (first-time) variant.
            show_welcome_back: When ``True`` (default), show the Welcome Back
                               screen for returning users.  When ``False``, the
                               caller should skip calling this dialog entirely;
                               the dialog still renders if constructed directly.
            parent: Optional parent widget.

        Example::

            dlg = GreetingScreenDialog("alice", onboarding_complete=True)
        """
        super().__init__(parent)
        self.confirmed: bool = False
        self._username = username
        self._is_welcome_back = bool(onboarding_complete)
        self._show_welcome_back = show_welcome_back

        self.setWindowTitle("ProjectBudgetinator")
        self.setMinimumWidth(480)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        if self._is_welcome_back:
            self._build_welcome_back(layout)
        else:
            self._build_welcome(layout)

        self._buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        self._buttons.accepted.connect(self._on_ok)
        layout.addWidget(self._buttons)

        _log.info(
            "GreetingScreenDialog: variant=%s username=%r",
            "welcome_back" if self._is_welcome_back else "welcome",
            username,
        )

    # ------------------------------------------------------------------
    # Screen builders
    # ------------------------------------------------------------------

    def _build_welcome(self, layout: QVBoxLayout) -> None:
        """Build the first-time Welcome variant.

        Welcome variant step sequence (Step N of 3):
        - Step 1 of 3: Preparing your workspace…
        - Step 2 of 3: Creating required directories…
        - Step 3 of 3: Ready — click OK to continue.

        Args:
            layout: Parent VBoxLayout to append widgets to.

        Example::

            self._build_welcome(layout)
        """
        steps = self._WELCOME_STEPS
        total = len(steps)

        title = QLabel(f"<h2>Welcome, {self._username}!</h2>")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        body = QLabel(
            "This appears to be your first time using ProjectBudgetinator.\n\n"
            "The application will create the required directories and set up your "
            "workspace before opening."
        )
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(body)

        progress = QProgressBar()
        progress.setMaximum(total)
        progress.setValue(total)  # Complete — all steps done by the time dialog shows.
        layout.addWidget(progress)

        for i, step_text in enumerate(steps, start=1):
            step_lbl = QLabel(f"Step {i} of {total} — {step_text}")
            step_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(step_lbl)

    def _build_welcome_back(self, layout: QVBoxLayout) -> None:
        """Build the returning-user Welcome Back variant.

        Welcome Back variant step sequence (Step N of 3):
        - Step 1 of 3: Loading your preferences…
        - Step 2 of 3: Checking recent activity…
        - Step 3 of 3: Ready — click OK to continue.

        Args:
            layout: Parent VBoxLayout to append widgets to.

        Example::

            self._build_welcome_back(layout)
        """
        steps = self._WELCOME_BACK_STEPS
        total = len(steps)

        title = QLabel(f"<h2>Welcome back, {self._username}!</h2>")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        body = QLabel("Good to see you again. Your workspace is ready.")
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(body)

        progress = QProgressBar()
        progress.setMaximum(total)
        progress.setValue(total)
        layout.addWidget(progress)

        for i, step_text in enumerate(steps, start=1):
            step_lbl = QLabel(f"Step {i} of {total} — {step_text}")
            step_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(step_lbl)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_ok(self) -> None:
        """Accept the dialog.

        Example::

            self._on_ok()
        """
        self.confirmed = True
        self.accept()
