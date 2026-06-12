import os
import time
from pathlib import Path
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

def cleanup_old_files():
    """
    Deletes files in DOWNLOADS_DIR and SCREENSHOTS_DIR 
    that are older than FILE_RETENTION_MINUTES.
    """
    retention_seconds = settings.FILE_RETENTION_MINUTES * 60
    current_time = time.time()
    
    dirs_to_clean = [settings.DOWNLOADS_DIR, settings.SCREENSHOTS_DIR]
    
    for d in dirs_to_clean:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                try:
                    file_age = current_time - p.stat().st_mtime
                    if file_age > retention_seconds:
                        p.unlink()
                        logger.info(f"Cleaned up old file: {p.name}")
                except Exception as e:
                    logger.error(f"Failed to delete {p.name}: {e}")
