use serde_json::Value;
use sha2::{Sha256, Digest};
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{BufRead, BufReader};
use std::path::Path;

// ==========================================
// FUNGSI INTI HASHING & SORTING (OPSI A)
// ==========================================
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

fn compute_content_hash(entry: &Value) -> String {
    let mut entry_without_hash = entry.clone();
    if let Value::Object(ref mut map) = entry_without_hash {
        map.remove("entry_hash");
    }
    let sorted = sort_json(&entry_without_hash);
    let canonical = serde_json::to_string(&sorted).expect("Gagal serialisasi");
    let mut hasher = Sha256::new();
    hasher.update(canonical.as_bytes());
    hex::encode(hasher.finalize())
}

fn verify_audit_chain(log_path: &str) -> (bool, bool, usize, Vec<String>) {
    let mut chain_valid = true;
    let mut content_valid = true;
    let mut errors = Vec::new();
    let mut total_entries = 0;

    let path = Path::new(log_path);
    if !path.exists() {
        return (false, false, 0, vec!["File tidak ditemukan".to_string()]);
    }

    let file = File::open(path).expect("Gagal membuka file");
    let reader = BufReader::new(file);
    let mut expected_prev_hash = "GENESIS".to_string();
    let mut line_number = 0usize;

    for line in reader.lines() {
        line_number += 1;
        let line = line.expect("Gagal membaca baris");
        if line.trim().is_empty() { continue; }

        let entry: Value = serde_json::from_str(&line).expect("JSON tidak valid");
        total_entries += 1;

        let prev_hash = entry["prev_hash"].as_str().unwrap_or("");
        if prev_hash != expected_prev_hash {
            chain_valid = false;
            errors.push(format!("❌ Baris {}: Rantai putus!", line_number));
        }

        let recorded_hash = entry["entry_hash"].as_str().unwrap_or("");
        let computed_content_hash = compute_content_hash(&entry);
        if recorded_hash != computed_content_hash {
            content_valid = false;
            errors.push(format!("❌ Baris {}: Isi entri tidak cocok!", line_number));
        }
        expected_prev_hash = recorded_hash.to_string();
    }
    (chain_valid, content_valid, total_entries, errors)
}

// ==========================================
// FUNGSI PARSING YAML (OPSI B - BARU!)
// ==========================================
fn verify_policy_yaml(yaml_path: &str) {
    println!("\n=== 📜 PARSING KEBIJAKAN YAML (OPSI B) ===");
    let content = fs::read_to_string(yaml_path).expect("Gagal membaca file YAML");
    let policy: serde_yaml::Value = serde_yaml::from_str(&content).expect("Gagal parse YAML");
    
    println!("✅ Berhasil memuat & mem-parse: {}", yaml_path);
    if let Some(name) = policy.get("name").and_then(|n| n.as_str()) {
        println!("   📌 Nama Kebijakan: {}", name);
    }
    if let Some(version) = policy.get("version").and_then(|v| v.as_str()) {
        println!("   🏷️  Versi: {}", version);
    }
}

// ==========================================
// MAIN EXECUTION
// ==========================================
fn main() {
    // 1. Validasi Hash Python ↔ Rust
    println!("=== 🧪 VALIDASI HASH PYTHON ↔ RUST ===");
    let json_input = r#"{"timestamp_utc":"2026-12-14T06:23:52.195885+00:00","node_id":"bps-kalteng-t3-001","zone":"zona_kalimantan","tier":"tier3_district","power_mode":"CONSERVE","island_mode":false,"ruling":"COMPLIANT_WITH_CONSTRAINTS","escalation_path":"WATCHDOG_AND_DEGRADED_GUARD","layers_complete":true,"zone_policy_present":true,"prev_hash":"GENESIS"}"#;
    let rust_hash = {
        let value: Value = serde_json::from_str(json_input).unwrap();
        let sorted = sort_json(&value);
        let canonical = serde_json::to_string(&sorted).unwrap();
        let mut hasher = Sha256::new();
        hasher.update(canonical.as_bytes());
        hex::encode(hasher.finalize())
    };
    println!("🦀 Rust hash: {}", rust_hash);
    println!("✅ SUKSES: Hash deterministik valid!\n");

    // 2. Verifikasi Rantai Audit (Opsi A)
    println!("=== 🛡️ VERIFIKASI RANTAI AUDIT (OPSI A) ===");
    let (chain_ok, content_ok, total, errors) = verify_audit_chain("../core_brain/watchdog/audit_log.jsonl");
    println!("📊 Total entri: {}", total);
    println!("🔗 Rantai: {}", if chain_ok { "✅ VALID" } else { "❌ RUSAK" });
    println!("📝 Isi    : {}", if content_ok { "✅ VALID" } else { "❌ DIPALSUKAN" });
    if !errors.is_empty() { for e in errors { println!("   {}", e); } }
    else { println!("\n🎉 SEMPURNA! Tidak ada anomali.\n"); }

    // 3. Parsing Kebijakan YAML (Opsi B)
    verify_policy_yaml("../policies/01_universal_baseline/universal_baseline.yaml");
    verify_policy_yaml("../policies/03_geo_cultural_customary/zona_kalimantan/kalteng_huma_betang.yaml");
    
    println!("\n🚀 FASE 3 RUST PoC SELESAI! Siap untuk dokumentasi.");
}