"""
Batch Operations System for ProjectBudgetinator.

Non-GUI data classes and the BatchProcessor engine are fully implemented.
BatchOperationsDialog is a PyQt6 stub; full UI deferred to M10.
"""
import os
import threading
import queue
import time
import logging
from typing import List, Dict, Callable, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from PyQt6.QtWidgets import QDialog, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt

from logger import get_structured_logger, LogContext
from utils.error_handler import ExceptionHandler


logger = get_structured_logger("gui.batch_operations")
exception_handler = ExceptionHandler()


class OperationType(Enum):
    """Types of batch operations."""
    VALIDATE_FILES = "validate_files"
    ADD_PARTNERS = "add_partners"
    ADD_WORKPACKAGES = "add_workpackages"
    CONVERT_FORMAT = "convert_format"
    BACKUP_FILES = "backup_files"
    CUSTOM_OPERATION = "custom_operation"


class OperationStatus(Enum):
    """Status of batch operations."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BatchOperation:
    """Represents a single operation in a batch."""
    id: str
    operation_type: OperationType
    file_path: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    status: OperationStatus = OperationStatus.PENDING
    result: Optional[Any] = None
    error_message: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    priority: int = 0


@dataclass
class BatchResult:
    """Results of a batch operation."""
    total_operations: int
    completed: int
    failed: int
    cancelled: int
    total_time: float
    operations: List[BatchOperation]

    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage."""
        if self.total_operations == 0:
            return 0.0
        return (self.completed / self.total_operations) * 100


class OperationQueue:
    """Thread-safe operation queue with prioritization."""

    def __init__(self) -> None:
        self._queue: queue.PriorityQueue = queue.PriorityQueue()
        self._operations: Dict[str, BatchOperation] = {}
        self._lock = threading.Lock()
        self._counter = 0

    def add_operation(self, operation: BatchOperation) -> None:
        """Add operation to queue."""
        with self._lock:
            priority_item = (-operation.priority, self._counter, operation)
            self._queue.put(priority_item)
            self._operations[operation.id] = operation
            self._counter += 1
        logger.info(
            "Operation added to queue",
            operation_id=operation.id,
            operation_type=operation.operation_type.value,
            priority=operation.priority,
        )

    def get_operation(self, timeout=None) -> Optional[BatchOperation]:
        """Get next operation from queue."""
        try:
            _, _, operation = self._queue.get(timeout=timeout)
            return operation
        except queue.Empty:
            return None

    def remove_operation(self, operation_id: str) -> bool:
        """Remove operation from tracking."""
        with self._lock:
            if operation_id in self._operations:
                del self._operations[operation_id]
                return True
            return False

    def get_pending_operations(self) -> List[BatchOperation]:
        """Get list of pending operations."""
        with self._lock:
            return [op for op in self._operations.values()
                    if op.status == OperationStatus.PENDING]

    def size(self) -> int:
        """Get queue size."""
        return self._queue.qsize()

    def clear(self) -> None:
        """Clear all operations."""
        with self._lock:
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break
            self._operations.clear()


class BatchProcessor:
    """Main batch processing engine (fully implemented)."""

    def __init__(self, max_workers: int = 1) -> None:
        self.max_workers = max_workers
        self.operation_queue = OperationQueue()
        self.is_running = False
        self.workers: List[threading.Thread] = []
        self.operation_handlers: Dict[OperationType, Callable] = {}
        self.progress_callback: Optional[Callable] = None
        self.completion_callback: Optional[Callable] = None
        self.error_callback: Optional[Callable] = None
        self.start_time: Optional[float] = None
        self.total_operations = 0
        self.completed_operations = 0
        self.failed_operations = 0
        self.cancelled_operations = 0
        logger.info("Batch processor initialized", max_workers=max_workers)

    def register_operation_handler(
        self, operation_type: OperationType, handler: Callable
    ) -> None:
        """Register handler for specific operation type."""
        self.operation_handlers[operation_type] = handler

    def add_operation(self, operation: BatchOperation) -> None:
        """Add operation to processing queue."""
        if operation.operation_type not in self.operation_handlers:
            raise ValueError(
                f"No handler registered for {operation.operation_type}"
            )
        self.operation_queue.add_operation(operation)
        self.total_operations += 1

    def start_processing(self) -> None:
        """Start batch processing."""
        if self.is_running:
            logger.warning("Batch processor already running")
            return
        self.is_running = True
        self.start_time = time.time()
        for i in range(self.max_workers):
            worker = threading.Thread(
                target=self._worker_thread,
                name=f"BatchWorker-{i + 1}",
                daemon=True,
            )
            worker.start()
            self.workers.append(worker)

    def stop_processing(self) -> None:
        """Stop batch processing."""
        self.is_running = False

    def _worker_thread(self) -> None:
        worker_name = threading.current_thread().name
        while self.is_running:
            operation = self.operation_queue.get_operation(timeout=1.0)
            if operation is None:
                continue
            self._process_operation(operation)
            done = (
                self.completed_operations
                + self.failed_operations
                + self.cancelled_operations
            )
            if done >= self.total_operations:
                self._finish_processing()
                break

    def _process_operation(self, operation: BatchOperation) -> None:
        operation.status = OperationStatus.IN_PROGRESS
        operation.start_time = time.time()
        try:
            handler = self.operation_handlers[operation.operation_type]
            operation.result = handler(operation)
            operation.status = OperationStatus.COMPLETED
            self.completed_operations += 1
        except Exception as e:
            operation.status = OperationStatus.FAILED
            operation.error_message = str(e)
            self.failed_operations += 1
            if self.error_callback:
                self.error_callback(operation, e)
        finally:
            operation.end_time = time.time()
            self.operation_queue.remove_operation(operation.id)
            if self.progress_callback:
                self.progress_callback(self._get_progress_info())

    def _finish_processing(self) -> None:
        self.is_running = False
        total_time = time.time() - (self.start_time or time.time())
        result = BatchResult(
            total_operations=self.total_operations,
            completed=self.completed_operations,
            failed=self.failed_operations,
            cancelled=self.cancelled_operations,
            total_time=total_time,
            operations=[],
        )
        if self.completion_callback:
            self.completion_callback(result)

    def _get_progress_info(self) -> Dict[str, Any]:
        total = self.total_operations
        processed = (
            self.completed_operations
            + self.failed_operations
            + self.cancelled_operations
        )
        return {
            "total": total,
            "processed": processed,
            "completed": self.completed_operations,
            "failed": self.failed_operations,
            "cancelled": self.cancelled_operations,
            "percentage": (processed / total * 100) if total > 0 else 0,
            "pending": self.operation_queue.size(),
        }


class BatchOperationsDialog(QDialog):
    """Batch operations dialog (PyQt6 stub — full UI in M10).

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Batch Operations")
        self.resize(800, 600)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "Batch Operations UI — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logging.getLogger(__name__).warning(
            "BatchOperationsDialog: full implementation deferred to M10"
        )
