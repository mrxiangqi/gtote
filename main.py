from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app import AppContext
from ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    ctx = AppContext()
    window = MainWindow(
        logger=ctx.logger,
        log_emitter=ctx.log_emitter,
        config_manager=ctx.config_manager,
        settings=ctx.settings,
        drive_service=ctx.drive_service,
        telegram_service=ctx.telegram_service,
        sync_service=ctx.sync_service,
        job_repo=ctx.job_repo,
    )
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
