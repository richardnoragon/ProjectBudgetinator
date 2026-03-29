"""
GUI window lifecycle management for PyQt6.

Provides :class:`WindowLifecycleManager`, :class:`BaseDialog`,
:class:`WeakCallbackManager`, and :func:`force_gui_cleanup`.
"""
import gc
import atexit
import logging
import threading
import weakref
from abc import ABC
from typing import Any, Callable, Dict, List, Optional

from PyQt6.QtWidgets import QDialog, QWidget
from PyQt6.QtCore import Qt

logger = logging.getLogger(__name__)


class WindowLifecycleManager:
    """Centralised manager for QDialog/QWidget lifecycle.

    Ensures proper clean-up, prevents memory leaks, and manages
    window references with weak references.

    Example::

        wm = WindowLifecycleManager()
        wm.register_window("prefs", dlg)
    """

    def __init__(self) -> None:
        self._open_windows: Dict[str, weakref.ReferenceType] = {}
        self._cleanup_callbacks: Dict[str, List[Callable]] = {}
        self._window_metadata: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

    def register_window(
        self,
        window_id: str,
        window: QWidget,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Register *window* for lifecycle management.

        Args:
            window_id: Unique identifier for the window.
            window: The QWidget/QDialog to manage.
            metadata: Optional metadata dict.
        """
        with self._lock:
            self._open_windows[window_id] = weakref.ref(
                window, self._on_window_destroyed
            )
            self._window_metadata[window_id] = metadata or {}
            self._cleanup_callbacks[window_id] = []
        logger.debug('Registered window: %s', window_id)

    def add_cleanup_callback(
        self, window_id: str, callback: Callable
    ) -> None:
        """Add a cleanup callback for when *window_id* is destroyed.

        Args:
            window_id: Window identifier.
            callback: Callable to invoke on cleanup.
        """
        with self._lock:
            if window_id in self._cleanup_callbacks:
                self._cleanup_callbacks[window_id].append(callback)

    def close_window(self, window_id: str) -> bool:
        """Close and clean up a specific window.

        Args:
            window_id: Window identifier.

        Returns:
            bool: True if the window was closed.
        """
        with self._lock:
            if window_id not in self._open_windows:
                return False
            window_ref = self._open_windows[window_id]
            window = window_ref()
            if window is not None:
                try:
                    for cb in self._cleanup_callbacks.get(window_id, []):
                        try:
                            cb()
                        except Exception as exc:
                            logger.error('Cleanup callback error: %s', exc)
                    window.close()
                except Exception as exc:
                    logger.error('Error closing window %s: %s', window_id, exc)
                    return False
            self._cleanup_references(window_id)
            return True

    def close_all_windows(self) -> int:
        """Close all managed windows and return count closed."""
        closed = 0
        with self._lock:
            for wid in list(self._open_windows):
                if self.close_window(wid):
                    closed += 1
        logger.info('Closed %d windows', closed)
        return closed

    def get_window(self, window_id: str) -> Optional[QWidget]:
        """Return the live window for *window_id* or None."""
        with self._lock:
            if window_id not in self._open_windows:
                return None
            window = self._open_windows[window_id]()
            if window is not None:
                return window
            self._cleanup_references(window_id)
            return None

    def get_open_windows(self) -> List[str]:
        """Return IDs of currently visible windows."""
        with self._lock:
            active = []
            for wid, ref in list(self._open_windows.items()):
                if ref() is not None:
                    active.append(wid)
                else:
                    self._cleanup_references(wid)
            return active

    def _on_window_destroyed(
        self, window_ref: weakref.ReferenceType
    ) -> None:
        with self._lock:
            for wid, ref in list(self._open_windows.items()):
                if ref is window_ref:
                    self._cleanup_references(wid)
                    break

    def _cleanup_references(self, window_id: str) -> None:
        self._open_windows.pop(window_id, None)
        self._cleanup_callbacks.pop(window_id, None)
        self._window_metadata.pop(window_id, None)

    def get_memory_stats(self) -> Dict[str, Any]:
        """Return memory statistics for managed windows."""
        with self._lock:
            return {
                "total_windows": len(self.get_open_windows()),
                "registered_windows": len(self._open_windows),
                "cleanup_callbacks": sum(
                    len(cbs) for cbs in self._cleanup_callbacks.values()
                ),
            }


window_manager = WindowLifecycleManager()


class BaseDialog(QDialog, ABC):
    """Base dialog with automatic lifecycle management.

    Args:
        parent: Parent widget.
        title: Dialog title.
        window_id: Unique id (auto-generated when None).
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        title: str = "",
        window_id: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(parent, **kwargs)
        self.setWindowTitle(title)
        self.window_id = window_id or f"{self.__class__.__name__}_{id(self)}"
        window_manager.register_window(self.window_id, self)
        window_manager.add_cleanup_callback(self.window_id, self._on_cleanup)

    def _on_cleanup(self) -> None:
        """Override for custom cleanup logic."""

    def close(self) -> None:  # type: ignore[override]
        """Close the dialog via the lifecycle manager."""
        window_manager.close_window(self.window_id)

    def show_modal(self) -> Any:
        """Show modally and return the dialog result.

        Returns:
            Any: ``self.result`` if set, else None.
        """
        self.exec()
        return getattr(self, '_result', None)


class WeakCallbackManager:
    """Manager for weak-reference callbacks.

    Ensures callbacks do not prevent garbage collection of their
    owning objects.

    Example::

        wcm = WeakCallbackManager()
        wcm.register_callback("save", obj.on_save)
        wcm.execute_callback("save", data)
    """

    def __init__(self) -> None:
        self._callbacks: Dict[str, Any] = {}

    def register_callback(
        self, callback_id: str, callback: Callable
    ) -> None:
        """Register *callback* under *callback_id*.

        Args:
            callback_id: Unique identifier.
            callback: The callable to register (bound method or function).
        """
        if hasattr(callback, '__self__'):
            self._callbacks[callback_id] = weakref.WeakMethod(callback)
        else:
            self._callbacks[callback_id] = weakref.ref(callback)

    def execute_callback(
        self, callback_id: str, *args: Any, **kwargs: Any
    ) -> bool:
        """Execute callback if its target is still alive.

        Args:
            callback_id: Callback identifier.
            *args: Positional arguments.
            **kwargs: Keyword arguments.

        Returns:
            bool: True if the callback was called.
        """
        ref = self._callbacks.get(callback_id)
        if ref is None:
            return False
        cb = ref()
        if cb is None:
            del self._callbacks[callback_id]
            return False
        try:
            cb(*args, **kwargs)
            return True
        except Exception as exc:
            logger.error('Callback error: %s', exc)
            return False

    def cleanup_expired_callbacks(self) -> int:
        """Remove expired callbacks and return count removed."""
        expired = [cid for cid, ref in self._callbacks.items() if ref() is None]
        for cid in expired:
            del self._callbacks[cid]
        return len(expired)


weak_callback_manager = WeakCallbackManager()


def force_gui_cleanup() -> None:
    """Force clean-up of all GUI resources; call on app exit."""
    closed = window_manager.close_all_windows()
    cleaned = weak_callback_manager.cleanup_expired_callbacks()
    gc.collect()
    logger.info('GUI cleanup: %d windows closed, %d callbacks cleaned', closed, cleaned)


atexit.register(force_gui_cleanup)
