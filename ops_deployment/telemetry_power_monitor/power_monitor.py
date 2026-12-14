"""Evaluator telemetri daya, suhu, dan aturan graceful degradation simpul BPS."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PowerReading:
    battery_pct: float
    power_watts: float
    temp_c: float
    power_source: str  # "grid", "solar", "battery"
    island_mode: bool = False


def evaluate_profile(reading: PowerReading, policy: dict) -> dict:
    thresholds = policy.get("thresholds", {})
    conserve_pct = float(thresholds.get("conserve_battery_pct", 60))
    survival_pct = float(thresholds.get("survival_battery_pct", 30))
    max_temp = float(thresholds.get("max_temp_c", 75.0))
    profiles = policy.get("profiles", {})

    reasons = []
    if reading.temp_c >= max_temp:
        reasons.append(f"suhu {reading.temp_c:.1f}C >= batas {max_temp:.1f}C")
    if reading.battery_pct < survival_pct:
        reasons.append(f"baterai {reading.battery_pct:.1f}% < {survival_pct:.1f}%")
    if reading.island_mode and reading.power_source != "grid":
        reasons.append("island_mode aktif tanpa catu grid")

    if reading.battery_pct < survival_pct or reading.temp_c >= max_temp:
        mode = "SURVIVAL_ISLAND" if reading.island_mode or reading.battery_pct < survival_pct else "CONSERVE"
    elif reading.battery_pct < conserve_pct or reading.island_mode:
        mode = "CONSERVE"
        if reading.battery_pct < conserve_pct:
            reasons.append(f"baterai {reading.battery_pct:.1f}% < {conserve_pct:.1f}%")
    else:
        mode = "NORMAL"
        reasons.append("daya dan suhu dalam batas normal")

    return {
        "node_id": policy.get("node_id", "unknown-node"),
        "zone": policy.get("zone", "unknown-zone"),
        "tier": policy.get("tier", "unknown-tier"),
        "reading": vars(reading),
        "selected_mode": mode,
        "profile_config": profiles.get(mode, {}),
        "reasons": reasons,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simulasi evaluasi telemetri daya dan graceful degradation BPS."
    )
    parser.add_argument(
        "--policy",
        type=Path,
        default=Path("ops_deployment/telemetry_power_monitor/telemetry_policy.example.json"),
        help="Path berkas kebijakan telemetri daya.",
    )
    parser.add_argument("--battery", type=float, required=True, help="Persentase baterai (0-100).")
    parser.add_argument("--watts", type=float, default=8.5, help="Konsumsi daya saat ini (Watt).")
    parser.add_argument("--temp", type=float, default=48.0, help="Suhu simpul (Celsius).")
    parser.add_argument(
        "--source",
        choices=["grid", "solar", "battery"],
        default="battery",
        help="Sumber daya aktif.",
    )
    parser.add_argument(
        "--island-mode",
        action="store_true",
        help="Aktifkan status island-mode (terputus dari jaringan hulu).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ops_deployment/telemetry_power_monitor/last_status.json"),
        help="Path keluaran status evaluasi.",
    )
    args = parser.parse_args()

    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    reading = PowerReading(
        battery_pct=args.battery,
        power_watts=args.watts,
        temp_c=args.temp,
        power_source=args.source,
        island_mode=args.island_mode,
    )
    decision = evaluate_profile(reading, policy)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(decision, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[POWER] Node={decision['node_id']} | Mode={decision['selected_mode']}")
    print(f"[POWER] Alasan: {'; '.join(decision['reasons'])}")
    print(f"[POWER] Profil: {json.dumps(decision['profile_config'], ensure_ascii=False)}")
    print(f"[POWER] Status tersimpan di: {args.output}")


if __name__ == "__main__":
    main()