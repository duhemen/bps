# ⚡ Spesifikasi Kuantisasi Berjenjang, *Edge Mesh*, & Protokol Jaringan BPS

**Dokumen:** `docs/architecture/04_edge_quantization_and_mesh_protocol.md`  
**Status:** Draft Standar Pengembangan (v1.0)  
**Referensi Utama:** `docs/proposal_sishankamrata_digital.md` (Bab II, III, IV, dan V)[cite: 1]

---

## 1. Tujuan & Batasan Fisik Implementasi
Menjalankan model kecerdasan buatan besar secara merata di seluruh Indonesia menghadapi kendala *memory wall*, konsumsi daya listrik, keterbatasan spesifikasi ponsel masyarakat (umumnya RAM 4–6 GB), serta kerentanan jalur komunikasi antarpulau[cite: 1].

Dokumen ini menetapkan aturan teknis untuk:
1. Menyesuaikan presisi kuantisasi model bahasa (`quantization_engine/`) dengan kapasitas memori dan fungsi setiap tingkatan simpul (`nodes/`)[cite: 1].
2. Menjaga privasi warga saat memeriksa pesan atau tautan mencurigakan menggunakan **Private Set Intersection (PSI)** berbasis *Oblivious Pseudorandom Function (OPRF)*[cite: 1].
3. Menjamin ketahanan komunikasi lintas kepulauan melalui **7 Zona Regional Kepulauan**, *island-mode operation*, pengelolaan relawan berbasis sel radius (500 m – 2 km) + BYOD, serta pembatasan peran satelit LEO/SATRIA-1 sebagai *dumb-pipe backhaul* metadata[cite: 1].

---

## 2. Kuantisasi Berjenjang (*Tiered Sub-4-Bit Quantization*)

Alih-alih menyeragamkan kuantisasi INT4 di semua titik, ukuran dan presisi model diatur bertingkat sesuai beban kerja tiap tingkatan[cite: 1]:

| Tingkatan Simpul | Skema Kuantisasi & Kompresi | Penghematan Memori (vs. FP16) | Ukuran Model & Konsumsi RAM | Peran Operasional |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Provinsi (38 Titik)** | `FP8` / `Q8_0` (8-bit) + *Speculative Decoding* | Hemat ~50% (akurasi ~99,8% terhadap model asli) | Model MoE 120B–405B parameter (~130–260 GB RAM) | Agregasi *federated learning*, audit hukum adat lintas daerah, dan sintesis kebijakan strategis |
| **Tier 2: Kab/Kota (514 Titik)** | `Q4_K_M` (*Mixed-Precision*) + *KV Cache* 4-bit (`KIVI`) | Hemat 72%–78% | Model 70B–120B parameter (~42–68 GB RAM) | *Dewan Hakim Multi-Agen*, *Vector DB* kamus bahasa & adat daerah, serta verifikasi hoaks lintas kecamatan |
| **Tier 3: Kecamatan (7.288 Titik)** | `IQ3_XXS` / `Q4_K_S` + *Layer Pruning* 20% | Hemat 80%–85% | Model SLM 14B–32B parameter (~10–18 GB RAM) | Penyaringan trafik lokal, *routing* sinyal antardesa, dan gerbang cadangan otonom |
| **Tier 4 & 5: Desa & Ponsel Warga (BYOD)** | **BitNet b1.58** (Ternary `-1, 0, +1`) / `IQ2_XXS` | Hemat 88%–92% (>65% lebih ringan dari INT4) | Model Mikro 1,5B–3B parameter (400–850 MB RAM) | Deteksi *phishing*, tautan berbahaya, dan pencocokan pola hoaks instan di ponsel RAM 4–6 GB tanpa internet[cite: 1] |

### Aturan Kompilasi & Distribusi (`quantization_engine/`)
* Setiap artefak model terkuantisasi harus menyertakan metadata versi, *checksum* kriptografis, target arsitektur (*x86-64* atau *ARM64*), dan batas konsumsi RAM maksimum sebelum didistribusikan via *Zero-Touch OTA*[cite: 1].
* Pengujian batas memori di `tests/benchmark_mobile_ram/` wajib memastikan *footprint* model mikro + *runtime* tetap berada di bawah 850 MB pada perangkat simulasi dengan RAM 4 GB[cite: 1].

---

## 3. Topologi Kepulauan Otonom (*Autonomous Archipelago Mesh*)

