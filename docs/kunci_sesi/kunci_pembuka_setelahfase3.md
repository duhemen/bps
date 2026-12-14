Lanjutkan pengembangan proyek BPS di `C:\bps`.

Status terakhir Fase 3:
- Transisi ke Rust (Proof of Concept) berhasil 100%.
- Opsi A: Verifikasi rantai audit (`audit_log.jsonl`) di Rust berjalan sempurna (chain & content integrity VALID).
- Opsi B: Parsing kebijakan YAML (`universal_baseline.yaml`, `kalteng_huma_betang.yaml`) di Rust menggunakan `serde_yaml` berhasil.
- Hashing Python dan Rust sudah distandardisasi ke format compact (deterministik 100% identik).
- `audit_log.jsonl` sudah di-reset dan di-generate ulang dengan format compact.

Bantu saya untuk merestrukturisasi proyek `core_brain_rust` menjadi library/modul yang terpisah (bukan hanya `main.rs`), lalu lanjut porting logika `judicial_council` atau `continual_learning` ke Rust secara bertahap.