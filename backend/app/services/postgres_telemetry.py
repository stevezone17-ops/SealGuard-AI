from uuid import UUID

from sqlalchemy import and_, select, update
from sqlalchemy.dialects.postgresql import insert

from app.core.schema import alert_events, alerts, assets, runs, sensors, snapshots, telemetry


class PostgresTelemetry:
    def __init__(self, database, workspace_id, allowed_assets=None):
        self.database = database
        self.workspace_id = workspace_id
        self.allowed_assets = allowed_assets

    def _ensure(self, conn, table, values, index):
        values = {"workspace_id": self.workspace_id, **values}
        statement = insert(table).values(**values).on_conflict_do_nothing(index_elements=index)
        identifier = conn.scalar(statement.returning(table.c.id))
        if identifier is not None:
            return identifier
        return conn.scalar(
            select(table.c.id).where(and_(*(item == values[item.name] for item in index)))
        )

    def write(self, records):
        inserted = 0
        asset_ids, run_ids, sensor_ids = {}, {}, {}
        with self.database.engine.begin() as conn:
            for record in records:
                event = record.event
                if self.allowed_assets is not None and event.asset_id not in self.allowed_assets:
                    raise ValueError("Asset is outside the configured ingestion mapping")
                if event.asset_id not in asset_ids:
                    asset_ids[event.asset_id] = self._ensure(
                        conn,
                        assets,
                        {"external_id": event.asset_id, "name": event.asset_id},
                        [assets.c.workspace_id, assets.c.external_id],
                    )
                asset_id = asset_ids[event.asset_id]
                if event.run_id not in run_ids:
                    run_ids[event.run_id] = self._ensure(
                        conn,
                        runs,
                        {"external_id": event.run_id, "provenance": event.provenance},
                        [runs.c.workspace_id, runs.c.external_id],
                    )
                sensor = (asset_id, event.sensor_id)
                if sensor not in sensor_ids:
                    sensor_ids[sensor] = self._ensure(
                        conn,
                        sensors,
                        {"asset_id": asset_id, "code": event.sensor_id, "unit": event.unit},
                        [sensors.c.workspace_id, sensors.c.asset_id, sensors.c.code],
                    )
                added = conn.scalar(
                    insert(telemetry)
                    .values(
                        workspace_id=self.workspace_id,
                        asset_id=asset_id,
                        sensor_id=sensor_ids[sensor],
                        run_id=run_ids[event.run_id],
                        sequence=event.sequence,
                        event_time=event.event_time,
                        ingested_at=record.ingested_at,
                        unit=event.unit,
                        quality=event.quality,
                        provenance=event.provenance,
                        value=event.value,
                        sample_hz=event.sample_hz,
                    )
                    .on_conflict_do_nothing(constraint="uq_telemetry_event")
                    .returning(telemetry.c.id)
                )
                inserted += added is not None
        return inserted

    def persist_monitor(self, states, incidents):
        with self.database.engine.begin() as conn:
            identities = dict(
                conn.execute(
                    select(assets.c.external_id, assets.c.id).where(
                        assets.c.workspace_id == self.workspace_id
                    )
                ).all()
            )
            for key, state in states.items():
                if key in identities:
                    conn.execute(
                        snapshots.insert().values(
                            workspace_id=self.workspace_id, asset_id=identities[key], snapshot=state
                        )
                    )
            for incident in incidents:
                asset_id = identities.get(incident["asset_id"])
                if asset_id is None:
                    continue
                identifier = UUID(incident["id"])
                evidence = {
                    key: value.isoformat() if hasattr(value, "isoformat") else value
                    for key, value in incident.items()
                    if key != "acknowledged"
                }
                created = conn.scalar(
                    insert(alerts)
                    .values(
                        id=identifier,
                        workspace_id=self.workspace_id,
                        asset_id=asset_id,
                        rule=incident["rule"],
                        state="open",
                        evidence=evidence,
                    )
                    .on_conflict_do_nothing(index_elements=[alerts.c.id])
                    .returning(alerts.c.id)
                )
                if created:
                    conn.execute(
                        alert_events.insert().values(
                            workspace_id=self.workspace_id,
                            alert_id=identifier,
                            action="opened",
                            details=evidence,
                        )
                    )
                # Unique source keys make repeated monitor flushes idempotent.
                for index, change in enumerate(incident.get("priority_history", [])):
                    conn.execute(
                        insert(alert_events)
                        .values(
                            workspace_id=self.workspace_id,
                            alert_id=identifier,
                            action="escalated",
                            source_key=f"lifecycle-v1-{index}",
                            details=change,
                        )
                        .on_conflict_do_nothing(constraint="uq_alert_event_source")
                    )
                conn.execute(
                    update(alerts)
                    .where(alerts.c.id == identifier, alerts.c.workspace_id == self.workspace_id)
                    .values(evidence=evidence)
                )
                if incident["resolved_at"]:
                    changed = conn.scalar(
                        update(alerts)
                        .where(
                            alerts.c.id == identifier,
                            alerts.c.workspace_id == self.workspace_id,
                            alerts.c.state != "resolved",
                        )
                        .values(
                            state="resolved", evidence=evidence, resolved_at=incident["resolved_at"]
                        )
                        .returning(alerts.c.id)
                    )
                    if changed:
                        conn.execute(
                            alert_events.insert().values(
                                workspace_id=self.workspace_id,
                                alert_id=identifier,
                                action="resolved",
                                details=evidence,
                            )
                        )