Infrastruktur fisik difokuskan pada **7.840 titik strategis** (Tier 1–3) yang terbagi ke dalam **7 Zona Regional Kepulauan** dengan konektivitas horizontal (*peer-to-peer*)[cite: 1]:
1. **Zona Sumatera** (10 Provinsi — koordinasi di Medan dan Palembang)[cite: 1].
2. **Zona Jawa dan Madura** (6 Provinsi — koordinasi di Jakarta dan Surabaya)[cite: 1].
3. **Zona Kalimantan** (5 Provinsi — koordinasi di Balikpapan/IKN dan Pontianak)[cite: 1].
4. **Zona Sulawesi** (6 Provinsi — koordinasi di Makassar dan Manado)[cite: 1].
5. **Zona Bali dan Nusa Tenggara** (3 Provinsi — koordinasi di Denpasar dan Kupang)[cite: 1].
6. **Zona Maluku** (2 Provinsi — koordinasi di Ambon dan Ternate)[cite: 1].
7. **Zona Papua** (6 Provinsi — koordinasi di Jayapura dan Sorong)[cite: 1].

### Mekanisme *Island-Mode Operation* & *Graceful Degradation*
* Apabila kabel serat optik bawah laut terputus akibat gangguan alam maupun teknis, simpul Provinsi dan Kabupaten/Kota di pulau terdampak beralih otomatis ke mode otonom (*local sovereign core*)[cite: 1].
* Layanan yang tidak mendesak dapat diturunkan prioritasnya (*graceful degradation*), sementara deteksi ancaman lokal, evaluasi *Geo-Fenced ANSI*, dan verifikasi hoaks di tingkat kecamatan hingga dusun tetap berjalan[cite: 1].

---

## 4. Siskamling Digital: Sel Radius, BYOD, & Protokol PSI

### A. Pemetaan Sel Radius & Penunjukan Relawan Acak
* Wilayah dibagi menjadi sel spasial dengan radius **500 meter** di kawasan perkotaan padat hingga **2 kilometer** di wilayah pedesaan dan kepulauan[cite: 1].
* Penunjukan relawan pemegang *Guardian Node* dilakukan melalui ***stratified random sampling*** pada perangkat warga eksisting (**BYOD**, RAM minimal 4–6 GB) tanpa pengadaan ratusan ribu ponsel baru oleh negara[cite: 1].
* Pengacakan bertujuan mencegah dominasi kepentingan lokal dan menyulitkan upaya kooptasi maupun penargetan simpul oleh pihak provokator[cite: 1].

### B. Privasi Pesan dengan *Private Set Intersection (PSI)*
* Untuk mengecek apakah suatu pesan, tautan, atau potongan teks masuk dalam daftar indikator hoaks/ancaman terverifikasi tanpa membocorkan isi pesan pribadi maupun identitas pengguna, BPS menggunakan protokol **PSI berbasis OPRF**[cite: 1].
* Protokol ini dipilih karena jauh lebih ringan secara komputasi pada ponsel kelas menengah ke bawah dibandingkan skema *Zero-Knowledge Proofs* umum yang berat[cite: 1].

### C. Perlindungan Relawan, Anonimitas, & Rotasi
* **Anonimitas Simpul:** Identitas relawan di wilayah rawan konflik dilindungi secara kriptografis (*pseudonymous attestation*)[cite: 1].
* ***Remote Wipe*:** Jika perangkat relawan hilang atau dirampas paksa, simpul Kecamatan mencabut sertifikat akses dan memicu penghapusan data pangkalan lokal dari jarak jauh[cite: 1].
* **Rotasi & Insentif:** Penugasan relawan dirotasi secara acak setiap **12–24 bulan** disertai dukungan kuota data dan pelatihan literasi digital[cite: 1].

---

## 5. Peran Satelit LEO & SATRIA-1 (*Dumb-Pipe Metadata Relay*)

* **Larangan Inferensi AI di Orbit:** Model terkuantisasi ekstrem (1,58-bit atau `IQ2`) **tidak dijalankan di atas satelit** karena paparan radiasi kosmik di orbit rendah dapat memicu *Single Event Upsets (SEU)* (*bit-flip*) yang merusak bobot model terkuantisasi, ditambah keterbatasan pembuangan panas di ruang hampa[cite: 1].
* **Fungsi *Dumb-Pipe Backhaul* & *Chronometric Anchor*:** Satelit LEO dan **SATRIA-1** digunakan khusus di wilayah 3T sebagai saluran transmisi paket *hash* dan metadata teks berukuran kecil (kilobyte) serta jangkar sinkronisasi waktu (*chronometric anchor*), sementara seluruh inferensi AI dilakukan pada simpul darat[cite: 1].

```text
[ Ponsel Warga (BYOD / BitNet 1.58-bit) ]
        │
        ├──(Lokal / Offline)──► Deteksi awal & cek PSI-OPRF
        │
        ▼
[ Simpul Desa / Kecamatan (Tier 4 & Tier 3) ]
        │
        ├──(Jaringan Darat / Mesh 7 Zona)──► Verifikasi lokal & sinkronisasi antar-simpul
        │
        └──(Wilayah 3T / Darurat)──────────► Paket metadata (KB) via Satelit LEO / SATRIA-1
                                              (Tanpa inferensi AI di satelit)[cite: 1]

```

---