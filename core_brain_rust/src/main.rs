use serde_json::Value;
use sha2::{Sha256, Digest};
use std::collections::BTreeMap;

/// Mengurutkan kunci JSON secara rekursif (ekivalen sort_keys=True di Python)
fn sort_json(value: &Value) -> Value {
    match value {
        Value::Object(map) => {
            let mut sorted_map: BTreeMap<String, Value> = BTreeMap::new();
            for (k, v) in map {
                sorted_map.insert(k.clone(), sort_json(v));
            }
            Value::Object(sorted_map.into_iter().collect())
        }
        Value::Array(arr) => Value::Array(arr.iter().map(sort_json).collect()),
        _ => value.clone(),
    }
}

/// Menghitung SHA-256 deterministik dari string JSON (Compact format)
fn compute_entry_hash(entry_str: &str) -> String {
    let value: Value = serde_json::from_str(entry_str).expect("JSON tidak valid");
    let sorted_value = sort_json(&value);
    
    // serde_json::to_string secara default menghasilkan compact JSON (tanpa spasi)
    let canonical = serde_json::to_string(&sorted_value).expect("Gagal serialisasi JSON");
    
    let mut hasher = Sha256::new();
    hasher.update(canonical.as_bytes());
    hex::encode(hasher.finalize())
}

fn main() {
    // Data entri pertama (sebelum entry_hash ditambahkan)
    let json_input = r#"{"timestamp_utc": "2026-12-14T06:23:52.195885+00:00", "node_id": "bps-kalteng-t3-001", "zone": "zona_kalimantan", "tier": "tier3_district", "power_mode": "CONSERVE", "island_mode": false, "ruling": "COMPLIANT_WITH_CONSTRAINTS", "escalation_path": "WATCHDOG_AND_DEGRADED_GUARD", "layers_complete": true, "zone_policy_present": true, "prev_hash": "GENESIS"}"#;
    
    let rust_hash = compute_entry_hash(json_input);
    
    // Hash baru yang akan dihasilkan Python setelah kita tambahkan separators=(',', ':')
    let python_compact_hash = "b7f561d9aec3f5f03198840f57227afbecece7dd5c41d12a87a92f4703280f20";
    
    println!("🦀 Rust computed hash : {}", rust_hash);
    println!("🐍 Python compact hash: {}", python_compact_hash);
    
    if rust_hash == python_compact_hash {
        println!("✅ SUKSES: Hash Rust dan Python 100% IDENTIK! Transisi divalidasi.");
    } else {
        println!("❌ GAGAL: Hash tidak cocok.");
    }
}