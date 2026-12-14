"""Evaluator kepatuhan & benturan aturan lintas 4 lapisan kebijakan (simulasi)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def evaluate_snapshot(snapshot: dict, policies_dir: Path = Path("policies")) -> dict:
    layers_detected = snapshot.get("policy_layers_detected", [])
    power_mode = snapshot.get("power_mode", "CONSERVE")
    island_mode = bool(snapshot.get("island_mode", False))
    zone = snapshot.get("zone", "unknown-zone")

    has_layer_1 = "01_universal_baseline" in layers_detected
    has_layer_2 = "02_national_regulatory" in layers_detected
    has_layer_3 = "03_geo_cultural_customary" in layers_detected
    has_layer_4 = "04_household_profile_schema" in layers_detected

    zone_policy_path = policies_dir / "03_geo_cultural_customary" / zone
    has_zone_policy = zone_policy_path.exists() and any(
        p.suffix in {".yaml", ".yml", ".json"} for p in zone_policy_path.rglob("*")
    )

    findings: list[str] = []
    if not has_layer_1 or not has_layer_2:
        findings.append("Lapisan 1/2 belum lengkap: terapkan batas ketat fail-safe.")
    else:
        findings.append("Lex Superior aktif: Lapisan 1 dan Lapisan 2 melingkupi aturan di bawahnya.")

    if has_layer_3 and has_zone_policy:
        findings.append(f"Subsidiaritas aktif untuk zona '{zone}' di dalam batas lapisan atas.")
    elif has_layer_3:
        findings.append(f"Lapisan 3 terdeteksi, namun berkas spesifik zona '{zone}' belum ditemukan.")

    if has_layer_4:
        findings.append("Profil Lapisan 4 dibatasi agar tidak melonggarkan aturan Lapisan 1-3.")

    if power_mode in {"CONSERVE", "SURVIVAL_ISLAND"} or island_mode:
        escalation = "WATCHDOG_AND_DEGRADED_GUARD"
    else:
        escalation = "STANDARD_AUDIT"

    return {
        "node_id": snapshot.get("node_id", "unknown-node"),
        "zone": zone,
        "tier": snapshot.get("tier", "unknown-tier"),
        "power_mode": power_mode,
        "island_mode": island_mode,
        "layers_complete": len(layers_detected) == 4,
        "zone_policy_present": has_zone_policy,
        "ruling": "COMPLIANT_WITH_CONSTRAINTS" if (has_layer_1 and has_layer_2) else "GUARDED_FALLBACK",
        "escalation_path": escalation,
        "findings": findings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluasi Dewan Hakim (simulasi) terhadap snapshot sensor simpul BPS."
    )
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=Path("core_brain/sensor_agent/latest_snapshot.json"),
        help="Path berkas latest_snapshot.json.",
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
        default=Path("core_brain/judicial_council/latest_ruling.json"),
        help="Path keluaran putusan evaluasi.",
    )
    args = parser.parse_args()

    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    ruling = evaluate_snapshot(snapshot, policies_dir=args.policies_dir)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(ruling, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(
        f"[JUDICIAL] Node={ruling['node_id']} | Ruling={ruling['ruling']} | "
        f"Escalation={ruling['escalation_path']}"
    )
    print(f"[JUDICIAL] Putusan tersimpan di: {args.output}")


if __name__ == "__main__":
    main()