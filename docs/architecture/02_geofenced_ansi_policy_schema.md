# 🗺️ Spesifikasi Standar Kebijakan Berbasis Lokasi (*Geo-Fenced ANSI*)

**Dokumen:** `docs/architecture/02_geofenced_ansi_policy_schema.md`  
**Status:** Draft Standar Pengembangan (v1.0)  
**Referensi Utama:** `docs/proposal_sishankamrata_digital.md` (Bab I, II, III, dan V)[cite: 1]

---

## 1. Tujuan & Prinsip Utama *Geo-Fenced ANSI*
**Geo-Fenced ANSI** adalah standar kepatuhan dinamis berbasis koordinat geografis yang menerjemahkan pendekatan *Pluralistic Alignment* dan *Moral Foundations Theory* ke dalam aturan mesin yang terukur[cite: 1]. Tujuannya agar Bot Polisi Siber (BPS) tidak menggunakan satu aturan kaku yang memukul rata seluruh wilayah Indonesia, melainkan menyesuaikan ambang deteksi dan respons berdasarkan lokasi simpul berada[cite: 1].

Dua prinsip utama yang mengatur evaluasi kebijakan:
1. ***Lex Superior Derogat Legi Inferiori* (Untuk Ancaman Fatal Lintas Batas):** Aturan pada lapisan yang lebih tinggi tidak boleh dilanggar oleh lapisan di bawahnya pada isu kritis lintas yurisdiksi[cite: 1].
2. **Subsidiaritas (Untuk Norma Sosial, Bahasa, & Adat Setempat):** Selama tidak melanggar lapisan di atasnya, kebijakan lokal/adat diutamakan untuk mencegah *false positive* terhadap ekspresi budaya daerah sekaligus mendeteksi hoaks berbasis sentimen kedaerahan[cite: 1].

---

## 2. Hierarki 4 Lapisan Kebijakan (*Hierarchical Policy Inheritance*)

Evaluasi kebijakan berjalan dari **Lapisan 1** menuju **Lapisan 4** sesuai titik koordinat perangkat atau wilayah sel radius (500 m di perkotaan padat hingga 2 km di pedesaan/kepulauan)[cite: 1]:

* **Lapisan 1 — *Universal Baseline* (`policies/01_universal_baseline/`)**
  * Mencakup batas mutlak global: pencegahan terorisme siber, eksploitasi anak, serta kejahatan finansial lintas negara[cite: 1].
  * Bersifat *non-overridable* oleh lapisan mana pun di bawahnya[cite: 1].
* **Lapisan 2 — *National & Regional Regulatory Layer* (`policies/02_national_regulatory/`)**
  * Mencakup kepatuhan hukum nasional dan yurisdiksi kawasan, termasuk **UU Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)** serta pedoman otoritas terkait[cite: 1].
  * Mengikat seluruh simpul di wilayah NKRI[cite: 1].
* **Lapisan 3 — *Geo-Cultural & Customary Layer* (`policies/03_geo_cultural_customary/`)**
  * Memuat pangkalan pengetahuan bahasa/dialek daerah, norma kesopanan komunal, hukum adat, serta pola provokasi/hoaks spesifik wilayah pada **7 Zona Regional Kepulauan** (Sumatera; Jawa & Madura; Kalimantan; Sulawesi; Bali & Nusa Tenggara; Maluku; Papua)[cite: 1].
  * Disusun bersama dewan adat, budayawan, sosiolog, antropolog, dan pakar hukum daerah[cite: 1].
* **Lapisan 4 — *User & Household Profile Layer* (`policies/04_household_profile_schema/`)**
  * Konfigurasi preferensi pemilik perangkat atau keluarga (misalnya tingkat ketatnya filter konten atau mode relawan BYOD)[cite: 1].
  * Hanya berlaku di dalam koridor Lapisan 1–3 dan tidak dapat melonggarkan batas hukum/keamanan di atasnya[cite: 1].

---

