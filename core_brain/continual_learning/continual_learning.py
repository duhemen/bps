"""Modul pembelajaran berkelanjutan untuk mendeteksi concept drift dan usulan penyesuaian kebijakan."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

def analyze_audit_log(log_path: Path, window_hours: int = 24) -> dict:
    """Menganalisis entri log audit dalam jendela waktu tertentu untuk mendeteksi anomali."""
    if not log_path.exists():
        return {"status": "NO_DATA", "message": "Belum ada data audit log."}

    entries = []
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=window_hours)
    
    with log_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            entry = json.loads(line)
            try:
                ts_str = entry["timestamp_utc"]
                if ts_str.endswith("Z"):
                    ts_str = ts_str[:-1] + "+00:00"
                ts = datetime.fromisoformat(ts_str)
                if ts >= cutoff_time:
                    entries.append(entry)
            except (ValueError, KeyError):
                continue

    if not entries:
        return {"status": "NO_RECENT_DATA", "message": f"Tidak ada data dalam {window_hours} jam terakhir."}

    ruling_counts = Counter(entry.get("ruling", "UNKNOWN") for entry in entries)
    power_mode_counts = Counter(entry.get("power_mode", "UNKNOWN") for entry in entries)
    island_mode_count = sum(1 for entry in entries if entry.get("island_mode", False))
    total_entries = len(entries)
    
    drift_detected = False
    recommendations = []
    
    # Aturan deteksi Concept Drift
    conserve_ratio = power_mode_counts.get("CONSERVE", 0) / total_entries
    if conserve_ratio > 0.5:
        drift_detected = True
        recommendations.append(f"Tingkat mode CONSERVE tinggi ({conserve_ratio:.1%}). Pertimbangkan peninjauan ulang kebijakan daya atau pemeriksaan hardware sensor.")
        
    island_ratio = island_mode_count / total_entries
    if island_ratio > 0.3:
        drift_detected = True
        recommendations.append(f"Frekuensi island_mode tinggi ({island_ratio:.1%}). Usulkan evaluasi konektivitas jaringan atau aktivasi kebijakan fallback lokal.")

    watchdog_ratio = ruling_counts.get("COMPLIANT_WITH_CONSTRAINTS", 0) / total_entries
    if watchdog_ratio > 0.4:
        recommendations.append(f"Eskalasi WATCHDOG sering terjadi ({watchdog_ratio:.1%}). Pertimbangkan untuk melonggarkan batas (relaxation delta) pada lapisan kebijakan lokal sesuai konteks Huma Betang.")

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_window_hours": window_hours,
        "total_entries_analyzed": total_entries,
        "ruling_distribution": dict(ruling_counts),
        "power_mode_distribution": dict(power_mode_counts),
        "island_mode_frequency": island_mode_count,
        "drift_detected": drift_detected,
        "recommendations": recommendations
    }

def main() -> None:
    parser = argparse.ArgumentParser(description="Analisis log audit untuk continual learning.")
    parser.add_argument("--log-file", type=Path, default=Path("core_brain/watchdog/audit_log.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("core_brain/continual_learning/learning_report.json"))
    parser.add_argument("--window", type=int, default=24, help="Jendela waktu analisis dalam jam.")
    args = parser.parse_args()

    report = analyze_audit_log(args.log_file, window_hours=args.window)
    
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        
    print(f"[CONTINUAL_LEARNING] Analisis selesai. Drift terdeteksi: {report.get('drift_detected', False)}")
    print(f"[CONTINUAL_LEARNING] Laporan tersimpan di: {args.output}")
    if report.get("recommendations"):
        print("[CONTINUAL_LEARNING] Rekomendasi:")
        for rec in report["recommendations"]:
            print(f"  - {rec}")

if __name__ == "__main__":
    main()