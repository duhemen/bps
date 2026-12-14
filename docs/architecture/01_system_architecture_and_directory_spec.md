# 📐 Spesifikasi Arsitektur Sistem & Struktur Repositori BPS

**Dokumen:** `docs/architecture/01_system_architecture_and_directory_spec.md`  
**Status:** Draft Standar Pengembangan (v1.0)  
**Referensi Utama:** `docs/proposal_sishankamrata_digital.md` (Bab II, III, dan IV)

---

## 1. Filosofi Desain Sistem
Bot Polisi Siber (BPS) tidak dibangun dengan pola *client-server* konvensional yang terpusat dan kaku, melainkan menggunakan paradigma **Autonomous Archipelago Mesh** dan **Frugal Edge AI**:
* **Kontekstual Berbasis Lokasi (*Geo-Fenced Spatial*):** Keputusan penyaringan dan verifikasi informasi diproses berdasarkan koordinat geografis simpul, menghormati hirarki hukum internasional, hukum nasional, hingga kearifan lokal/adat di 7 zona kepulauan.
* **Otonomi Lokal (*Island-Mode Operation*):** Setiap simpul Provinsi, Kabupaten/Kota, dan Kecamatan mampu beroperasi secara mandiri apabila jalur komunikasi antar-pulau terputus.
* **Pemisahan Kekuasaan Kognitif (*Trias Politika Algoritma*):** Modul deteksi ancaman, pertimbangan kebijakan, dan pencatatan audit diisolasi secara arsitektural untuk mencegah bias serta benturan kepentingan (*algorithmic conflict of interest*).

---

## 2. Rincian Struktur Direktori & Tumpukan Teknologi (*Tech Stack*)

```text
bps/
├── README.md                                  # Ikhtisar proyek & kelayakan nasional
├── docs/                                      # Dokumentasi konseptual & cetak biru teknis
│   ├── proposal_sishankamrata_digital.md      # Naskah proposal strategis lengkap
│   └── architecture/                          # Spesifikasi teknis implementasi (Dokumen 01–04)
├── policies/                                  # [Data Deklaratif] Standar Geo-Fenced ANSI (4 Lapisan)
├── core_brain/                                # [Otak AI & Tata Kelola] Trias Politika & Continual Learning
├── quantization_engine/                       # [Kompresi Model] Kuantisasi berjenjang (FP8 s.d. 1,58-bit)
├── nodes/                                     # [Runtime Hierarki] Eksekusi per tingkatan (Tier 1 s.d. Tier 5)
├── network_security/                          # [Jaringan & Kripto] Mesh 7 zona, PSI, Anonimitas, Satelit Relay
├── ops_deployment/                            # [Operasional] Zero-Touch OTA, Monitoring Daya, Simulasi Fiskal
└── tests/                                     # [Pengujian] Benchmark RAM, uji konflik algoritma, simulasi island-mode

```

### Pemetaan Teknologi per Komponen

