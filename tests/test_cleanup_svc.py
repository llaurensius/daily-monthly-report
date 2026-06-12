import os
import time
from pathlib import Path
from app.services.cleanup_svc import cleanup_old_files
from app.core.config import settings

def test_cleanup_old_files(tmp_path, monkeypatch):
    # Mock settings directories to tmp_path
    monkeypatch.setattr(settings, "DOWNLOADS_DIR", tmp_path / "downloads")
    monkeypatch.setattr(settings, "SCREENSHOTS_DIR", tmp_path / "screenshots")
    monkeypatch.setattr(settings, "FILE_RETENTION_MINUTES", 60)
    
    dl_dir = settings.DOWNLOADS_DIR
    dl_dir.mkdir(parents=True, exist_ok=True)
    
    # Create an old file
    old_file = dl_dir / "old_file.zip"
    old_file.write_text("old")
    old_time = time.time() - (65 * 60) # 65 minutes ago
    os.utime(old_file, (old_time, old_time))
    
    # Create a new file
    new_file = dl_dir / "new_file.zip"
    new_file.write_text("new")
    
    assert old_file.exists()
    assert new_file.exists()
    
    # Run cleanup
    cleanup_old_files()
    
    assert not old_file.exists(), "Old file should be deleted"
    assert new_file.exists(), "New file should be kept"