## 3. Penyelesaian Benturan Aturan & *Island-Mode*
* **Konflik Lapisan Atas vs. Bawah:** Jika aturan rumah tangga (Lapisan 4) atau praktik lokal (Lapisan 3) bertabrakan dengan hukum nasional (Lapisan 2) atau *Universal Baseline* (Lapisan 1), sistem menerapkan *Lex Superior* dan menandai pelanggaran tersebut untuk dievaluasi oleh *Dewan Hakim Multi-Agen* serta dicatat secara permanen oleh *Zero-Interest Watchdog*[cite: 1].
* **Konflik Nuansa Lokal / Ambiguitas Bahasa:** Jika suatu ungkapan daerah berpotensi disalahartikan sebagai provokasi karena perbedaan dialek atau metafora adat, bobot konteks Lapisan 3 dan *Vector DB* kamus adat di tingkat Kabupaten/Kota (Tier 2) digunakan untuk menekan *false positive*, dengan eskalasi *Human-in-the-Loop* bila skor keyakinan masih berada di zona abu-abu[cite: 1].
* **Operasi Saat Terputus Jaringan (*Island-Mode*):** Paket kebijakan terkompresi dan *hash* pembaruan disimpan secara lokal di Tier 1–3, serta disinkronkan secara ringan melalui *mesh* antar-simpul atau jalur metadata *dumb-pipe* satelit LEO/SATRIA-1 tanpa ketergantungan pada *cloud* terpusat[cite: 1].

---

## 4. Contoh Format Skema Kebijakan YAML

### A. Contoh Aturan Lapisan 3 (`policies/03_geo_cultural_customary/zona_kalimantan/kalteng_huma_betang.yaml`)

```yaml
policy_id: "ANSI-GF-ID-KTG-003"
version: "1.0.0"
layer: 3
layer_name: "geo_cultural_customary"
precedence_mode: "subsidiarity_within_upper_bounds"

geo_fence:
  zone: "zona_kalimantan"
  province: "kalimantan_tengah"
  geometry_type: "multipolygon_ref"
  boundary_ref: "geo/id_kalimantan_tengah.geojson"
  radius_cell_meters:
    urban: 500
    rural_archipelago: 2000

cultural_context:
  primary_values:
    - "huma_betang_harmony"
    - "customary_dispute_resolution"
  local_lexicon_vector_db: "vectors/kalteng_dayak_malay_lexicon_v1.faiss"
  provocation_patterns:
    - category: "inter_ethnic_hoax"
      sensitivity: "high"
      requires_multi_agent_debate: true
      human_in_the_loop_on_borderline: true

overrides_allowed:
  - target: "false_positive_threshold"
    condition: "dialect_or_customary_idiom_matched"
    max_adjustment: 0.25
  - target: "layer_1_universal_baseline"
    allowed: false
  - target: "layer_2_national_regulatory"
    allowed: false

audit:
  log_to_watchdog: true
  immutable_ledger: true

```

### B. Contoh Skema Profil Rumah Tangga (`policies/04_household_profile_schema/household_profile.schema.yaml`)

```yaml
policy_id: "ANSI-GF-USER-PROFILE-004"
version: "1.0.0"
layer: 4
layer_name: "household_profile"
parent_constraints:
  - "layer_1_universal_baseline"
  - "layer_2_national_regulatory"
  - "layer_3_geo_cultural_customary"

profile:
  device_role: "byod_guardian_volunteer" # standard_user | byod_guardian_volunteer
  ram_tier_gb: 4
  privacy_mode:
    use_psi_oprf: true
    pseudonymous_attestation: true
  content_guard:
    hoax_link_check: true
    phishing_guard: true
    family_strictness: "balanced" # permissive | balanced | strict
  allowed_deviation_from_parent:
    max_relaxation_delta: 0.0 # Tidak boleh melonggarkan batas keamanan/hukum lapisan atas

```

---

## 5. Tata Kelola Pembaruan Kebijakan

1. **Usulan & Validasi Lintas Disiplin:** Perubahan pada `03_geo_cultural_customary/` diajukan melalui komite/majelis adat setempat bersama akademisi dan pakar hukum daerah, lalu divalidasi kesesuaiannya terhadap Lapisan 1 dan Lapisan 2.


2. **Deteksi Pergeseran (*Concept Drift*):** Jika pola hoaks atau bahasa gaul/daerah berubah sehingga memicu lonjakan *false positive* atau *false negative*, modul *Concept Drift Detector* + RAG/XAI mengajukan rekomendasi penyesuaian ke operator manusia.


3. **Distribusi & Jejak Audit:** Setiap versi kebijakan yang disahkan diberi *checksum* kriptografis, didistribusikan via *Zero-Touch OTA* ke simpul terkait, dan dicatat dalam *Zero-Interest Watchdog* agar riwayat perubahan dapat diaudit.

---