"""Pencatat jejak audit simpul BPS (simulasi Zero-Interest Watchdog)."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def compute_entry_hash(entry: dict) -> str:
    """Menghitung SHA-256 deterministik (Canonical JSON compact)."""
    # separators=(',', ':') menghilangkan spasi, agar 100% identik dengan Rust
    canonical = json.dumps(entry, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()

def build_audit_entry(snapshot: dict, ruling: dict, prev_hash: str = "GENESIS") -> dict:
    """Membentuk satu entri log audit yang terhubung ke hash entri sebelumnya."""
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "node_id": ruling.get("node_id", snapshot.get("node_id", "unknown-node")),
        "zone": ruling.get("zone", snapshot.get("zone", "unknown-zone")),
        "tier": ruling.get("tier", snapshot.get("tier", "unknown-tier")),
        "power_mode": ruling.get("power_mode", snapshot.get("power_mode", "CONSERVE")),
        "island_mode": bool(ruling.get("island_mode", snapshot.get("island_mode", False))),
        "ruling": ruling.get("ruling", "GUARDED_FALLBACK"),
        "escalation_path": ruling.get("escalation_path", "WATCHDOG_AND_DEGRADED_GUARD"),
        "layers_complete": bool(ruling.get("layers_complete", False)),
        "zone_policy_present": bool(ruling.get("zone_policy_present", False)),
        "prev_hash": prev_hash,
    }
    entry["entry_hash"] = compute_entry_hash(entry)
    return entry

def read_last_hash(log_path: Path) -> str:
    """Mengambil hash entri terakhir dari berkas log JSONL bila sudah ada."""
    if not log_path.exists():
        return "GENESIS"
    lines = [line.strip() for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        return "GENESIS"
    last_item = json.loads(lines[-1])
    return str(last_item.get("entry_hash", "GENESIS"))

def main() -> None:
    parser = argparse.ArgumentParser(description="Mencatat hasil evaluasi simpul BPS ke log audit watchdog.")
    parser.add_argument("--snapshot", type=Path, default=Path("core_brain/sensor_agent/latest_snapshot.json"))
    parser.add_argument("--ruling", type=Path, default=Path("core_brain/judicial_council/latest_ruling.json"))
    parser.add_argument("--log-file", type=Path, default=Path("core_brain/watchdog/audit_log.jsonl"))
    args = parser.parse_args()

    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    ruling = json.loads(args.ruling.read_text(encoding="utf-8"))
    prev_hash = read_last_hash(args.log_file)
    
    entry = build_audit_entry(snapshot, ruling, prev_hash=prev_hash)
    
    args.log_file.parent.mkdir(parents=True, exist_ok=True)
    with args.log_file.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        
    print(f"[WATCHDOG] Node={entry['node_id']} | Ruling={entry['ruling']} | Hash={entry['entry_hash'][:12]}...")
    print(f"[WATCHDOG] Catatan audit tersimpan di: {args.log_file}")

if __name__ == "__main__":
    main()