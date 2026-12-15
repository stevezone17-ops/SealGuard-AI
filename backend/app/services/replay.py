"""Replay one original hydraulic benchmark cycle, retaining source rates."""

import argparse
import time
from datetime import UTC, datetime, timedelta
from itertools import islice
from pathlib import Path
from uuid import uuid4

from app.schemas.telemetry import SENSORS, Telemetry
from app.services.mqtt import MQTTTransport

CHANNELS = {
    "PS1": ("pressure", 100),
    "EPS1": ("power", 100),
    "FS1": ("flow", 10),
    "TS1": ("fluid_temperature", 1),
    "VS1": ("vibration", 1),
}


def replay(root, cycle, channel, start, run):
    sensor, hz = CHANNELS[channel]
    with (root / f"{channel}.txt").open(encoding="utf-8") as source:
        row = next(islice(source, cycle - 1, cycle), None)
    if row is None:
        raise ValueError("Hydraulic benchmark cycle unavailable")
    values = row.split()
    if len(values) != hz * 60:
        raise ValueError("Unexpected cycle width")
    for sequence, value in enumerate(values):
        yield Telemetry(
            version=1,
            asset_id="hydraulic-999",
            run_id=run,
            sensor_id=sensor,
            unit=SENSORS[sensor][1],
            event_time=start + timedelta(seconds=sequence / hz),
            sequence=sequence,
            sample_hz=hz,
            provenance="uci_hydraulic_replay",
            quality="observed",
            value=float(value),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("channel", choices=CHANNELS)
    parser.add_argument("cycle", type=int, choices=range(1, 2206), metavar="1..2205")
    args = parser.parse_args()
    transport = MQTTTransport()
    try:
        transport.start()
        if not transport.ready.wait(10):
            raise RuntimeError("MQTT publisher unavailable")
        started = time.monotonic()
        count = 0
        for event in replay(args.source, args.cycle, args.channel, datetime.now(UTC), uuid4().hex):
            remaining = started + event.sequence / event.sample_hz - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)
            if not transport.publish(event):
                raise RuntimeError("MQTT failed to enqueue replay event")
            count += 1
        print(f"Enqueued {count} historical benchmark samples")
    finally:
        transport.close()


if __name__ == "__main__":
    main()
