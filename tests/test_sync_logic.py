from datetime import datetime

from models.file_item import FileItem
from services.sync_service import SyncService


class FakeProcessedRepo:
    def __init__(self, existing: set[tuple[str, str | None]]) -> None:
        self.existing = existing

    def exists(self, drive_file_id: str, modified_time: str | None) -> bool:
        return (drive_file_id, modified_time) in self.existing


class Dummy:
    pass


def test_sync_decision_new_only() -> None:
    ts = datetime.utcnow().isoformat()
    files = [
        FileItem(drive_id="1", name="a.txt", mime_type="text/plain", modified_time=datetime.fromisoformat(ts)),
        FileItem(drive_id="2", name="b.txt", mime_type="text/plain", modified_time=datetime.fromisoformat(ts)),
    ]
    repo = FakeProcessedRepo({("1", ts)})
    service = SyncService(logger=Dummy(), drive_service=Dummy(), telegram_service=Dummy(), processed_repo=repo, job_repo=Dummy())

    candidates = service.decide_sync_candidates(files, process_new_only=True)
    assert len(candidates) == 1
    assert candidates[0].drive_id == "2"


def test_sync_decision_all() -> None:
    files = [FileItem(drive_id="1", name="a.txt", mime_type="text/plain")]
    repo = FakeProcessedRepo({("1", None)})
    service = SyncService(logger=Dummy(), drive_service=Dummy(), telegram_service=Dummy(), processed_repo=repo, job_repo=Dummy())
    assert len(service.decide_sync_candidates(files, process_new_only=False)) == 1