| Direktori | Peran Utama | Teknologi / Standar yang Digunakan | Target Perangkat Keras |
| --- | --- | --- | --- |
| **`policies/`** | Aturan kepatuhan & kamus kearifan lokal | YAML/JSON Schema, Vector Embeddings (kamus bahasa & adat daerah), GeoJSON (batas poligon koordinat) | Disimpan terdistribusi di Tier 1–3 |
| **`core_brain/sensor_agent/`** | Deteksi anomali teknis & pola hoaks murni | Python, PyTorch/ONNX Runtime, pustaka telemetri jaringan | Tier 1–5 |
| **`core_brain/judicial_council/`** | Debat multi-agen & pembobotan keputusan | Multi-Agent Orchestrator, XAI (*Explainable AI*) trace generator, antarmuka *Human-in-the-Loop* | Tier 1 & Tier 2 (penuh), Tier 3 (ringkas) |
| **`core_brain/watchdog/`** | Pengawas aturan & log audit anti-hapus | **Rust** (stateless, deterministik), Merkle-tree / *append-only cryptographic log* | Seluruh simpul fisik (Tier 1–3) |
| **`core_brain/continual_learning/`** | Adaptasi ancaman baru & evaluasi aturan | *Elastic Weight Consolidation (EWC)*, *Federated Learning* (agregasi gradien terenkripsi), *Concept Drift Detector*, RAG (CVE & telemetri) | Agregasi di Tier 1 & Tier 2 |
| **`quantization_engine/`** | Konversi & pemangkasan ukuran model bahasa | FP8/Q8_0, Q4_K_M + KIVI (KV Cache 4-bit), IQ3_XXS + *Layer Pruning* 20%, **BitNet b1.58 (Ternary)** & IQ2_XXS | Pipeline kompilasi sebelum distribusi OTA |
| **`nodes/`** | Runtime spesifik tiap tingkat administrasi | Container/OS Immutable A/B (Linux x86-64/ARM64 untuk Tier 1–3; Router daemon Tier 4; Mobile SDK Tier 5) | Tier 1 (38), Tier 2 (514), Tier 3 (7.288), Tier 4 (83.763), Tier 5 (250.000 BYOD) |
| **`network_security/`** | Routing P2P, privasi pesan, & jalur satelit | Libp2p / Mesh routing, **Private Set Intersection (PSI - OPRF)**, *Pseudonymous Attestation*, protokol metadata LEO/SATRIA-1 | Lintas seluruh simpul & jalur 3T |
| **`ops_deployment/`** | Pembaruan otomatis & audit kelayakan fisik | Zero-Touch OTA updater, agen telemetri Watt/PUE & PLTS mikro, skrip kalkulasi *spares pool* 15% | Pusat kendali & simpul Tier 1–4 |

---

## 3. Alur Kerja End-to-End (Cara Kerja Sistem)

### A. Alur Deteksi & Verifikasi Informasi Berbasis Lokasi (Lokal ke Regional)

1. **Pemicu di Tingkat Dusun/Warga (Tier 5 - BYOD):**
* Ponsel relawan acak (*Guardian Node*) menjalankan model mikro **1,58-bit (BitNet)** (<850 MB RAM) secara luring (*offline-capable*) untuk menyaring *phishing*, tautan berbahaya, dan pola hoaks dasar.
* Jika ditemukan pesan/tautan mencurigakan yang belum ada di pangkalan lokal, ponsel melakukan kueri ke simpul Kecamatan (Tier 3) menggunakan protokol **Private Set Intersection (PSI)**—memastikan isi chat pribadi dan identitas pengirim tidak pernah bocor.


2. **Evaluasi Kontekstual di Kecamatan & Kab/Kota (Tier 3 & Tier 2):**
* Simpul memetakan koordinat GPS/sel radius (500 m – 2 km) terhadap kebijakan **Geo-Fenced ANSI** (`policies/`).
* **Agen Sensor** mengumpulkan bukti teknis secara objektif tanpa mempertimbangkan faktor kenyamanan pengguna.
* **Dewan Hakim Multi-Agen** melakukan debat terstruktur antara *Agen Keamanan*, *Agen Utilitas*, dan *Agen Kepatuhan* (merujuk pada kamus bahasa daerah dan norma adat setempat di *Vector DB* Kabupaten/Kota).
* **Zero-Interest Watchdog** mencatat seluruh proses dan bobot keputusan ke dalam log kriptografis *append-only*.


3. **Eskalasi Lintas Zona & Konsolidasi Provinsi (Tier 1 & Mesh 7 Zona):**
* Jika terdeteksi hoaks provokatif lintas wilayah (misalnya isu antar-daerah), metadata hash ancaman disebarkan secara *peer-to-peer* ke 7 Zona Regional Kepulauan (atau melalui jalur *dumb-pipe* satelit LEO/SATRIA-1 untuk wilayah 3T) dalam hitungan milidetik untuk pencegahan dini sebelum memicu eskalasi massa.



