import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from math import sqrt
from statistics import fmean, pstdev

from app.schemas.telemetry import ReceivedTelemetry


class TelemetryStore:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.connection() as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS telemetry (
                  id INTEGER PRIMARY KEY AUTOINCREMENT, run TEXT, asset TEXT, sensor TEXT,
                  seq INTEGER, event_time TEXT, ingested TEXT, payload TEXT,
                  UNIQUE(run, asset, sensor, seq)
                );
                CREATE INDEX IF NOT EXISTS telemetry_sensor_time
                  ON telemetry(asset, sensor, event_time, id);
                CREATE INDEX IF NOT EXISTS telemetry_ingested ON telemetry(ingested);
                CREATE TABLE IF NOT EXISTS assets (id TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, provenance TEXT);
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        try:
            with db:
                yield db
        finally:
            db.close()

    def write(self, records):
        added = 0
        with self.connection() as db:
            for record in records:
                event = record.event
                inserted = db.execute(
                    """INSERT OR IGNORE INTO telemetry
                       (run,asset,sensor,seq,event_time,ingested,payload) VALUES (?,?,?,?,?,?,?)""",
                    (
                        event.run_id,
                        event.asset_id,
                        event.sensor_id,
                        event.sequence,
                        event.event_time.isoformat(timespec="microseconds"),
                        record.ingested_at.isoformat(timespec="microseconds"),
                        record.model_dump_json(),
                    ),
                ).rowcount
                if inserted:
                    db.execute("INSERT OR IGNORE INTO assets VALUES (?)", (event.asset_id,))
                    db.execute(
                        "INSERT OR IGNORE INTO runs VALUES (?,?)", (event.run_id, event.provenance)
                    )
                added += inserted
        return added

    def query(self, asset, sensor, minutes=60, limit=500, before=None):
        cutoff = (datetime.now(UTC) - timedelta(minutes=minutes)).isoformat(timespec="microseconds")
        with self.connection() as db:
            params = [asset, sensor, cutoff]
            cursor = ""
            if before:
                timestamp, identifier = before.rsplit("/", 1)
                cursor = " AND (event_time, id) < (?, ?)"
                params.extend([timestamp, int(identifier)])
            params.append(limit + 1)
            rows = db.execute(
                "SELECT id,event_time,payload FROM telemetry WHERE asset=? AND sensor=? "
                "AND event_time>=?" + cursor + " ORDER BY event_time DESC,id DESC LIMIT ?",
                params,
            ).fetchall()
        page = rows[:limit]
        next_page = f"{page[-1][1]}/{page[-1][0]}" if len(rows) > limit else None
        return [ReceivedTelemetry.model_validate_json(row[2]) for row in reversed(page)], next_page

    def runs(self):
        with self.connection() as db:
            return [
                {"run_id": row[0], "provenance": row[1]}
                for row in db.execute(
                    "SELECT id,provenance FROM runs ORDER BY rowid DESC LIMIT 100"
                )
            ]

    def prune(self, days):
        cutoff = (datetime.now(UTC) - timedelta(days=days)).isoformat(timespec="microseconds")
        with self.connection() as db:
            db.execute("DELETE FROM telemetry WHERE ingested<?", (cutoff,))


def statistics(records):
    observed = [(r.event.event_time, r.event.value) for r in records if r.event.value is not None]
    if not observed:
        return {"count": 0, "missing": len(records)}
    times, values = zip(*observed, strict=True)
    seconds = [(stamp - times[0]).total_seconds() for stamp in times]
    mean, center = fmean(values), fmean(seconds)
    variance = sum((t - center) ** 2 for t in seconds)
    peak = max(map(abs, values))
    rms = sqrt(fmean(v * v for v in values))
    ema = values[0]
    for value in values[1:]:
        ema = 0.2 * value + 0.8 * ema
    return {
        "count": len(values),
        "missing": len(records) - len(values),
        "mean": mean,
        "std": pstdev(values),
        "min": min(values),
        "max": max(values),
        "ema": ema,
        "rate": (values[-1] - values[0]) / seconds[-1] if seconds[-1] else None,
        "trend": sum((t - center) * (v - mean) for t, v in zip(seconds, values, strict=True))
        / variance
        if variance
        else None,
        "rms": rms,
        "peak_to_peak": max(values) - min(values),
        "crest_factor": peak / rms if rms else None,
    }
