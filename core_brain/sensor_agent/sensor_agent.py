"""Agen sensor simpul BPS: menyatukan telemetri daya dan konteks kebijakan aktif."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class NodeSensorSnapshot:
    node_id: str
    zone: str
    tier: str
    power_mode: str
    battery_pct: float
    temp_c: float
    power_source: str
    island_mode: bool
    policy_layers_detected: list[str]
    reasons: list[str]


def detect_policy_layers(policies_dir: Path) -> list[str]:
    """Mendeteksi lapisan kebijakan yang tersedia di direktori policies/."""
    expected_layers = [
        "01_universal_baseline",
        "02_national_regulatory",
        "03_geo_cultural_customary",
        "04_household_profile_schema",
    ]
    found: list[str] = []
    for layer in expected_layers:
        layer_path = policies_dir / layer
        if layer_path.exists() and any(
            p.suffix in {".yaml", ".yml", ".json"} for p in layer_path.rglob("*")
        ):
            found.append(layer)
    return found


def build_snapshot(
    power_status: dict,
    policies_dir: Path = Path("policies"),
) -> NodeSensorSnapshot:
    """Membentuk snapshot normalisasi simpul dari keluaran power_monitor / telemetri."""
    reading = power_status.get("reading", {})
    return NodeSensorSnapshot(
        node_id=str(power_status.get("node_id", "unknown-node")),
        zone=str(power_status.get("zone", "unknown-zone")),
        tier=str(power_status.get("tier", "unknown-tier")),
        power_mode=str(power_status.get("selected_mode", "CONSERVE")),
        battery_pct=float(reading.get("battery_pct", 0.0)),
        temp_c=float(reading.get("temp_c", 0.0)),
        power_source=str(reading.get("power_source", "battery")),
        island_mode=bool(reading.get("island_mode", False)),
        policy_layers_detected=detect_policy_layers(policies_dir),
        reasons=list(power_status.get("reasons", [])),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Normalisasi status sensor simpul BPS dari telemetri daya dan kebijakan."
    )
    parser.add_argument(
        "--power-status",
        type=Path,
        default=Path("ops_deployment/telemetry_power_monitor/last_status.json"),
        help="Path berkas status terakhir dari power_monitor.py.",
    )
    parser.add_argument(
        "--policies-dir",
        type=Path,
        default=Path("policies"),
        help="Direktori induk lapisan kebijakan.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("core_brain/sensor_agent/latest_snapshot.json"),
        help="Path keluaran snapshot sensor simpul.",
    )
    args = parser.parse_args()

    power_data = json.loads(args.power_status.read_text(encoding="utf-8"))
    snapshot = build_snapshot(power_data, policies_dir=args.policies_dir)

    payload = {
        "node_id": snapshot.node_id,
        "zone": snapshot.zone,
        "tier": snapshot.tier,
        "power_mode": snapshot.power_mode,
        "battery_pct": snapshot.battery_pct,
        "temp_c": snapshot.temp_c,
        "power_source": snapshot.power_source,
        "island_mode": snapshot.island_mode,
        "policy_layers_detected": snapshot.policy_layers_detected,
        "reasons": snapshot.reasons,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(
        f"[SENSOR] Node={snapshot.node_id} | Mode={snapshot.power_mode} | "
        f"Layers={len(snapshot.policy_layers_detected)}/4"
    )
    print(f"[SENSOR] Snapshot tersimpan di: {args.output}")


if __name__ == "__main__":
    main()