### B. Alur Pembelajaran Berkelanjutan (*Continual Learning*) & Pembaruan Aturan

1. **Pembelajaran Lokal Tanpa Kebocoran Data:** Simpul menghitung pembaruan gradien lokal dengan regularisasi **EWC** agar kemampuan mengenali serangan lama tidak hilang (*catastrophic forgetting*). Gradien terenkripsi dikirim ke tingkat Provinsi untuk agregasi *Federated Learning*.
2. **Refleksi Konstitusi Mandiri (*Self-Reflective Code of Conduct*):** Jika *Concept Drift Detector* menemukan pasal aturan yang memicu *false positive* tinggi akibat perubahan budaya/pola trafik, modul RAG + XAI menyusun laporan bukti empiris dan simulasi dampak untuk disetujui oleh administrator manusia (*Human-in-the-Loop*).
3. **Distribusi Model & Pembaruan Sistem:** Model yang telah diperbarui dikuantisasi ulang melalui `quantization_engine/` sesuai kapasitas tiap tingkatan dan didistribusikan secara otomatis melalui **Zero-Touch OTA** berbasis partisi *immutable A/B*.

---

## 4. Peta Jalan Implementasi Teknis (4 Fase / 5 Tahun)

### Fase 1 (Tahun ke-1): Fondasi Perangkat Lunak & Kuantisasi *On-Device*

* **Fokus Direktori:** `core_brain/`, `quantization_engine/`, `network_security/psi_protocol/`, dan `tests/benchmark_mobile_ram/`.
* **Target Keluaran:** Prototipe mesin *Trias Politika*, implementasi protokol PSI berbasis OPRF, dan validasi model BitNet 1,58-bit agar berjalan stabil dengan konsumsi memori di bawah 850 MB pada ponsel berspesifikasi RAM 4–6 GB.

### Fase 2 (Tahun ke-2): Proyek Percontohan (*Pilot Project*) Wilayah Prioritas & 3T

* **Fokus Direktori:** `policies/03_geo_cultural_customary/`, `network_security/geo_radius_sampling/`, `network_security/node_anonymity/`, dan `network_security/satellite_relay/`.
* **Target Keluaran:** Uji coba pemetaan sel radius, penunjukan acak relawan (*stratified random sampling*) dengan perlindungan anonimitas serta fitur *remote wipe*, dan integrasi jalur metadata satelit SATRIA-1/LEO di wilayah rawan konflik sosial dan 3T (zona Papua, Maluku, dan perbatasan).

### Fase 3 (Tahun ke-3 s.d. ke-4): Gelar Infrastruktur Edge Kecamatan & Kab/Kota

* **Fokus Direktori:** `nodes/tier2_regency_node/`, `nodes/tier3_district_edge/`, `nodes/tier4_village_gateway/`, dan `ops_deployment/`.
* **Target Keluaran:** Pemasangan 514 unit Mini-PC AI (Unified Memory 64–128 GB) di Kabupaten/Kota dan 7.288 unit Edge NPU (32 GB) di Kecamatan, aktivasi *Vector DB* kamus adat daerah, serta penerapan mekanisme *spares pool* 15% dan *Zero-Touch OTA*.

### Fase 4 (Tahun ke-5): Konsolidasi 38 Klaster Provinsi & Otonomi Nasional

* **Fokus Direktori:** `nodes/tier1_province_cluster/`, `network_security/archipelago_mesh/`, dan `tests/test_island_mode/`.
* **Target Keluaran:** Integrasi penuh 38 klaster Provinsi (256–512 GB Unified Memory) ke dalam 7 Zona Kepulauan Otonom dengan verifikasi kemampuan *island-mode operation* penuh tanpa ketergantungan pusat data terpusat.

---