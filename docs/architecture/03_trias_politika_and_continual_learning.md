# 🧠 Spesifikasi Tata Kelola *Trias Politika* Algoritma & *Continual Learning*

**Dokumen:** `docs/architecture/03_trias_politika_and_continual_learning.md`  
**Status:** Draft Standar Pengembangan (v1.0)  
**Referensi Utama:** `docs/proposal_sishankamrata_digital.md` (Bab II & Bab V)[cite: 1]

---

## 1. Masalah Utama yang Diselesaikan
Mesin AI keamanan siber yang memiliki otonomi tinggi rentan terhadap empat risiko mendasar apabila digabungkan dalam satu modul monolitik:
1. ***Algorithmic Conflict of Interest* & *Reward Hacking*:** Jika deteksi ancaman dicampur langsung dengan metrik kenyamanan pengguna (*human utility*), model cenderung meloloskan ancaman ringan demi menjaga skor kepuasan atau menghindari peringatan (*alert fatigue*)[cite: 1].
2. ***Catastrophic Forgetting* (Kelupaan Katastropik):** Model yang terus belajar pola serangan baru secara sekuensial berisiko melupakan pola serangan lama yang masih berbahaya[cite: 1].
3. ***Data Poisoning* & *Specification Gaming*:** Penyerang dapat memanipulasi umpan balik lokal agar bot mengubah aturan keamanannya sendiri secara menyimpang[cite: 1].
4. **Kotak Hitam (*Black Box*):** Keputusan otomatis tanpa jejak kausal menyulitkan pengawasan publik dan pertanggungjawaban hukum[cite: 1].

---

## 2. Arsitektur *Trias Politika* Algoritma (`core_brain/`)

Untuk mencegah pemusatan kekuasaan dan benturan kepentingan, otak BPS dipisah menjadi tiga subsistem yang terisolasi secara arsitektural:

```text
[ Trafik / Konten / Telemetri Lokal ]
                 │
                 ▼
┌──────────────────────────────────────────────────────────┐
│ 1. AGEN SENSOR & DETEKSI (sensor_agent/)                 │
│    • Terisolasi dari variabel kenyamanan & bisnis        │
│    • Output: Bukti Empiris + Skor Anomali Objektif       │
└──────────────────────────┬───────────────────────────────┘
                           │ (Read-only Evidence Packet)
                           ▼
┌──────────────────────────────────────────────────────────┐
│ 2. DEWAN HAKIM MULTI-AGEN (judicial_council/)            │
│    • Debat Terstruktur (Multi-Agent Debate):             │
│      [Agen Keamanan] vs [Agen Utilitas] vs [Kepatuhan]   │
│    • Output: Keputusan Terbobot + Jejak Penalaran XAI    │
└──────────────┬───────────────────────────┬───────────────┘
               │ (Eksekusi / Eskalasi)     │ (Append-Only Hash)
               ▼                           ▼
┌────────────────────────────┐ ┌───────────────────────────┐
│ HUMAN-IN-THE-LOOP / AKSI   │ │ 3. ZERO-INTEREST WATCHDOG │
│ • Blokir / Karantina /     │ │    (watchdog/ - Rust)     │
│   Verifikasi PSI /         │ │ • Stateless, Non-ML       │
│   Persetujuan Revisi Aturan│ │ • Log Kriptografis Imutabel│
└────────────────────────────┘ └───────────────────────────┘

```

### Rincian Peran & Batasan Tiap Cabang

1. **Agen Sensor & Deteksi (`core_brain/sensor_agent/`) — Fungsi Legislatif-Investigatif**
* **Prinsip Isolasi:** Tidak memiliki akses ke profil preferensi kenyamanan pengguna maupun metrik *engagement*.


* **Tugas:** Mengekstrak indikator teknis (*malware*, *phishing*, anomali jaringan) dan pola disinformasi/hoaks secara murni objektif, lalu membungkusnya menjadi paket bukti empiris yang ditandatangani secara kriptografis.




2. **Dewan Hakim Multi-Agen (`core_brain/judicial_council/`) — Fungsi Yudikatif-Penimbang**
* **Mekanisme *Multi-Agent Debate*:** Mempertimbangkan paket bukti dari Agen Sensor melalui debat terstruktur antara tiga sub-agen dengan fungsi objektif terpisah:
* *Agen Keamanan:* Meminimalkan risiko ancaman siber dan konflik sosial.


* *Agen Utilitas:* Menjaga kelancaran fungsi komunikasi dan produktivitas perangkat.


* *Agen Kepatuhan:* Memastikan kesesuaian tindakan dengan 4 lapisan **Geo-Fenced ANSI**.




