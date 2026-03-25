"""
Thread-safe progress dialog for PyQt6.

Provides :class:`ProgressDialog`, :class:`ProgressContext`,
:class:`ThreadedProgressOperation`, :func:`show_progress_for_operation`,
and :func:`create_progress_dialog`.

Full implementation deferred to M10; stubs are provided so that
all import sites continue to work without errors.
"""
import logging
import threading
from typing import Optional, Callable, Any

from PyQt6.QtWidgets import (
    QDialog, QProgressBar, QLabel, QVBoxLayout,
    QPushButton, QWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject

logger = logging.getLogger(__name__)


class _Signals(QObject):
    progress_updated = pyqtSignal(int, str)
    finished = pyqtSignal()


class ProgressDialog(QDialog):
    """Thread-safe progress dialog (stub — full implementation M10).

    Args:
        parent: Parent widget.
        title: Dialog title.
        message: Initial status message.
        maximum: Progress bar maximum (0 = indeterminate).
        cancellable: Whether to show a cancel button.
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        title: str = "Processing...",
        message: str = "Please wait...",
        maximum: int = 100,
        cancellable: bool = True,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.WindowTitleHint
        )
        self.resize(400, 120)
        self._cancelled = False

        layout = QVBoxLayout(self)
        self._label = QLabel(message)
        layout.addWidget(self._label)

        self._bar = QProgressBar()
        self._bar.setMaximum(maximum)
        layout.addWidget(self._bar)

        if cancellable:
            btn = QPushButton("Cancel")
            btn.clicked.connect(self._on_cancel)
            layout.addWidget(btn)

    def _on_cancel(self) -> None:
        self._cancelled = True
        self.reject()

    @property
    def cancelled(self) -> bool:
        """True if the user cancelled."""
        return self._cancelled

    def update_progress(self, value: int, message: str = "") -> None:
        """Update progress bar value and optional message."""
        self._bar.setValue(value)
        if message:
            self._label.setText(message)

    def set_message(self, message: str) -> None:
        """Set the status message label."""
        self._label.setText(message)

    def finish(self) -> None:
        """Close the dialog."""
        self.accept()


class ProgressContext:
    """Context manager wrapping a ProgressDialog (stub).

    Example::

        with ProgressContext(parent, title="Saving...") as ctx:
            ctx.update(50, "Halfway done")
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        title: str = "Processing...",
        maximum: int = 100,
    ) -> None:
        self._dlg = ProgressDialog(parent, title=title, maximum=maximum)

    def __enter__(self) -> 'ProgressContext':
        self._dlg.show()
        return self

    def __exit__(self, *_: Any) -> None:
        self._dlg.finish()

    def update(self, value: int, message: str = "") -> None:
        """Update progress."""
        self._dlg.update_progress(value, message)

    @property
    def cancelled(self) -> bool:
        return self._dlg.cancelled


class ThreadedProgressOperation:
    """Run a callable in a thread with progress reporting (stub).

    Example::

        op = ThreadedProgressOperation(parent, my_func, args=(1, 2))
        result = op.run()
    """

    def __init__(
        self,
        parent: Optional[QWidget],
        func: Callable,
        args: tuple = (),
        kwargs: Optional[dict] = None,
        title: str = "Processing...",
    ) -> None:
        self._parent = parent
        self._func = func
        self._args = args
        self._kwargs = kwargs or {}
        self._title = title
        self._result: Any = None
        self._error: Optional[Exception] = None

    def run(self) -> Any:
        """Execute the operation (blocking)."""
        dlg = ProgressDialog(
            self._parent, title=self._title, maximum=0, cancellable=False
        )
        dlg.show()

        def _run() -> None:
            try:
                self._result = self._func(*self._args, **self._kwargs)
            except Exception as exc:
                self._error = exc
            finally:
                dlg.accept()

        t = threading.Thread(target=_run, daemon=True)
        t.start()
        dlg.exec()
        t.join(timeout=5)

        if self._error:
            raise self._error
        return self._result


def show_progress_for_operation(
    parent: Optional[QWidget],
    func: Callable,
    *args: Any,
    title: str = "Processing...",
    **kwargs: Any,
) -> Any:
    """Run *func* with a progress dialog and return its result.

    Args:
        parent: Parent widget.
        func: Callable to run.
        *args: Positional arguments for *func*.
        title: Dialog title.
        **kwargs: Keyword arguments for *func*.

    Returns:
        Whatever *func* returns.
    """
    op = ThreadedProgressOperation(parent, func, args=args, kwargs=kwargs, title=title)
    return op.run()


def create_progress_dialog(
    parent: Optional[QWidget] = None,
    title: str = "Processing...",
    message: str = "Please wait...",
    maximum: int = 100,
    cancellable: bool = True,
) -> ProgressDialog:
    """Factory helper to create a ProgressDialog.

    Args:
        parent: Parent widget.
        title: Dialog title.
        message: Initial message.
        maximum: Progress bar maximum.
        cancellable: Whether to show Cancel button.

    Returns:
        ProgressDialog: Configured (but not shown) dialog.
    """
    return ProgressDialog(
        parent,
        title=title,
        message=message,
        maximum=maximum,
        cancellable=cancellable,
    )
