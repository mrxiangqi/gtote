from __future__ import annotations

from datetime import datetime, timedelta

from PySide6.QtCore import QObject, QTimer, Signal


class SchedulerService(QObject):
    tick = Signal(str)
    trigger = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start(1000)
        self.interval_minutes = 30
        self.running = False
        self.next_run: datetime | None = None

    def start(self, interval_minutes: int) -> None:
        self.interval_minutes = interval_minutes
        self.running = True
        self.next_run = datetime.utcnow() + timedelta(minutes=interval_minutes)

    def stop(self) -> None:
        self.running = False
        self.next_run = None

    def _on_tick(self) -> None:
        if not self.running or not self.next_run:
            self.tick.emit("Scheduler đã dừng")
            return
        now = datetime.utcnow()
        if now >= self.next_run:
            self.trigger.emit()
            self.next_run = now + timedelta(minutes=self.interval_minutes)
        remain = max(0, int((self.next_run - now).total_seconds()))
        self.tick.emit(f"Lần chạy kế tiếp sau {remain}s")