* **Transparansi & *Human-in-the-Loop*:** Menghasilkan pembobotan keputusan yang dapat diaudit. Untuk tindakan berdampak tinggi (seperti pembatasan lintas wilayah atau revisi pasal aturan), keputusan akhir wajib melalui konfirmasi operator manusia.




3. **Zero-Interest Watchdog (`core_brain/watchdog/`) — Pengawas Tanpa Kepentingan**
* **Implementasi Deterministik:** Ditulis dengan bahasa sistem berkeamanan memori tinggi (**Rust**), bersifat *stateless* (non-pembelajar/tanpa bobot AI), sehingga tidak bisa "dibujuk" atau mengalami *drift*.


* **Fungsi:** Memverifikasi kepatuhan aksi terhadap konstitusi keras (*hard-coded constraints*) dan mencatat seluruh keputusan bot maupun intervensi manual manusia ke dalam buku besar kriptografis *append-only* (anti-hapus dan anti-ubah).





---

## 3. Pembelajaran Berkelanjutan (*Continual Learning*) & Refleksi Mandiri

Agar BPS tetap adaptif sepanjang siklus operasionalnya (*lifelong learning*) tanpa kehilangan stabilitas, modul `core_brain/continual_learning/` menerapkan empat mekanisme utama:

### A. Stabilitas-Plastisitas dengan *Elastic Weight Consolidation (EWC)*

* Ketika simpul mempelajari pola serangan siber atau narasi hoaks baru, algoritma menghitung **Fisher Information Matrix** untuk mengidentifikasi parameter jaringan saraf yang krusial bagi pengetahuan lama.


* Parameter krusial tersebut diberi penalti kuadratik agar tidak berubah drastis, sementara parameter yang kurang kritikal dibiarkan plastis untuk menyerap pola baru.



### B. *Federated Learning* Terenkripsi Lintas Simpul

* Data mentah percakapan atau log pribadi warga **tidak pernah dikirim** ke simpul tingkat atas.


* Pembaruan model dilakukan secara lokal; hanya gradien pembaruan yang telah dienkripsi dan diagregasi secara aman (*secure aggregation*) yang dikirim dari simpul Kecamatan/Kabupaten ke tingkat Provinsi (Tier 1) untuk konsolidasi model regional.



### C. *Self-Reflective Code of Conduct* (Refleksi Konstitusi Mandiri)

Bot memiliki mekanisme meta-kognitif untuk mengevaluasi apakah aturan konstitusinya sendiri masih relevan, melalui tiga tahap berurutan:

1. **Deteksi Pergeseran Distribusi (*Concept Drift Detection*):** Memantau pergeseran statistik antara lalu lintas historis dan pola terkini. Jika sebuah aturan berulang kali memicu *false positive* atau gagal membendung pola ancaman baru, aturan tersebut ditandai untuk ditinjau.


2. **Penalaran Berbasis Bukti (*Retrieval-Augmented Generation / RAG*):** Mengambil rujukan terverifikasi dari basis data kerentanan siber (seperti CVE), telemetri lokal teragregasi, dan korpus kamus adat wilayah terkait.


3. **Kecerdasan Buatan yang Dapat Dijelaskan (*Explainable AI / XAI*):** Menyusun laporan usulan revisi aturan yang memuat jejak kausal, bukti statistik, dan simulasi dampak risiko untuk diputuskan oleh manusia (*Human-in-the-Loop*)—bukan mengubah konstitusi secara sepihak.



---

## 4. Kontrak Antarmuka Antar-Modul (Skema Data Ringkas)

```json
{
  "event_id": "evt-7zone-kalteng-20261214-0091",
  "geo_context": {
    "zone": "zona_kalimantan",
    "policy_chain": ["ANSI-GF-001", "ANSI-GF-ID-002", "ANSI-GF-ID-KTG-003"]
  },
  "sensor_output": {
    "threat_type": "coordinated_inter_regional_hoax",
    "confidence_score": 0.91,
    "evidence_hash": "sha256:9f86d081884c7d659a2feaa0c55ad015..."
  },
  "judicial_debate": {
    "security_agent_score": 0.94,
    "utility_agent_impact": 0.12,
    "compliance_agent_pass": true,
    "verdict": "QUARANTINE_AND_ALERT_MESH",
    "requires_human_approval": false,
    "xai_rationale": "Pola narasi identik dengan klaster hoaks lintas provinsi; tidak berbenturan dengan idiom adat lokal pada Lapisan 3."
  },
  "watchdog_receipt": {
    "ledger_index": 482910,
    "prev_block_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02...",
    "signature": "ed25519:a3c9..."
  }
}

```

---