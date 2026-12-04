"""여러 프로세스가 떠도 알림 주기를 한 번만 실행하는 SQLite 저장소."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path


class ScheduleStore:
    def __init__(self, path: Path):
        self.conn = sqlite3.connect(path, timeout=5)
        self.conn.execute("PRAGMA busy_timeout = 5000")
        self.conn.execute("CREATE TABLE IF NOT EXISTS schedule (id INTEGER PRIMARY KEY, last_fired TEXT)")
        self.conn.commit()

    def claim_due(self, now: datetime, interval: timedelta) -> bool:
        """주기가 지났을 때 한 프로세스만 알림 권한을 점유한다."""
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            row = self.conn.execute("SELECT last_fired FROM schedule WHERE id = 1").fetchone()
            last = datetime.fromisoformat(row[0]) if row else None
            if last is not None and now - last < interval:
                self.conn.rollback()
                return False
            self.conn.execute(
                "INSERT INTO schedule(id, last_fired) VALUES (1, ?) "
                "ON CONFLICT(id) DO UPDATE SET last_fired = excluded.last_fired",
                (now.isoformat(timespec="seconds"),),
            )
            self.conn.commit()
            return True
        except Exception:
            self.conn.rollback()
            raise
