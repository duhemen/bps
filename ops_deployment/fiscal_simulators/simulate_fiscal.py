"""Simulasi awal CAPEX, OPEX, spares pool, dan distribusi simpul BPS."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List


@dataclass(frozen=True)
class TierSpec:
    tier_id: str
    label: str
    active_nodes: int
    capex_per_node_idr: float
    install_per_node_idr: float
    opex_annual_per_node_idr: float
    include_in_spares: bool = True


DEFAULT_TIERS: List[TierSpec] = [
    TierSpec(
        tier_id="tier1_province",
        label="Tier 1 - Klaster Provinsi",
        active_nodes=38,
        capex_per_node_idr=250_000_000,
        install_per_node_idr=25_000_000,
        opex_annual_per_node_idr=48_000_000,
        include_in_spares=True,
    ),
    TierSpec(
        tier_id="tier2_regency",
        label="Tier 2 - Simpul Kab/Kota",
        active_nodes=514,
        capex_per_node_idr=45_000_000,
        install_per_node_idr=5_000_000,
        opex_annual_per_node_idr=12_000_000,
        include_in_spares=True,
    ),
    TierSpec(
        tier_id="tier3_district",
        label="Tier 3 - Edge Kecamatan",
        active_nodes=7288,
        capex_per_node_idr=12_000_000,
        install_per_node_idr=2_000_000,
        opex_annual_per_node_idr=3_600_000,
        include_in_spares=True,
    ),
    TierSpec(
        tier_id="tier4_village",
        label="Tier 4 - Gateway Desa/Kelurahan",
        active_nodes=83763,
        capex_per_node_idr=2_500_000,
        install_per_node_idr=500_000,
        opex_annual_per_node_idr=900_000,
        include_in_spares=True,
    ),
    TierSpec(
        tier_id="tier5_byod",
        label="Tier 5 - Relawan BYOD (Subsidi/Kuota)",
        active_nodes=250000,
        capex_per_node_idr=0,
        install_per_node_idr=0,
        opex_annual_per_node_idr=600_000,
        include_in_spares=False,
    ),
]

# Bobot distribusi 7 zona kepulauan (jumlah = 1.00)
DEFAULT_ZONE_WEIGHTS: Dict[str, float] = {
    "zona_sumatera": 0.22,
    "zona_jawa_madura": 0.34,
    "zona_kalimantan": 0.10,
    "zona_sulawesi": 0.12,
    "zona_bali_nusra": 0.08,
    "zona_maluku": 0.06,
    "zona_papua": 0.08,
}


def load_config(config_path: Path | None) -> tuple[List[TierSpec], Dict[str, float]]:
    if config_path is None:
        return DEFAULT_TIERS, DEFAULT_ZONE_WEIGHTS

    data = json.loads(config_path.read_text(encoding="utf-8"))
    tiers = [TierSpec(**item) for item in data.get("tiers", [])] or DEFAULT_TIERS
    zones = data.get("zone_weights") or DEFAULT_ZONE_WEIGHTS

    weight_sum = sum(zones.values())
    if abs(weight_sum - 1.0) > 1e-6:
        raise ValueError(f"Total bobot zona harus 1.0, ditemukan {weight_sum:.6f}")

    return tiers, zones


def simulate(
    tiers: List[TierSpec],
    zone_weights: Dict[str, float],
    spares_ratio: float = 0.15,
    years: int = 5,
    include_tier5: bool = False,
) -> dict:
    active_tiers = [
        t for t in tiers if include_tier5 or t.tier_id != "tier5_byod"
    ]

    tier_rows = []
    total_active = 0
    total_spares = 0
    total_capex = 0.0
    total_annual_opex = 0.0

    for t in active_tiers:
        spares = (
            int((t.active_nodes * spares_ratio + 0.999999) // 1)
            if t.include_in_spares and t.active_nodes > 0
            else 0
        )
        provisioned_units = t.active_nodes + spares

        hardware_capex = provisioned_units * t.capex_per_node_idr
        install_capex = t.active_nodes * t.install_per_node_idr
        tier_capex = hardware_capex + install_capex
        tier_annual_opex = t.active_nodes * t.opex_annual_per_node_idr

        total_active += t.active_nodes
        total_spares += spares
        total_capex += tier_capex
        total_annual_opex += tier_annual_opex

        tier_rows.append(
            {
                "tier_id": t.tier_id,
                "label": t.label,
                "active_nodes": t.active_nodes,
                "spares_nodes": spares,
                "total_provisioned_units": provisioned_units,
                "capex_idr": round(tier_capex, 2),
                "annual_opex_idr": round(tier_annual_opex, 2),
                "multi_year_opex_idr": round(tier_annual_opex * years, 2),
            }
        )

    zone_rows = []
    for zone_name, weight in zone_weights.items():
        zone_active = round(total_active * weight)
        zone_spares = round(total_spares * weight)
        zone_capex = round(total_capex * weight, 2)
        zone_annual_opex = round(total_annual_opex * weight, 2)
        zone_rows.append(
            {
                "zone": zone_name,
                "weight": weight,
                "estimated_active_nodes": zone_active,
                "estimated_spares_nodes": zone_spares,
                "estimated_capex_idr": zone_capex,
                "estimated_annual_opex_idr": zone_annual_opex,
            }
        )

    total_multi_year_opex = total_annual_opex * years
    return {
        "assumptions": {
            "spares_ratio": spares_ratio,
            "simulation_years": years,
            "include_tier5": include_tier5,
        },
        "summary": {
            "total_active_nodes": total_active,
            "total_spares_nodes": total_spares,
            "total_provisioned_units": total_active + total_spares,
            "total_capex_idr": round(total_capex, 2),
            "annual_opex_idr": round(total_annual_opex, 2),
            "total_opex_idr": round(total_multi_year_opex, 2),
            "total_capex_plus_opex_idr": round(total_capex + total_multi_year_opex, 2),
        },
        "by_tier": tier_rows,
        "by_zone": zone_rows,
    }


def format_idr(amount: float) -> str:
    return f"Rp {amount:,.0f}".replace(",", ".")


def print_report(result: dict) -> None:
    s = result["summary"]
    a = result["assumptions"]
    print("=== RINGKASAN SIMULASI FISKAL & INFRASTRUKTUR BPS ===")
    print(f"Spares Pool Ratio : {a['spares_ratio'] * 100:.1f}%")
    print(f"Periode OPEX      : {a['simulation_years']} tahun")
    print(f"Total Simpul Aktif: {s['total_active_nodes']:,}".replace(",", "."))
    print(f"Total Spares Pool : {s['total_spares_nodes']:,}".replace(",", "."))
    print(f"Total CAPEX       : {format_idr(s['total_capex_idr'])}")
    print(f"OPEX / Tahun      : {format_idr(s['annual_opex_idr'])}")
    print(
        f"Total CAPEX + OPEX ({a['simulation_years']} thn): "
        f"{format_idr(s['total_capex_plus_opex_idr'])}"
    )
    print("\n--- Rincian per Tingkatan ---")
    for row in result["by_tier"]:
        print(
            f"* {row['label']}: aktif={row['active_nodes']}, "
            f"spares={row['spares_nodes']}, "
            f"CAPEX={format_idr(row['capex_idr'])}, "
            f"OPEX/thn={format_idr(row['annual_opex_idr'])}"
        )

    print("\n--- Distribusi 7 Zona Kepulauan ---")
    for z in result["by_zone"]:
        print(
            f"* {z['zone']} ({z['weight']*100:.0f}%): "
            f"simpul={z['estimated_active_nodes']}, "
            f"spares={z['estimated_spares_nodes']}, "
            f"CAPEX={format_idr(z['estimated_capex_idr'])}"
        )


def export_outputs(result: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "simulation_summary.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    with (out_dir / "tiers_summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(result["by_tier"][0].keys()))
        writer.writeheader()
        writer.writerows(result["by_tier"])

    with (out_dir / "zones_distribution.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(result["by_zone"][0].keys()))
        writer.writeheader()
        writer.writerows(result["by_zone"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simulasi CAPEX, OPEX, spares pool, dan distribusi zona BPS."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path berkas JSON kustom untuk asumsi tier dan bobot zona.",
    )
    parser.add_argument(
        "--spares-ratio",
        type=float,
        default=0.15,
        help="Rasio cadangan perangkat keras / spares pool (default: 0.15 = 15%%).",
    )
    parser.add_argument(
        "--years",
        type=int,
        default=5,
        help="Jumlah tahun proyeksi OPEX (default: 5).",
    )
    parser.add_argument(
        "--include-tier5",
        action="store_true",
        help="Sertakan estimasi insentif/kuota relawan Tier 5 (BYOD).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("ops_deployment/fiscal_simulators/output"),
        help="Direktori keluaran JSON dan CSV.",
    )
    args = parser.parse_args()

    tiers, zones = load_config(args.config)
    result = simulate(
        tiers=tiers,
        zone_weights=zones,
        spares_ratio=args.spares_ratio,
        years=args.years,
        include_tier5=args.include_tier5,
    )
    print_report(result)
    export_outputs(result, args.output_dir)
    print(f"\nLaporan tersimpan di: {args.output_dir}")


if __name__ == "__main__":
    main()