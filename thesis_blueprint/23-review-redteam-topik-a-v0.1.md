# Tinjauan *red team* independen — desain topik A (*load shedding* × sinyal penskalaan, Part 23 v0.1) dan perbandingannya dengan K2 (Part 19 v0.8.3)

> Ditulis 2026-10-26 atas permintaan pemilik. **Bukan gerbang 6.** Gerbang 6 tetap dijalankan atas rencana beku bersama
> data pilot. Tinjauan ini hanya membaca berkas. Tidak ada perintah *cloud*, tidak ada biaya, dan tidak ada *commit*.
> Part 19, 21, 22, dan 23, kode, serta data tidak diubah.
>
> **Tindak lanjut (2026-10-26):** pemilik memutuskan "Perbaiki semua temuan". Semua temuan ditindaklanjuti di Part 23
> v0.2 dengan opsi yang direkomendasikan di sini; pemetaan per temuan ada di Part 23 §23.16. Yang masih terbuka: M-7
> (menunggu pembimbing) dan implementasi kode/kind (Part 23 §23.12). Teks tinjauan di bawah tidak diubah.
>
> **Cara kerja.**
> - **Fase 1** (bagian 0–7 dan Lampiran A) dikerjakan tanpa membaca `thesis_blueprint/*review-redteam*`, termasuk
>   tinjauan K2 v0.8.3, dan tanpa bagian "Literature check of topics A and B (2026-10-26)" di Part 16.
> - Alasan yang ditulis desain diperlakukan sebagai klaim. Buktinya dicari di kode, data K1 (`experiment-results-openloop/`,
>   `experiment-results-pilot-openloop/`), data kind (indikatif), dan dokumentasi resmi (dibaca 2026-10-26).
> - Orisinalitas dicek sendiri lewat pencarian web/arXiv.
> - Analisis dan simulasi lokal dijalankan di *scratchpad* sesi (Lampiran A).
> - **Fase 2** (bagian 8) ditulis setelah fase 1 selesai. Teks fase 1 tidak diubah setelah tinjauan lama dibaca.
>
> **Item privat.** Jenis akun, kredit, angka anggaran, dan nama pembimbing tidak ditulis; rujukannya "catatan privat
> pemilik". Biaya ditulis sebagai jam klaster dan US$ pemakaian dengan harga resmi yang sudah ada di Part 22 §22.8.
>
> **Label.** Label Part 23 (B, B-konv, B-rumus, DEC, BB) diperlakukan sebagai klaim. Putusan audit:
> - **berbasis** — ada dokumentasi resmi, pengukuran, literatur, atau konvensi bernama yang benar-benar ada;
> - **berbasis lewat kepekaan** — pilihan DEC yang pengaruhnya ditutup cek kepekaan tertulis;
> - **label keliru** — label tidak cocok dengan dasar yang ditemukan;
> - **BELUM BERBASIS (BB)** — tanpa dasar dan tanpa cek kepekaan.
>
> Kode bukti: [F] fakta dari berkas, data, atau dokumentasi; [H] hitungan; [P] pendapat; [BD] belum diverifikasi.

## 0. Ringkasan

**Skor: 5,5/10 untuk v0.1 apa adanya; ±7/10 bila K-1, K-2, M-1, M-3, dan M-5 diperbaiki** (rincian di bagian 5).

Dibanding K2, rancangan ini jauh lebih ramping:
- satu layanan, satu pola, enam konfigurasi, 72 *run*, ±30 jam klaster;
- statistiknya benar: semua angka daya di §23.7 tereproduksi (Lampiran A.3);
- dapat diterangkan dalam satu slide.

Masalahnya ada pada dua hal: satu syarat *ladder* yang menurut data K1 sendiri tidak dapat dipenuhi, dan satu perancu
konstruk pada klaim utama.

**Tiga temuan terpenting**

1. **K-1 — syarat jendela beban R03 dan kriteria terima K (R11) tidak dapat dipenuhi *shipping* K1.**
   - Syaratnya: B1-hidup harus mempertahankan *goodput* ≥ C_SLO setelah 60 s.
   - *Ladder* v2 K1 (K = 48 terluar) memberi *goodput* 44,4 / 43,3 / 42,4 req/s pada 60 / 80 / 105 req/s, sedangkan
     C = 50 [F, `experiment-results-openloop/analysis/ladder.json`].
   - B1 kampanye K1 memberi *goodput* k6 t 190–540 s **41,5–43,7 req/s** di kelima *run* [H, Lampiran A.2].
   - Jadi transien pada 2,1 × C gagal, dan aturan R04 (turun ke 1,8 lalu 1,5 × C) juga gagal di semua langkah, karena
     plato *goodput* satu *pod* dengan *shedding* ±0,85 × C. Desain berakhir di "ditinjau ulang sebelum pilot" setelah
     biaya *ladder* keluar.
2. **K-2 — faktor *shedding* mengubah dua hal sekaligus: penerimaan permintaan dan makna penghitung laju.**
   - Dengan `MAX_INFLIGHT_REQUESTS` = 0, *middleware* hanya meneruskan permintaan, dan deret "kedatangan" =
     `http_requests_total`, yang naik **saat respons selesai** [F, `admission_control.py`; `prometheus-values.yaml:153–159`;
     Part 19 §19.3.4].
   - Jadi pada kondisi mati sinyal laju adalah laju penyelesaian, sedangkan pada kondisi hidup sinyal itu laju
     kedatangan. Kebutaan pada kondisi mati sebagian terjadi karena definisi.
   - Pilot K1 menunjukkan *scrape* masih berjalan ±50 s setelah *onset* (H3 r1 membaca 10,1 → 11,5 → 7,7 req/s per
     *pod* sampai `FailedGetPodsMetric` pada +52 s; Part 08 §8.7). Penghitung kedatangan pada saat masuk akan membaca
     ±105 req/s di selang itu.
   - Akibatnya, klaim utama "*shedding* adalah prasyarat sinyal laju" tidak dapat dipisahkan dari "penghitung dihitung
     saat respons selesai".
3. **M-3 — H3 kembali ke paket "sinyal + jalur ukur" yang sudah ditutup K2 dengan H2p.**
   - CPU-hidup memakai metrik Resource lewat jalur CPU platform: *metrics-server* atau profil Performance, yang
     kesegarannya di GKE belum diketahui [BD]. Laju memakai Prometheus + *adapter*.
   - Target CPU-nya juga hasil kalibrasi (`AverageValue`), bukan konfigurasi praktisi. Jadi pilihan ini tidak memperoleh
     relevansi praktis, tetapi kehilangan kebersihan kontras.
   - H3 adalah satu-satunya hipotesis yang hasilnya belum dapat ditebak (M-2), jadi kelemahan ini mengenai bagian yang
     paling bernilai.

**Rekomendasi: jalankan topik A, dengan dua syarat sebelum *ladder*:**
- perbaikan K-1, K-2, M-3, M-5, dan M-6 (tabel di bawah; semuanya tanpa biaya *cloud*);
- persetujuan prinsip pembimbing atas judul, rumusan masalah, dan hipotesis (M-7).

Alasannya ada di bagian 2.2: hasil topik A hampir pasti konklusif, jam dan biayanya ±1/3–1/9 K2, dan desainnya lebih mudah
dibela. Uji konfirmatori tunggal K2 kemungkinan besar tidak konklusif pada r yang diperkirakan. Rekomendasi berbalik ke K2
atau ke "tesis K1 saja" pada kondisi di bagian 2.2.

**Jumlah BELUM BERBASIS: 12, bukan 5.**
- 6 di register: R03 (syarat jendela), R04, R08, R09, R11 (kriteria terima K untuk layanan ini), R33.
- 6 parameter yang menentukan titik buta dan dinamika CPU-mati belum tercatat sama sekali: *probe readiness*, *probe
  liveness*, uvicorn 1 *worker* + *backlog*, *pool* httpx + *timeout carrier*, periode inisialisasi CPU HPA + umur *pod*
  saat *onset*, dan *grace period* terminasi.
- Selain itu ada 5 label keliru: R15, R27, R34, R37, dan R32 (terlalu keras: ia turunan, bukan pilihan).
- Rincian di bagian 3.

**Yang harus selesai sebelum *ladder*** (semuanya US$0):

| # | Butir | Temuan | Perkiraan kerja |
|---|---|---|---|
| L1 | Ganti syarat "tidak runtuh" R03 dan kriteria terima K R11 dengan kriteria yang dapat dipenuhi layanan ini dan punya dasar: tidak buta, dan *goodput* selama tahan ≥ g × plato *goodput* satu *pod* (g dari derau ulangan *ladder*), sesuai arti asli verifikasi K1 "*goodput holds above C*" (= tidak runtuh). Tulis sebelum angka *ladder* terlihat | K-1 | ±0,5 hari teks + `calibrate`/`transient_rows` |
| L2 | Putuskan makna sinyal laju: (a) penghitung kedatangan saat masuk, aktif juga ketika K = 0 (rekomendasi); atau (b) klaim dan judul dipersempit ke "sinyal laju dari respons aplikasi" | K-2 | (a) ±0,5–1 hari kode + uji + kind; (b) teks |
| L3 | Ganti definisi "buta" dengan status yang mengukur HPA: metrik tidak tersedia, terbaca tetapi kurang, atau *pod* NotReady | M-6 | ±0,5 hari |
| L4 | Catat di register semua parameter yang menentukan titik buta dan dinamika CPU-mati; rumuskan ulang butir (c) gerbang 1 menjadi "HPA tetap memakai CPU *pod* NotReady" | M-5 | ±1–2 jam |
| L5 | Putuskan jalur CPU untuk CPU-hidup: H2p (jalur sama dengan laju) dengan CPU-mati tetap Resource, atau H2p-hidup sebagai konfigurasi ketujuh | M-3 | ±0,5 hari |
| L6 | Perbaikan *release channel* dan Autoscaling API/IAM (§23.12 butir 1–2; fakta dokumentasi terkonfirmasi), termasuk mengubah `create-cluster.sh` yang masih memakai `--release-channel None` | §23.12 | ±0,5–1 hari |
| L7 | Persetujuan prinsip pembimbing atas judul, rumusan masalah, dan hipotesis | M-7 | pertemuan + ±0,5 hari naskah |
| L8 | Koreksi angka B1-hidup (0,89, bukan ±0,60) di §23.2, §23.7, dan R34 | M-1 | menit |

## 1. Kelayakan dan keabsahan topik A untuk skripsi S1

### 1.1 Apakah rancangan 2 × 3 menjawab H1a, H1b, H2, dan H3 dengan *confidence* tinggi?

| Hipotesis | Kontras | Proksi K1 (Lampiran A.1) | Putusan yang paling mungkin | *Confidence* statistik | Informasi baru |
|---|---|---|---|---|---|
| H1a | B1-hidup − laju-hidup | B1 dengan *shedding* **0,888** (bukan ±0,60); H3 kampanye 0,096 → S1a ≈ 0,79 | didukung (bermakna) | sangat tinggi: p = 1/1024 bila 10/10 selisih positif | rendah: *autoscaler* yang menskalakan pasti lebih baik daripada 1 *pod* pada 2,1 × C |
| H1b | B1-mati − laju-mati | pilot v1: 0,996 vs 0,996; S1b ≈ 0 | setara praktis | sangat tinggi (P ≈ 1,00 pada SD 0,014–0,03) | rendah, dan tercampur makna penghitung (K-2) |
| H2 | laju-mati − CPU-mati | pilot v1: 0,996 vs 0,25 / 0,34 | didukung (bermakna, kecuali CPU-mati ikut runtuh) | sangat tinggi untuk arah: Wilcoxon hanya melihat tanda dan peringkat, jadi H2 lolos selama CPU-mati < laju-mati di setiap blok, **termasuk bila CPU-mati juga runtuh** (mis. 0,95 vs 0,996) | sedang (besar efek di GKE dengan target CPU baru) |
| H3 | CPU-hidup − laju-hidup | K1: 0,063 (konfigurasi lain); emulasi tinjauan K2 memberi S ≈ 0,7 × δ_min K2 pada r 1,9 | **tidak pasti**: "laju unggul (kecil)" atau "setara praktis" paling mungkin bila S3 ≈ 0,01–0,03 | sedang: P(tidak dapat disimpulkan) ≤ 7% hanya bila SD ≤ 0,031; 7–20% pada SD 0,037; sampai 47% pada SD 0,05 (Lampiran A.3) | tinggi, tetapi kontrasnya paling lemah (M-3) |

Kesimpulan 1.1:
- Rancangan ini menjawab H1a, H1b, dan H2 dengan keyakinan sangat tinggi, karena hasilnya hampir ditentukan pilot K1 dan
  mekanisme kode.
- Keyakinan itu sebagian dibeli dengan informasi yang rendah (M-2).
- H3 adalah satu-satunya pertanyaan terbuka. Jawabannya peka terhadap jalur CPU (M-3), terhadap δ (M-4), dan terhadap SD
  yang belum diketahui (m-3).

### 1.2 Apakah tiap kontras hanya mengubah satu hal?

| Kontras | Yang berubah menurut desain | Yang ikut berubah (temuan) | Penilaian |
|---|---|---|---|
| H1a (B1-hidup vs laju-hidup) | ada/tidaknya HPA laju | objek HPA + jalur *adapter* (bagian dari perlakuan) | satu hal, dalam arti "*autoscaler* laju sebagai paket" ✓ |
| H1b (B1-mati vs laju-mati) | ada/tidaknya HPA laju | — | satu hal ✓; tetapi lihat baris "faktor *shedding*" |
| H2 (laju-mati vs CPU-mati) | jenis sinyal | jalur ukur (Prometheus/*adapter* vs kubelet → *metrics-server* atau agen GKE); perlakuan *pod* NotReady (CPU Resource menyisihkan *pod* yang NotReady di dalam periode inisialisasi 5 menit; metrik Pods tidak); target yang dikalibrasi; **sinyal laju di sini = laju penyelesaian** (K-2) | paket ≥ 4 hal; §23.5.4 hanya menulis paket untuk H3 |
| H3 (CPU-hidup vs laju-hidup) | jenis sinyal "sebagaimana disediakan platform" | jalur ukur, kesegaran, perlakuan *pod* baru, g(N) (§23.5.4) | paket, dan diakui; mundur dari K2 (M-3) |
| Faktor *shedding* (tidak diuji langsung, tetapi menjadi dasar klaim H1) | penerimaan permintaan (K) | **makna penghitung laju** (penyelesaian → kedatangan) dan jumlah kerja basi di antrean *accept* | dua hal (K-2) |

### 1.3 Perancu yang belum tertutup

| Perancu | Status di v0.1 | Penilaian |
|---|---|---|
| Efek perlindungan langsung *shedding* | semua uji berada di dalam satu kondisi *shedding*, dan B1 ada di setiap blok | **tertutup untuk uji.** Angka dasarnya salah (M-1): pada keluaran primer efeknya hanya ±0,11 (0,996 → 0,888), bukan ±0,4 |
| Makna penghitung berubah bersama *shedding* | tidak disebut; §23.5.1 menulis "definisi sinyal identik di kedua kondisi" | **terbuka** (K-2) |
| Efek berurutan antar-*run* | urutan acak di dalam blok, *pod* baru setiap *run*, `RESET_WAIT` 120 s ≥ TIME_WAIT *conntrack* 120 s, cek *lag*-1 eksploratori | **cukup** [P]. *Pod* dihapus setiap *reset*, jadi kerja basi *pod* yang runtuh berhenti paling lambat setelah *grace period* 30 s. *Carrier-mock* hanya menerima beban sebanyak *throughput shipping*. Tidak ada mekanisme sisa yang lebih panjang dari 120 s yang saya temukan |
| Titik buta dan titik runtuh bergeser di GKE | syarat R03 + aturan R04 | **tidak tertutup**, karena syarat R03 sendiri cacat (K-1). Titik buta tanpa *shedding* (1,0–1,2 × C di K1) jauh di bawah λp, jadi sisi mati aman. Sisi hidup (runtuh K1 antara 2,1 dan 2,8 × C) memang dekat λp |
| *Readiness* sebagai *shedding* kasar pada kondisi mati | tidak disebut | **terbuka** (M-5). *Pod* NotReady keluar dari Endpoints, sehingga "mati" berarti "tanpa *admission control* di dalam *pod*", bukan "tanpa perlindungan" |
| Umur *pod* saat *onset* vs periode inisialisasi CPU HPA | tidak disebut | **terbuka** (M-5): menentukan apakah CPU *pod* yang NotReady masih dipakai HPA |
| g(N) pada CPU-hidup | kovariat R38 | cukup sebagai pelaporan; arahnya membantu CPU (memicu lebih awal), jadi bias ke "CPU unggul/setara" |
| Profil Performance HPA (jalur CPU) | dicatat, cek 17 | tercatat, tetapi nilai yang dimaksud tidak eksplisit (m-4) |

### 1.4 Aturan keputusan, Holm, δ, n ≥ 7, dan b = 10

| Butir | Klaim Part 23 | Cek | Putusan |
|---|---|---|---|
| Uji | Wilcoxon *signed-rank* eksak + HL | sama dengan K2 (`k2_stats.py`, diuji silang dengan `scipy`, Part 21 §21.9.1) | benar |
| Holm atas H1a, H2, H3 pada 0,025 satu sisi | 0,0083 / 0,0125 / 0,025 | aritmetika benar | benar secara prosedur. Dua catatan (m-1): (i) alasan "satu keluarga" tidak ditulis, padahal protokol gerbang 5 memintanya; (ii) H3 hanya dapat lolos bila H1a dan H2 lolos lebih dulu, jadi kehilangan pasangan B1-hidup karena DQ (n < 7) dapat memblokir H3 walau H3 sendiri jelas |
| "CPU unggul" pada tingkat Holm yang sama | ekor sebaliknya | wajar; setiap arah tetap ≤ 0,025 | benar |
| Kesetaraan lewat interval HL 95% di dalam ±δ = TOST 0,025 per sisi | — | benar (TOST pada α setara interval 1 − 2α; di sini 0,025 → interval 95%) | benar. Kalimat "tidak menambah peluang galat keluarga uji arah" benar dalam arti sempit, tetapi klaim kesetaraan adalah klaim konfirmatori dengan galatnya sendiri (≤ 0,025 per klaim). Tulis tingkat galat klaim gabungan (m-8) |
| n ≥ 7 | 1/2ⁿ ≤ 0,0083 | 1/128 = 0,0078 ✓; 1/64 = 0,0156 ✗ (langkah kedua 0,0125 juga butuh n ≥ 7) | benar |
| δ = 0,05 | "SLO p95 ≤ 1 s mengizinkan 5% permintaan lambat atau gagal" | kriteria SLO desain sendiri (R07) adalah p95 ≤ SLO **dan** *error* ≤ 1%. Anggaran galat SRE berlaku untuk satu layanan dalam satu periode, bukan margin selisih antar-konfigurasi | **dasar keliru** (M-4) |
| b = 10 | daya ≈ 1 untuk H1a/H2; H3 "tidak dapat disimpulkan" ≤ 7% | tereproduksi persis (Lampiran A.3) pada SD 0,024 / 0,031. Pada SD 0,037 (batas atas 80% SD K1, faktor Browne yang dipakai K2): 0,07–0,20 | aritmetika benar; kepekaan SD belum ditulis (m-3). Untuk H1a/H1b/H2 b hampir tidak relevan (efek besar, batas tanda) |
| Tabel daya H2 dengan sebaran normal (S2 = 0,10 → daya 0,29) | — | sebaran normal tidak cocok di dekat batas 0,996. Wilcoxon menilai tanda, jadi H2 tetap lolos selama CPU-mati < laju-mati di setiap blok | tabelnya menyesatkan ke arah pesimis. Yang perlu dikhawatirkan adalah besarnya efek, bukan daya (M-2) |

### 1.5 Yang berlebihan dan yang kurang

**Berlebihan**
- Empat dari enam konfigurasi per blok (B1-mati, B1-hidup, laju-mati, CPU-mati; 40 *run*, ±12 jam klaster) melayani uji
  yang hasilnya hampir pasti. B1-mati cukup di 7 blok bila H1b tetap bacaan interval (hemat 3 *run*, ±1 jam), atau H1b
  dijadikan bukti mekanisme deskriptif. Penghematannya kecil, jadi ini bukan perubahan wajib.
- Tabel daya H2 dengan sebaran normal (lihat 1.4).

**Kurang**
- Penghitung kedatangan yang tidak bergantung *shedding* (K-2).
- Kriteria "tidak runtuh" yang cocok untuk layanan ini (K-1).
- Register parameter mekanisme kondisi mati (M-5).
- Jalur CPU yang sama dengan laju untuk H3 (M-3).
- Aturan kalimat "kecil" seperti K2: "mengungguli" hanya untuk tingkat bermakna (m-2).
- Kepekaan SD untuk H3 (m-3).
- Rumusan "mati" yang tepat di lembar konstruk: tanpa *admission control* di dalam *pod*; perlindungan *readiness* dan
  Endpoints tetap ada.

### 1.6 Dapat dijelaskan dan dibela di depan penguji S1?

**Mudah dibela**
- Satu pertanyaan, rancangan faktorial 2 × 3 yang dapat digambar dalam satu tabel.
- Kontrol B1 di setiap blok.
- Efek besar dengan uji sederhana.
- Fenomena berasal dari pengamatan sendiri (pilot K1).
- Biaya kecil.

**Rawan**
- "Kalau sudah terlihat di pilot, apa yang baru?" Jawabannya harus jujur: formalisasi terkontrol ditambah H3.
- "Butanya karena *shedding* atau karena cara Anda menghitung?" (K-2). Tanpa perbaikan, pertanyaan ini tidak terjawab.
- "Dari mana 5%?" (M-4).
- "Dengan *shedding* pun 89% permintaan B1 buruk; perlindungannya di mana?" (M-1).

**Penilaian [P]:** setelah L1–L5, desain ini lebih mudah dibela daripada K2, karena rantai turunannya pendek: C_SLO → K,
L\*, T_CPU, λ0, λp. Tidak ada emulasi HPA, r antar-layanan, *bulkhead*, S_R, atau σ_B2.

## 2. Perbandingan topik A vs K2

### 2.1 Tabel per aspek

| Aspek | Topik A (Part 23 v0.1) | K2 (Part 19 v0.8.3) | Lebih baik |
|---|---|---|---|
| Pertanyaan | apakah *shedding* menentukan sinyal mana yang andal saat beban > kapasitas satu *pod*; plus CPU vs laju dengan *shedding* | efek jenis sinyal (CPU vs laju pada jalur dan pemicu sama) per jenis layanan, dan sinyal vs mekanisme integrasi (*adapter* vs KEDA) | A lebih sempit dan tajam; K2 lebih dekat ke proposal |
| Konfigurasi | 6: {B1, HPA CPU Resource, HPA laju} × *shedding* {mati, hidup} | 5: B1, B2, H2p, H3, K1 (KEDA), selalu dengan *shedding* | A lebih sederhana; K2 punya kontras sinyal yang lebih bersih (H2p) |
| Beban | *shipping* kode K1, *spike*, λp = 2,1 × C (kontinuitas K1), λ0 = 0,2 × C | *shipping* didesain ulang (*bulkhead* W = 10/25, skala *carrier* 0,55) + *auth*; *spike* + *gradual*; r = min antar-layanan dari λ_runtuh | A: objek uji tidak direkayasa; K2: r kemungkinan 1,5–1,9 (kopling *auth*) |
| Keluaran primer | fraksi permintaan buruk [120, 540) s | sama | sama |
| SLO | 1.000 ms (Nielsen); p95 dasar *shipping* K1 ±917 ms, jadi C_SLO rapuh | 1.000 ms; *shipping* disetel ke p95 500 ms | K2 (sela ke SLO lebih lebar) |
| Platform | GKE Standard zonal, N2D, empat *pool*; jalur CPU platform adalah bagian perlakuan | GKE yang sama; tidak ada konfigurasi yang memakai *metrics-server* | K2 lebih sedikit bergantung pada sifat platform yang belum diukur |
| Uji statistik | 3 uji arah (Holm) + 2 bacaan kesetaraan; Wilcoxon eksak | 1 uji konfirmatori (S *shipping spike*) + bacaan estimasi; Wilcoxon eksak; uji tanda untuk *gradual* | A: lebih banyak klaim dengan efek besar; K2: satu uji dengan efek kecil |
| Hipotesis | baru: H1a/H1b/H2/H3 (dirumuskan dari pilot K1) | Hipotesis 1–2 proposal dengan operasionalisasi ulang besar (P13, P18); Hipotesis 3 deskriptif | K2 (kata-kata proposal dipertahankan) |
| Kecocokan dengan proposal lama | rendah: judul berubah, KEDA dan "Efisiensi Resource" keluar dari judul usulan, RQ dan hipotesis baru, ±40% naskah ditulis ulang, butuh persetujuan pembimbing | sedang: judul tetap, KEDA tetap, RQ1 hanya sebagian (tanpa HPA CPU standar), konfirmasi pembimbing atas operasionalisasi dilewati pemilik (2026-10-23) | K2 |
| Repetisi | b = 10 tetap (n ≥ 7 + cadangan 3) | b = min(max(10, b_perlu), b_max); b_perlu 19 (r 1,9) sampai 36 (r 1,5) pada SD 0,024 | A (b tidak bergantung angka yang belum diketahui) |
| Mutu data | DQ1–DQ9; DQ6 hanya untuk konfigurasi hidup; gagal *scrape* setelah *onset* = keluaran | DQ1–DQ9 penuh; aturan henti B2 | setara; perubahan DQ6 di A benar |
| Jam dan biaya | *ladder* ±4,5 jam (sampai 6,5; batas keras usulan 12) + pilot ±4,0 + kampanye ±21,1 = **±30 jam (sampai ±36)**; pemakaian **±US$22–27** + biaya tetap | *ladder* ±17,1 jam (batas keras 32; semua kontinjensi ±41) + pilot ±10–20 + kampanye ±70 (b = 10) sampai ±252 (b = 36) = **±100–290 jam**; pemakaian **±US$75–220** + biaya tetap | A (±1/3–1/9) |
| Kalender | gerbang ±2 minggu [P] + persetujuan judul + naskah ±40% | *ladder* 3 hari klaster, pilot 20 *run*, kampanye 4–12 hari mesin; ±1–1,5 bulan [P]; selesai awal–pertengahan Desember tanpa kontinjensi | A, asalkan persetujuan pembimbing cepat |
| Risiko utama | K-1 (syarat *ladder* gagal), K-2 (klaim utama tercampur penghitung), H3 kecil, persetujuan judul | uji konfirmatori kemungkinan tidak informatif (S teremulasi < δ_min pada r ≤ 1,9; S kind negatif); premis *bulkhead*; banyak kontinjensi; *release channel* (berlaku untuk keduanya) | A: risikonya murah diperbaiki sebelum *ladder*; K2: risikonya bawaan rancangan (r dan efek kecil) |
| Orisinalitas (estimasi saya) | **±6/10.** Fenomenanya sudah dikenal sebagai tantangan produksi (Straesser dkk. ICPE 2022; AWS Builders' Library); TopFull 2024 menggabungkan kontrol beban dengan *autoscaler* Kubernetes. Studi terkontrol "*shedding* × sinyal HPA standar" tidak saya temukan | **±5/10.** CPU vs laju dan HPA vs KEDA sudah banyak dibandingkan; nilai baru ada pada penyamaan pemicu dan dekomposisi | A sedikit |
| Kemudahan dibela | tinggi setelah L1–L5; rawan di "apa yang baru" dan K-2 | rendah–sedang: rantai turunan lima tingkat, H2p dan *bulkhead* buatan, hasil paling mungkin "tidak dapat disimpulkan" | A |

### 2.2 Rekomendasi: jalankan yang mana

**Rekomendasi: topik A, setelah L1–L8.**

Alasan:
1. **Hasilnya hampir pasti konklusif.** H1a, H1b, dan H2 memberi putusan tegas pada b = 10, dan H3 informatif ke kedua
   arah. K2 mempertaruhkan seluruh kampanye pada satu uji dengan efek yang diprediksi di bawah δ_min pada r yang paling
   mungkin. Part 19 §19.3.7 sendiri memperkirakan P(Hipotesis 1 "didukung") ≈ 0,14 pada b = 10. Untuk skripsi S1 yang
   harus selesai sebelum akhir 2026, jawaban tegas lebih bernilai daripada jawaban yang lebih dekat ke proposal tetapi
   kemungkinan "tidak dapat disimpulkan".
2. **Biaya dan jam ±1/3–1/9 K2.** Anggaran cadangan (catatan privat pemilik) tetap tersedia untuk *run* ulang atau satu
   tingkat beban tambahan (R04 sebagai dosis–respons).
3. **Lebih mudah dibela.** Rantai keputusannya pendek, dan objek uji tidak direkayasa.
4. **Dengan perbaikan M-3, topik A memuat pertanyaan inti K2.** S = H2p − H3 dengan *shedding* pada *shipping spike* menjadi
   H3 topik A. Pertanyaan itu diajukan pada λp tetap 2,1 × C, tanpa kopling ke *auth*, sehingga masalah r rendah K2 tidak
   ada.

**Rekomendasi berbalik bila:**
- **(a)** pembimbing menolak perubahan judul dan hipotesis, atau mensyaratkan data baru yang menjawab RQ1–2 proposal (HPA
  vs KEDA). Pilihannya lalu K2, sebaiknya dalam bentuk ramping (*shipping spike* saja sebagai strata konfirmatori), atau
  tesis K1 saja dengan K2 sebagai saran lanjutan;
- **(b)** pemilik tidak menerima satu pun opsi K-2: penghitung kedatangan tidak diubah **dan** klaim tidak dipersempit.
  Klaim utama topik A lalu tidak dapat dibela, dan nilai tambahnya tinggal H3;
- **(c)** *ladder* GKE dengan kriteria L1 yang sudah diperbaiki menunjukkan tidak ada jendela beban: B1-hidup runtuh atau
  buta pada semua λp ≥ 1,5 × C, atau B1-mati tidak buta pada 2,1 × C. Topik A lalu tidak dapat diuji, dan K2 atau tesis K1
  saja menjadi jalan keluar;
- **(d)** kalender: bila persetujuan pembimbing (L7) belum ada sampai sekitar pertengahan November, waktu menulis ulang
  ±40% naskah menyempit. K2 (judul tetap) atau tesis K1 saja menjadi lebih aman;
- **(e)** K2 menerapkan r minimum informatif dan versi ramping, emulasi pada r final memberi S ≥ δ_min, dan b_perlu ≤ b_max.
  Kecocokan K2 dengan proposal lalu dapat mengalahkan keunggulan biaya topik A. Keputusan ini milik pemilik dan
  pembimbing.

## 3. Audit register parameter Part 23 §23.11

Kolom "dasar yang benar-benar ditemukan" berisi hasil cek saya, bukan kutipan desain.

| # | Parameter | Nilai | Label diklaim | Dasar yang benar-benar ditemukan | Putusan | Cara memperoleh dasar | Kepekaan (penilaian saya) |
|---|---|---|---|---|---|---|---|
| R01 | Layanan uji | *shipping*, kode K1, `BULKHEAD_SLOTS` 0 | B | pilot K1: H3/K1 *shipping* tidak pernah menskalakan, H2 menskalakan [F, Part 08 §8.7]; *auth* tidak buta [F] | berbasis | — | tinggi untuk generalisasi (satu proses *async*) |
| R02 | Pola dan bentuk *run* | *spike* 720 s | B-konv | `rateStages` K1 [F] | berbasis | — | klaim bersyarat *spike* |
| R03 | Puncak dan syarat jendela | λp = 2,1 × C_SLO; B1-mati buta **dan** B1-hidup *goodput* ≥ C_SLO setelah 60 s | B-konv + B-rumus | rasio: kontinuitas K1, tetapi asal 105 req/s di K1 *ad hoc* (Part 08 §8.5, "*pick the best path*"). **Syarat *goodput*: data K1 41,5–43,7 req/s < 50 (Lampiran A.2)** | rasio berbasis (asal *ad hoc* wajib disebut); **syarat BELUM BERBASIS untuk layanan ini** (K-1) | ganti dengan "tidak buta + *goodput* tahan ≥ g × plato satu *pod*", g dari derau ulangan *ladder* | **tinggi**: menentukan apakah desain dapat berjalan |
| R04 | Aturan bila R03 gagal | 2,1 → 1,8 → 1,5 × C | BB (DEC) | tanpa sumber; dengan syarat sekarang **pasti terpakai dan pasti gagal** | BB (dikonfirmasi) | dosis–respons dua tingkat, atau titik tengah jendela terukur | naik dari sedang ke **tinggi** selama K-1 belum diperbaiki |
| R05 | Beban dasar | λ0 = 0,2 × C | B-konv | rasio K1 [F]; asal K1 *ad hoc* sudah disebut | berbasis (konvensi kontinuitas) | — | rendah (CPU 54m pada 10 req/s vs T_CPU ±275m [H]) |
| R06 | SLO | 1.000 ms | B-konv | NN/g Nielsen [F, Part 19 dan tinjauan K2] | berbasis | — | **tinggi untuk C_SLO** (p95 dasar 917 ms, sela 83 ms); rendah untuk H1–H2 |
| R07 | Kriteria langkah *ladder* | p95 ≤ SLO, *error* ≤ 1% | B-konv | aturan *ladder* K1 [F] | berbasis | — | C_SLO |
| R08 | C_SLO: 3 ulangan semua lolos | — | BB (DEC) | aturan K2; satu kegagalan sporadis menghentikan jalan aturan (*ladder* K1 v2: *shed* 0,84% pada C; Part 21 V1) | BB (dikonfirmasi) | batas atas interval *error* gabungan ≤ 1% | rendah untuk H3; sedang untuk λp/C |
| R09 | Satu sesi *ladder* | 1 | BB (DEC) | — | BB (dikonfirmasi) | sesi kedua bila pilot menunjukkan C bergeser | rendah–sedang |
| R10 | Batas *in-flight* | K = ⌈C × SLO⌉ | B-rumus | Hukum Little memberi waktu tinggal rata-rata, bukan batas; pada antrean penuh p95 permintaan diterima ±1,3 s > SLO [F, *ladder* v2 p95 ok 1.264–1.364 ms] | berbasis (rumus); akibatnya lihat M-1 | — | sedang |
| R11 | Putaran K dan kriteria terima K | putaran 1 tanpa K; ≤ 3 putaran; "kriteria terima K" Part 19 §19.3.3 | B-rumus / DEC | kriteria Part 19 ("tidak ada *shedding* ≤ C_SLO; *goodput* bertahan ≥ C_SLO di atas C_SLO") **gagal pada data K1** (*shed* 0,84% pada 50; *goodput* 42–44 di atas C). Cadangan K = ⌈C × p99⌉ = 48 juga gagal | **BELUM BERBASIS untuk layanan ini** (K-1) | kriteria "tidak runtuh" berbasis plato (L1) | tinggi (menentukan K final) |
| R12 | *Shedding* mati | `MAX_INFLIGHT_REQUESTS` = 0 | B | kode [F] | berbasis untuk nilai; "hanya mengubah penerimaan" **tidak** benar (K-2) | — | — |
| R13 | Skala *carrier* | 1,0 | B-konv | kontinuitas K1 [F] | berbasis | — | **tinggi** untuk C_SLO dan fraksi lambat (Part 23 menulis "sedang") |
| R14 | Pengecualian *shedding* | `/metrics`, `/health`, `/ready` | B | `EXEMPT_PREFIXES` [F] | berbasis | — | tinggi |
| R15 | Sinyal laju | dilayani + ditolak, *handler* beban | B-rumus | cek 1 kind ≤ 0,04% [F], tetapi **hanya dengan *shedding* hidup**. Pada kondisi mati deret ini = laju penyelesaian | **label keliru (sebagian)**: berbasis untuk hidup; untuk mati bukan "kedatangan" | penghitung saat masuk (K-2 a) atau label "penyelesaian" untuk mati | **tinggi** untuk H1b dan H2 (Part 23 menulis "rendah") |
| R16 | Ambang laju | L\* = 0,8 × C | B-konv | dok HPA 80% dipindah ke C_SLO [F, Part 19] | berbasis | — | sedang |
| R17 | Target CPU | Resource, `AverageValue` = CPU(1,1 L\*)/1,1 | B-rumus | dok K8s: "*If a target raw value is set, the raw metric values are used directly*" [F]; toleransi 10% di halaman konsep GKE HPA [F] | berbasis; catat bahwa ini bukan konfigurasi praktisi (M-3) | — | tinggi untuk H3 |
| R18 | Toleransi cek pemicu | ± maks(0,03; 2 × SD 3 ulangan) | B-rumus | derau terukur | berbasis | — | rendah |
| R19 | *Behavior*, min, maks | bawaan; 1; 100 | B / B-konv | dok HPA (*scale-up* 100% atau 4 *pod* per 15 s; *scale-down* 300 s) [F] | berbasis | — | nol selama DQ7 tidak menyala; risiko CPU-mati lihat m-6 |
| R20 | Jalur metrik laju | `rate` 1m, *scrape* 15 s, evaluasi 15 s, *relist* 15 s, `metrics-max-age` 1m | B-konv / B-rumus | Part 21 F19, F23 [F] | berbasis | — | sedang |
| R21 | Profil HPA GKE | "dicatat; bawaan platform" | B | dok GKE: otomatis di Standard ≥ 1.33 bila syarat terpenuhi (Autoscaling API, `roles/autoscaling.metricsWriter` untuk semua SA *node*) [F]. Halaman *how-to* tidak menyebut metrik mana yang terpengaruh atau jalurnya; jalur `gke-metrics-agent` hanya dari catatan rilis yang dikutip Part 19 [BD untuk dokumen sekarang] | fakta berbasis; **nilai yang dimaksud belum eksplisit** (m-4) | tulis "performance, syarat dipenuhi dan diverifikasi" | sedang–tinggi untuk H3 |
| R22 | Langkah per *run* | 120 / 120 / U(0, 15) / 30 s | B-rumus / B | Part 19 §19.3.10 [F]; kind 1.023–1.086 s [F] | berbasis | — | rendah; tetapi menentukan umur *pod* saat *onset* (X5) |
| R23 | k6 | 0.46.0; VU ⌈1,5 × λp × 5⌉; *timeout* 5 s | B / B-konv | Part 17; pilot K1 kondisi mati memakai ≤ 527 dari 788 VU [F] | berbasis | — | rendah |
| R24 | *Request*/*limit* | 250m/500m | B-konv | kontinuitas K1 | berbasis (batasan) | — | tinggi untuk batas jenuh CPU (rasio maks CPU/T_CPU ±500/275 ≈ 1,8 [H]) |
| R25 | Platform | GKE, N2D Milan, empat *pool* | DEC + [F] | perkakas ada; anggaran (catatan privat pemilik); N2D Milan [F, Part 19, tidak dicek ulang] | berbasis lewat alasan kelayakan dan cek 17 | — | sedang (jalur CPU) |
| R26 | Keluaran primer | fraksi buruk [120, 540) | B-konv | Beyer dkk. 2016; `k2_raw.py` | berbasis | — | — |
| R27 | δ | 0,05 | B-konv | anggaran galat SRE tidak mendefinisikan margin antar-konfigurasi; kriteria desain sendiri membatasi kegagalan 1%; δ_min K2 pada r = 2,1 = 0,019 | **label keliru**; menjadi DEC yang berbasis lewat kepekaan **untuk tingkat "bermakna"** (½ × dan 2 × dilaporkan), tetapi tidak untuk klaim "setara" H3 | M-4 | **tinggi untuk H3** (P(setara) 0,18–0,50 bila S3 = 0,02–0,025) |
| R28 | Uji | Wilcoxon + HL | B-konv | Hollander & Wolfe; kode teruji [F] | berbasis | — | — |
| R29 | α dan multiplisitas | 0,025; Holm 3 uji | B-konv | Holm (1979) | berbasis; alasan keluarga belum ditulis (m-1) | tulis alasannya | rendah |
| R30 | Kesetaraan | interval 95% di ±δ | B-konv | TOST ↔ interval 1 − 2α (Schuirmann 1987) | berbasis | — | — |
| R31 | Jumlah blok | 10 | B-rumus (proksi K1) | tereproduksi (Lampiran A.3); proksi dari kontras K1 dengan konfigurasi lain | berbasis, dengan deviasi tercatat | baris SD 0,037 dan 0,05 (m-3) | sedang (H3) |
| R32 | Cadangan blok | 3 | BB (DEC) | turunan: b − n_min = 10 − 7 | **label terlalu keras**: berbasis (aritmetika dari R31 dan n ≥ 7) | — | rendah |
| R33 | Pilot | 2 blok × 6 | BB (DEC) | — | BB (dikonfirmasi). Catatan: 2 selisih tidak memberi "orde SD" yang berarti | 1 blok cukup untuk gladi; 2 blok wajar sebagai cadangan | rendah |
| R34 | B1 di setiap blok | 10 blok | B | keputusan dapat dibela (kontras di dalam blok), tetapi **dasar faktual yang ditulis salah**: "±99% → ±60% buruk" vs data 0,996 → 0,888 | **label keliru (dasar)** | ganti dasar: kontras H1a dan H1b di dalam blok | — |
| R35 | DQ | DQ6 hanya hidup; gagal *scrape* setelah *onset* = keluaran | B | `k2_dq.py:181–205` [F]; logikanya benar | berbasis | — | tinggi |
| R36 | T_cukup | Ready ≥ ⌈λp/C⌉ | B-rumus | — | berbasis | — | — |
| R37 | Status sinyal buta | `ScalingActive=False`/`FailedGetPodsMetric`, `up` = 0, kedatangan < 95% k6 | B | `k2_analysis.py:779–783` adalah definisi **per langkah *ladder***, bukan per *run*; pada kondisi mati "< 95%" benar menurut definisi | **label keliru (konstruk)** (M-6) | status tiga komponen yang mengukur HPA | tinggi (mekanisme H1/H2) |
| R38 | Kovariat g(N) | CPU per *pod*/permintaan per N | B-rumus | Part 19 §19.3.1 (kind 1,25–1,9 ×) [F, indikatif] | berbasis | — | sedang (H3) |
| X1 | *Probe readiness* | `/ready`, *period* 15 s, *timeout* 10 s, *failureThreshold* 6, *initialDelay* 5 s | — (tidak tercatat) | templat `deployment-shipping-rate-service.yaml` [F] | **BB (tidak tercatat)** | B-konv kontinuitas K1 | **tinggi untuk CPU-mati**: menentukan kapan *pod* runtuh keluar dari Endpoints (±75–100 s setelah *onset* [H]) |
| X2 | *Probe liveness* | `/health`, 60 s, *timeout* 15 s, *failureThreshold* 10 | — | templat [F]; *restart* ±9,5 menit setelah *onset* (Part 08 §8.7) | **BB (tidak tercatat)** | B-konv kontinuitas K1 | rendah (di luar jendela) |
| X3 | uvicorn | 1 *worker*, `--backlog 2048` | — | `Dockerfile` [F] | **BB (tidak tercatat)** | B-konv kontinuitas K1; *backlog* = bawaan uvicorn | **tinggi**: menentukan titik buta dan kerja basi |
| X4 | Klien *carrier* | *pool* httpx 80, `CARRIER_TIMEOUT_SECONDS` 10 | — | Part 08 §8.5; templat [F] | **BB (tidak tercatat)** | B-konv kontinuitas K1 | sedang |
| X5 | Periode inisialisasi CPU HPA dan umur *pod* saat *onset* | 5 menit / 30 s (bawaan, tidak dapat diubah di *control plane* terkelola [P]); umur *pod* saat *onset* ±250–270 s [H, kind `metadata.json` + `STABILIZE_WAIT` 120 s] | — | dok K8s HPA [F] | **BB (tidak tercatat)** | [F] dokumentasi + catat umur *pod* dan transisi Ready per *run* | **tinggi untuk H2** (M-5) |
| X6 | *Grace period* terminasi | 30 s (bawaan) | — | bawaan Kubernetes | **BB (tidak tercatat)** | B (bawaan) | rendah (menutup efek berurutan) |

### 3.1 Rekap

| Putusan | Jumlah | Entri |
|---|---|---|
| BELUM BERBASIS di register | 6 | R03 (syarat), R04, R08, R09, R11, R33 |
| BELUM BERBASIS karena tidak tercatat | 6 | X1–X6 |
| **Total BELUM BERBASIS** | **12** (klaim Part 23: 5) | tinggi: R03, R11, X1, X3, X5; sedang: R04, X4; rendah: R08, R09, R33, X2, X6 |
| Label keliru | 5 | R15, R27, R34, R37; R32 terlalu keras (BB → berbasis) |
| Nilai belum eksplisit | 1 | R21 |
| Kepekaan diremehkan | 3 | R13, R15, R04 |

### 3.2 Klaim perilaku *tool*/platform yang dicek ke dokumentasi resmi (dibaca 2026-10-26)

| Klaim Part 23 | Sumber | Hasil |
|---|---|---|
| HPA Resource CPU dengan `AverageValue` | kubernetes.io, *Horizontal Pod Autoscaling*: "*If a target raw value is set, the raw metric values are used directly*" | **benar** |
| *Metrics-server* mengambil CPU dari kubelet | README *metrics-server*: "*collects resource metrics from Kubelets*" (diagram: `/metrics/resource`), "*collecting metrics every 15 seconds*" | **benar** |
| Perilaku HPA saat metrik hilang | kubernetes.io: *pod* tanpa metrik "*set aside*" dan dipakai menyesuaikan jumlah akhir; untuk CPU, *pod* yang "*has yet to become ready … or possibly is unhealthy*" juga disisihkan; *initial-readiness-delay* 30 s, *cpu-initialization-period* 5 menit; bila metrik gagal diambil dan yang lain menyarankan turun, penskalaan dilewati | **benar**; tetapi sisi "*unhealthy*" untuk CPU belum dipakai desain (M-5) |
| Bawaan *behavior* HPA | kubernetes.io: *scale-up* 100% atau 4 *pod* per 15 s, *selectPolicy* Max; *scale-down* 300 s | **benar** |
| Toleransi 10% di GKE | halaman konsep GKE HPA: "*uses a tolerance value of 10%*" | **benar** |
| Profil Performance HPA | halaman *how-to* GKE: "*improves the reaction time*"; otomatis di Standard ≥ 1.33 pada klaster yang memenuhi syarat; syarat Autoscaling API dan `roles/autoscaling.metricsWriter` pada semua SA *node*; menaikkan *request* `gke-metrics-agent`. Halaman ini **tidak** menyebut metrik mana yang terpengaruh atau jalurnya | syarat **benar**; jalur CPU lewat `gke-metrics-agent` hanya dari catatan rilis yang dikutip Part 19 [BD di dokumen sekarang] |
| *Release channel* untuk akun baru | GKE *release channels*: "*No channel* … *is a deprecated configuration option, only allowed for existing customers*"; "*New customers can't create or update their cluster to use this configuration option*"; lingkup *No minor or node upgrades* sampai akhir dukungan; *No upgrades* sampai 90 hari | **benar**; §23.12 butir 1 sesuai dokumentasi. `scripts/k2/gke/create-cluster.sh` masih memakai `--release-channel None` (belum diubah) |

### 3.3 Klaim angka K1 yang dicek ke berkas dan data

| Klaim Part 23 | Hitung ulang | Status |
|---|---|---|
| Pilot v1 *shipping*: B1 *error* 99,14%; H2 28,33%, 240 s, +64/+49 s; H3 99,18%, 410 s, tidak pernah menskalakan, `FailedGetPodsMetric` sejak +52 s | Part 08 §8.7 baris 187–191, 218–221; fraksi buruk B1 0,996/0,996, H2 0,250/0,338, H3 0,997/0,996 (Lampiran A.1) | **benar** |
| *Ladder* v2 *shipping* K = 48 terluar: 105 req/s → 42,36 / 59,66% / 0 *timeout*; runtuh 105–140 | `ladder.json` (070814Z) | **benar** |
| Kampanye: H2 *error* median 10,64%, H3 5,19%; fraksi buruk rerata 0,159 / 0,096 | `k1fb.py`: 0,1589 / 0,0957; SD selisih berpasangan 0,0238, tak berpasangan 0,0312; S = 0,0632 | **benar** |
| *Ladder* v1: 50 req/s p95 930 ms; 60 req/s gagal 100% | Part 08 §8.5 baris 131 | **benar** |
| "B1-hidup ±0,60" (§23.7) dan "±99% → ±60% buruk" (R34) | B1 kampanye (K = 48): fraksi buruk **0,874 / 0,885 / 0,864 / 0,949 / 0,871** (gagal 0,58–0,60, lambat 0,28–0,35) | **salah** (M-1); 60% adalah porsi ditolak, bukan fraksi buruk |
| KEDA pilot sempat ke 2 *pod* lalu kembali ke 1 | Part 08 §8.6 baris 168–170 | **benar** |
| Kind: CPU per permintaan 1,25–1,9 × kurva *ladder*; DQ6 porsi minimum ≥ 0,98; cek 1 ≤ 0,04%; durasi *run* 1.023–1.086 s | Part 21 §21.5, §21.8, §21.13 V28 | **benar** (indikatif) |
| c ≈ US$0,7507 per jam klaster | Part 22 §22.8 | **benar** |
| Jam *ladder* 272 menit; pilot ±4,0; kampanye ±21,1; total ±29,6 | dihitung ulang dari langkah §23.8 | **benar** |

## 4. Temuan

Format: **bukti** → **akibat** → **saran** → **biaya perbaikan** → **sebelum *ladder*?**

### Kritis

**K-1. Syarat jendela R03 dan kriteria terima K (R11) tidak dapat dipenuhi oleh layanan yang dipilih.**
- *Bukti:*
  - Syarat: Part 23 §23.8 butir 3 dan R03 ("B1-hidup: *goodput* k6 t 190–540 s ≥ C_SLO"); R11 merujuk "kriteria terima
    K" Part 19 §19.3.3 ("tidak ada *shedding* pada laju ≤ C_SLO, dan *goodput* bertahan ≥ C_SLO pada langkah di atas
    C_SLO").
  - *Ladder* v2 K1 dengan K = 48 terluar [F, `experiment-results-openloop/analysis/ladder.json`, *ladder*
    `…070814Z`]:
    - 50 req/s: *goodput* 49,58, *shed* 0,84%;
    - 60 / 80 / 105 req/s: *goodput* **44,43 / 43,34 / 42,36**, dengan C = 50.
  - Kampanye K1, B1 *shipping spike* (= B1-hidup pada 2,1 × C): *goodput* k6 t 190–540 s **43,42 / 43,12 / 43,74 / 41,54 /
    43,60** req/s; yang ≤ 1 s hanya 5–14 req/s [H, Lampiran A.2].
  - Penyebab: biaya menolak memakai CPU sampai *limit* 500m, dan p95 permintaan diterima naik ke 1,3 s. Plato satu *pod*
    dengan *shedding* ±0,85 × C.
  - Asal kriteria: verifikasi K1 di `experiment-results-openloop/pilot-config.env:20–22` berbunyi "*goodput holds above
    C*", dan dinyatakan lolos dengan *goodput* 42–44. Artinya di K1 kalimat itu berarti "tidak runtuh". Part 19 §19.3.3
    menerjemahkannya menjadi angka "≥ C_SLO".
- *Akibat:*
  - Transien B1-hidup gagal pada 2,1 × C.
  - R04 menurunkan λp ke 1,8 lalu 1,5 × C. Semuanya di atas C, jadi semuanya gagal.
  - Desain berhenti di "ditinjau ulang sebelum pilot" setelah *ladder* dibayar. Kriteria K juga gagal, termasuk
    cadangannya K = 48.
  - λ_runtuh_hidup menurut "aturan K2" (§23.8) ≈ 1,2 × C, sehingga λp = 2,1 × C "di atas runtuh" menurut definisi desain
    sendiri.
  - Bila kriteria dilonggarkan setelah angka *ladder* terlihat, itu keputusan pasca-data.
- *Saran:*
  - Tulis sebelum *ladder*. "Tidak runtuh" pada λp kandidat = (i) tidak buta (penghitung ≥ 95% laju k6, `up` = 1,
    Ready); **dan** (ii) *goodput* rata-rata k6 t 190–540 s ≥ g × plato *goodput* satu *pod*. Plato = median *goodput*
    langkah kelebihan beban *ladder* pada K final. g = 1 − 2 × koefisien variasi *goodput* antar-ulangan *ladder* [usulan
    B-rumus]. Ini setia pada arti verifikasi K1.
  - Kriteria terima K = "*shed* pada C_SLO ≤ 1% (sesuai kriteria *error* R07) dan tidak runtuh sampai λp".
  - Di naskah, B1-hidup ditulis apa adanya: degradasi bertahap, bukan pelayanan pada kapasitas penuh.
- *Biaya:* ±0,5 hari teks + perubahan kecil `k2_analysis.py calibrate` / `transient_rows`; US$0.
- *Sebelum ladder:* **ya** (penghalang).

**K-2. Faktor *shedding* juga mengubah makna sinyal laju; klaim utama tercampur cara menghitung.**
- *Bukti:*
  - Kode `admission_control.py`: bila `max_inflight <= 0`, *middleware* langsung meneruskan permintaan. Penghitung
    `http_requests_shed_total` hanya naik saat menolak. Tidak ada penghitung saat masuk [F].
  - Aturan perekaman `prometheus-values.yaml:153–159` menjumlahkan `http_requests_total` (*Instrumentator*, naik saat
    respons selesai; Part 19 §19.3.4) dan *shed*. Jadi pada kondisi mati deret "kedatangan" = laju penyelesaian [F].
  - Kebutaan sudah terjadi sebelum *scrape* gagal. Pilot K1 H3 r1 masih membaca 10,1 → 11,1 → 11,5 → 7,7 req/s per *pod*,
    dan `FailedGetPodsMetric` baru muncul pada +52 s (Part 08 §8.7 butir 1). Selama ±50 s *scrape* berjalan, tetapi
    penghitung penyelesaian melaporkan ±10 dari 105 req/s.
  - `k2_analysis.py:779–783` menandai "buta" bila deret < 95% laju k6. Pada kondisi mati hal ini benar setiap kali
    *goodput* < 95%, jadi syarat *ladder* "B1-mati harus buta" (§23.8 butir 3) terpenuhi menurut definisi.
  - Part 08 §8.9 menolak penghitung kedatangan karena "*still not scrapeable from a collapsed pod*", tetapi data yang sama
    menunjukkan *scrape* bertahan ±50 s.
- *Akibat:*
  - "Definisi sinyal identik di kedua kondisi" (§23.5.1) benar di kode, tetapi salah dalam arti.
  - H1b dan H2 mengukur "*shedding* + penghitung kedatangan" vs "tanpa *shedding* + penghitung penyelesaian". Klaim (1)
    "*shedding* adalah prasyarat sinyal laju" tidak dapat dibedakan dari "penghitung yang dihitung saat respons selesai
    tidak melihat kelebihan beban".
  - Butir (b) lembar konstruk gerbang 1 ("saklar … hanya mengubah penerimaan") tidak dapat lolos.
  - Penguji dengan latar praktik (penghitung di *ingress* atau *gateway*) akan menanyakan ini lebih dulu.
- *Saran (pilih sebelum *ladder*):*
  - **(a) rekomendasi:** tambah penghitung kedatangan saat masuk, misalnya `http_requests_arrived_total`.
    - Dinaikkan di *middleware* terluar sebelum cek K, untuk *handler* beban saja, dan aktif juga ketika K = 0.
    - Pakai sebagai sinyal laju di keenam konfigurasi.
    - Mati vs hidup lalu hanya berbeda pada penerimaan, dan definisi sinyal benar-benar identik.
    - H1b menjadi pertanyaan terbuka: apakah *scrape* bertahan cukup lama untuk keputusan pertama. Nilai ilmiahnya naik
      (lihat M-2).
    - Uji unit + cek 1 kind diulang untuk kondisi mati.
  - **(b)** pertahankan kode. Klaim, judul, dan BAB 3 dipersempit menjadi "sinyal laju yang dihitung dari respons
    aplikasi". Butir (b) gerbang 1 ditulis ulang, dan ini dicatat sebagai batasan konstruk.
- *Biaya:* (a) ±0,5–1 hari kode + uji + satu blok kind; (b) teks. US$0.
- *Sebelum ladder:* **ya** (menentukan apa yang diukur *ladder* butir 3 dan cek ulang kind §23.12 butir 4).

### Mayor

**M-1. Angka dasar efek perlindungan dan B1-hidup salah.**
- *Bukti:*
  - §23.7 baris H1a: "B1-hidup ±0,60". R34: "±99% → ±60% buruk tanpa penskalaan". §23.2: "dengan *shedding* ±60% ditolak
    tetapi tetap melayani".
  - Data: B1 kampanye K1 (K = 48) fraksi buruk 0,864–0,949 (rerata 0,888). Gagal 0,58–0,60 ditambah lambat 0,28–0,35.
    p95 permintaan diterima 1.305–1.767 ms > SLO [H, Lampiran A.1–A.2].
- *Akibat:*
  - Pada keluaran primer, efek perlindungan langsung hanya ±0,11 (0,996 → 0,888), bukan ±0,4.
  - Narasi "*shedding* sudah memperbaiki mutu tanpa penskalaan" berlebihan.
  - H1a tidak dirugikan: S1a ≈ 0,79, lebih besar dari asumsi.
- *Saran:* koreksi ketiga tempat. Laporkan komposisi (ditolak, *timeout*, lambat). Tulis bahwa dengan K = C × SLO
  permintaan yang diterima satu *pod* kewalahan tetap lambat: Little memberi 48 / 43 ≈ 1,1 s rata-rata.
- *Biaya:* menit. *Sebelum ladder:* tidak wajib, tetapi murah (L8).

**M-2. Tiga dari empat hipotesis hampir pasti; informasi baru terkonsentrasi di H3.**
- *Bukti:*
  - Pilot K1: B1-mati 0,996, laju-mati 0,996, CPU-mati 0,25/0,34; B1-hidup 0,888 vs H3 0,096 (Lampiran A.1).
  - Wilcoxon menilai tanda dan peringkat, jadi H2 lolos dengan p = 1/1024 selama CPU-mati < laju-mati di setiap blok,
    termasuk bila CPU-mati juga runtuh.
  - Part 23 §23.13 sendiri menulis "Hasil H1a dan H2 sebagian dapat ditebak". Part 19 §19.4.7 sebelumnya menolak
    "hipotesis tanpa *load shedding* (sudah dijawab pilot K1)".
- *Akibat:*
  - 40 dari 60 *run* kampanye (±12 jam) melayani uji yang hasilnya dapat ditebak.
  - Pertanyaan "apa yang baru?" hanya dapat dijawab dengan H3 dan kuantifikasi.
  - Tabel daya H2 berbasis normal mengalihkan perhatian dari risiko yang sebenarnya, yaitu besarnya efek CPU-mati di GKE
    dengan T_CPU ±275m (rasio CPU/target maksimum ±1,8, bukan ±4 seperti target 50% di pilot) [H].
- *Saran:*
  - (1) Perbaikan K-2 (a) sudah membuat H1b (dan sebagian H2) terbuka.
  - (2) Baca H2 sebagai besar efek (HL terhadap δ), bukan arah saja; arah hampir pasti.
  - (3) Di BAB 1 dan 3, tulis terang bahwa H1a dan H2 adalah formalisasi pengamatan pilot, dan sebut kontribusinya.
  - (4) Opsional: B1-mati hanya di 7 blok.
- *Biaya:* teks. *Sebelum ladder:* tidak (sebelum pembekuan).

**M-3. H3 adalah paket sinyal + jalur ukur; topik A mundur dari kontras bersih K2.**
- *Bukti:*
  - Part 23 §23.5.4 (jalur berbeda; perlakuan *pod* baru berbeda); R17, R21.
  - Dokumentasi GKE tidak memberi angka kesegaran jalur CPU [F].
  - Di K1, sebagian keunggulan laju berasal dari bacaan CPU AKS yang berganti tiap ±61 s (Part 23 §23.4 sendiri).
  - H2p sudah ada sebagai templat (`infrastructure/k2/templates/h2p.yaml`) dengan jalur, jendela, deret aturan, dan tipe
    metrik yang sama dengan laju.
  - Target CPU di topik A dikalibrasi (`AverageValue`), jadi CPU Resource di sini juga bukan konfigurasi praktisi.
- *Akibat:*
  - "Laju unggul" dapat berasal dari jalur CPU yang lambat. "Setara" dapat menutupi jalur CPU GKE yang cepat.
  - H3 adalah satu-satunya hipotesis yang belum dapat ditebak (M-2), tetapi kontrasnya paling kabur.
- *Saran:*
  - **(a) rekomendasi:** CPU-hidup memakai H2p (jalur sama dengan laju; pemicu sama).
    - CPU-mati tetap Resource, karena mekanisme H2 membutuhkan jalur kubelet dan penyaring Ready H2p membuang *pod*
      NotReady.
    - Tidak ada uji yang membandingkan CPU-mati dengan CPU-hidup, jadi jalurnya boleh berbeda.
    - H3 lalu sama dengan uji konfirmatori K2 (S = H2p − H3), tetapi pada λp tetap 2,1 × C.
  - **(b)** pertahankan CPU Resource dan tambah H2p-hidup sebagai konfigurasi ketujuh (+10 *run*, ±3 jam, ±US$2).
  - Pada kedua opsi, cek 17 tetap deskriptif.
- *Biaya:* ±0,5 hari (*runner*, cek pemicu H2p sudah ada di `k2_checks.py`); (b) juga ±US$2. *Sebelum ladder:* **ya**
  (cek pemicu *ladder* butir 5 harus tahu jalur CPU mana yang dikalibrasi).

**M-4. δ = 0,05 berdasar pada pembacaan anggaran galat yang keliru.**
- *Bukti:*
  - R27: "SLO p95 ≤ 1 s mengizinkan 5% permintaan lambat atau gagal". Tetapi R07 (kriteria SLO desain ini) adalah p95 ≤
    SLO **dan** *error* ≤ 1%, jadi anggaran kegagalan 1%.
  - Anggaran galat SRE adalah 1 − target SLO satu layanan dalam satu periode, bukan margin selisih antar-konfigurasi.
  - δ_min K2 (efek yang K2 sebut "penting") pada r = 2,1 = (1 − 1/2,1) × 15 / 420 = 0,019 [H].
  - Simulasi: pada S3 = 0,02–0,025, P("setara praktis") = 0,18–0,50 untuk SD 0,024–0,037 (Lampiran A.3).
  - §23.7: "Kesetaraan hanya andal pada margin δ = 0,05". Margin dipilih di tempat yang dapat dicapai daya.
- *Akibat:* H3 dapat dinyatakan "setara praktis" untuk efek 2–2,5 × efek yang di K2 disebut penting. Jawaban atas "dari
  mana 5%?" lemah, dan penguji yang membandingkan kedua desain menemukan dua definisi "penting".
- *Saran (pilih satu):*
  - (a) label DEC dengan argumen terbuka. Tingkat ½ × dan 2 × δ tetap bagian dari putusan.
  - (b) δ untuk "bermakna" dari mekanisme, yaitu satu siklus HPA (0,019) seperti K2. Klaim "setara" untuk H3 dibuang
    (n = 10 tidak cukup untuk margin 0,019) dan diganti estimasi interval. δ = 0,05 hanya dipakai untuk H1b, yang
    margin-nya tidak menentukan hasil.
  - Rekomendasi: **(b)**. Lebih jujur dan selaras dengan K2.
- *Biaya:* teks + parameter `decision_level`. *Sebelum ladder:* tidak (sebelum pembekuan).

**M-5. Parameter yang menentukan titik buta dan dinamika CPU-mati tidak terdaftar; "mati" bukan "tanpa perlindungan".**
- *Bukti:*
  - Templat *Deployment*: *readiness* 15 s × 6 (*timeout* 10 s) → *pod* runtuh NotReady ±75–100 s setelah *onset* [H].
    *Liveness* 60 s × 10.
  - `Dockerfile`: satu *worker*, `--backlog 2048`. *Pool* httpx 80, `CARRIER_TIMEOUT_SECONDS` 10.
  - Dokumen K8s: untuk CPU, *pod* yang "*has yet to become ready … or possibly is unhealthy*" disisihkan, dan pada
    *scale-up* dihitung 0. Periode inisialisasi 5 menit. Batas ini tidak dapat diubah di *control plane* terkelola [P].
  - Umur *pod* saat *onset* ±250–270 s [H; kind `metadata.json`: *rollout* → akhir *stabilize* 90 s di KIND1, kini
    120 s; + tunda + pemanasan 120 s]. *Pod* pertama menjadi NotReady pada umur ±325–370 s, hanya ±25–70 s setelah batas
    5 menit. *Pod* baru yang runtuh sebelum berumur 5 menit disisihkan dan dihitung 0, jadi penskalaan CPU melambat.
  - *Pod* NotReady keluar dari Endpoints Service: *shedding* kasar di tingkat Service.
- *Akibat:*
  - Besar H2, dan apakah CPU-mati menskalakan dengan baik, bergantung pada parameter yang tidak ada di register dan pada
    urutan waktu yang tidak dicatat.
  - Butir (c) gerbang 1 ("CPU tetap tersedia") tidak menguji yang menentukan, yaitu apakah HPA masih memakai CPU *pod*
    yang NotReady.
- *Saran:*
  - Daftarkan X1–X6 (bagian 3; B-konv kontinuitas K1 atau [F] dokumentasi).
  - Catat per *run* umur *pod* saat *onset* dan setiap transisi Ready sebagai kovariat.
  - Lembar konstruk: "mati = tanpa *admission control* di dalam *pod*; perlindungan *readiness*/Endpoints tetap ada".
  - Butir (c) gerbang 1 dirumuskan ulang dan dicek pada transien B1-mati dan cek ulang kind.
- *Biaya:* ±1–2 jam. *Sebelum ladder:* **ya**.

**M-6. Definisi "buta" tidak mengukur kebutaan bagi HPA.**
- *Bukti:*
  - R37 dan §23.8 memakai `k2_analysis.py:779–783`: definisi per langkah *ladder* (rata-rata k6 t +75 s … akhir langkah).
    Versi per *run* belum ada (§23.12 butir 3).
  - Komponen "kedatangan < 95% k6" pada kondisi mati benar menurut definisi (K-2).
  - Sebaliknya, HPA tetap dapat menskalakan selama nilai yang dibacanya > 1,1 × L\*. Penghitung penyelesaian pada
    *goodput* ≥ 0,88 × C sudah cukup, walau "buta" menurut definisi ini.
- *Akibat:* status "buta" per *run* tidak membedakan "HPA tidak mendapat metrik", "HPA mendapat metrik yang terlalu
  rendah", dan "*pod* NotReady". Keluaran mekanisme utama topik A menjadi kabur.
- *Saran:* status tiga komponen per *run*, sebagai deret waktu:
  - (i) metrik tidak tersedia bagi HPA (`ScalingActive=False`/`FailedGetPodsMetric`, atau `up` = 0);
  - (ii) metrik tersedia tetapi kurang: rasio nilai di `status.currentMetrics` terhadap laju k6 per *pod* Ready, dan
    kapan rasio metrik/target pertama > 1,1;
  - (iii) *pod* NotReady.
  - "Buta bagi HPA" = (i), atau (ii) dengan nilai terbaca < 1,1 × L\* saat laju k6 per *pod* > 1,1 × L\*.
- *Biaya:* ±0,5 hari. *Sebelum ladder:* **ya** (dipakai *ladder* butir 3).

**M-7. Perubahan judul, rumusan masalah, dan hipotesis bergantung pada pembimbing.**
- *Bukti:*
  - Judul yang disetujui (Part 04 §2) memuat "Mekanisme Autoscaler (HPA vs KEDA)" dan "Efisiensi Resource". Judul usulan 1
    di §23.3.1 mengganti faktor mesin dan menghapus "Efisiensi Resource".
  - RQ1–3 dan Hipotesis 1–3 proposal: Part 13 §13.3.
  - §23.3.2: ±40% naskah ditulis ulang. §23.4: "Penggantian ini memerlukan persetujuan pembimbing".
- *Akibat:* bila pembimbing menolak setelah *ladder* atau pilot, biaya dan kalender terbuang. Persetujuan yang terlambat
  memampatkan waktu penulisan ulang sebelum akhir 2026.
- *Saran:*
  - Minta persetujuan prinsip sebelum *ladder* (biaya *ladder* kecil, tetapi kalender tidak).
  - Bawa tabel pemetaan proposal → K1 → topik A.
  - Pertahankan "efisiensi" lewat keluaran replika-detik (sudah sekunder), dan pertimbangkan judul yang tetap memuatnya.
- *Biaya:* satu pertemuan + ±0,5 hari naskah. *Sebelum ladder:* **ya** (rekomendasi; keputusan pemilik).

### Minor

| # | Temuan | Bukti | Saran | Biaya | Sebelum *ladder*? |
|---|---|---|---|---|---|
| m-1 | Holm satu keluarga tanpa alasan tertulis; H3 bergantung pada lolosnya H1a dan H2 (kehilangan pasangan B1-hidup dapat memblokir H3) | §23.6; protokol gerbang 5 meminta "*the multiplicity family and the reason for it*" | keluarga per rumusan masalah (RQ1: H1a, H2 dengan Holm 0,025; RQ2: H3 0,025), atau urutan tetap dengan alasan | menit | tidak |
| m-2 | Tabel kalimat memakai "laju unggul" untuk tingkat "kecil" (HL < δ): "laju lebih responsif"; kasus "lolos tetapi interval di dalam ±δ" (bermakna secara statistik, setara secara praktis) tidak ditangani | §23.6; K2 §19.4.8: "mengungguli" hanya untuk "bermakna" | kalimat terpisah untuk bermakna dan kecil; kalimat untuk "lolos dan setara praktis" | menit | tidak |
| m-3 | Kepekaan SD untuk H3 tidak ditulis | Lampiran A.3: P(tidak dapat disimpulkan) 0,07–0,20 pada SD 0,037; sampai 0,47 pada SD 0,05 | tambah baris SD 0,037 (konvensi Browne K2) dan 0,05 di §23.7 | menit | tidak |
| m-4 | R21: nilai profil HPA "dicatat; bawaan" tidak menyatakan nilai yang dimaksud; dokumen sekarang tidak menyebut metrik yang terpengaruh | bagian 3.2 | tulis "performance", verifikasi `hpaProfile` dan *request* `gke-metrics-agent` di catatan gerbang 1 | menit | **ya** (bersama L6) |
| m-5 | Cek 17 untuk *shipping* "1, 4, 1, 4 × skala" tidak terdefinisi (Part 22 butir 23 untuk *auth* dalam req/s dengan target 1000%) | §23.8 butir 4 | tulis laju dalam kelipatan C (mis. 0,1 dan 0,6 × C) dan target yang tidak pernah tercapai | menit | **ya** |
| m-6 | CPU-mati dapat menskalakan berlebih (*pod* sakit pada 500m; rasio ±1,8 per ronde; *scale-down* 300 s), sehingga DQ7 (*Pending*) menghentikan sesi | R19; `sut` ±29 *pod* ber-*request* 250m (Part 19 §19.3.2) | catat replika maks CPU-mati di pilot; tulis eksplisit aturan Part 19 "kapasitas `sut` ≥ 2 × replika tertinggi pilot" | menit | tidak |
| m-7 | Asal 2,1 × C di K1 *ad hoc* | Part 08 §8.5 (aturan 75% B2 vs 2,5 × C bertabrakan; "*pick the best path*") | sebut di R03 seperti di R05 | menit | tidak |
| m-8 | Galat klaim kesetaraan tidak dinyatakan | §23.6 | "setiap klaim setara ≤ 0,025; putusan H1 terkendali lewat *intersection–union*" | menit | tidak |
| m-9 | Ringkasan biaya hanya pemakaian | §23.0; biaya tetap Part 22 §22.8 (±US$1 per minggu dengan *free tier*; ±US$18 per minggu tanpa) | tulis rentang total untuk 2–3 minggu kalender | menit | tidak |
| m-10 | Pilot 2 blok tidak memberi "orde SD" yang berarti (dua selisih) | §23.9 | sebut fungsi pilot sebagai gladi dan cek konstruk saja | menit | tidak |

## 5. Skor

| Dimensi | Skor v0.1 | Setelah perbaikan | Alasan singkat |
|---|---|---|---|
| Validitas konstruk | 4/10 | 7/10 | K-2, M-3, M-5, M-6; kontras di dalam kondisi dan B1 per blok sudah baik |
| Ketepatan statistik | 7/10 | 8/10 | semua angka tereproduksi; logika Holm dan TOST benar; δ dan kepekaan SD lemah |
| Kesiapan menuju *ladder* | 3/10 | 7/10 | K-1 menghalangi; L1–L6 murah |
| Kecocokan dengan proposal | 3/10 | 4/10 | judul dan hipotesis baru; bergantung pembimbing |
| Kelayakan S1 (biaya, waktu, beban) | 8/10 | 8/10 | ±30 jam, ±US$22–27 pemakaian, 72 *run*, satu layanan |
| Dapat dijelaskan dan dibela | 6/10 | 8/10 | sederhana; rawan pada K-2, M-1, M-4 |
| Kepatuhan register | 5/10 | 8/10 | 12 BB (bukan 5), 5 label keliru; semuanya murah ditutup |
| **Keseluruhan** | **5,5/10** | **±7/10** | rancangan ramping dan konklusif; dua cacat kritis murah diperbaiki sebelum biaya keluar |

Sebagai pembanding, tinjauan independen K2 v0.8.3 memberi K2 5/10 (bagian 8). Skornya dekat, tetapi sifat masalahnya
berbeda. Masalah topik A ada di teks dan kode, dapat diperbaiki dalam 2–3 hari kerja tanpa biaya. Masalah K2 ada di
besar efek yang diharapkan dan lingkupnya.

## 6. Pertanyaan penguji yang mungkin muncul

1. Pilot Anda sudah menunjukkan sinyal laju buta tanpa *shedding*. Apa yang baru dari eksperimen ini?
2. Sinyal laju Anda buta karena *shedding*-nya mati, atau karena penghitungnya baru naik saat respons selesai? Bagaimana
   bila penghitungnya di *ingress*?
3. Dengan *shedding* pun 89% permintaan B1 buruk. Apa arti "perlindungan" di sini?
4. Dari mana δ = 5%? Mengapa di desain lain Anda menganggap 1,9% sudah penting?
5. Mengapa CPU dibandingkan lewat *metrics-server* sedangkan laju lewat Prometheus? Bagaimana memisahkan efek jalur
   dari efek sinyal?
6. Mengapa target CPU dikalibrasi, padahal praktisi memakai 70–80%? Apa arti praktis hasil H3?
7. Mengapa hanya *shipping* dan hanya *spike*? Apakah klaim ini berlaku untuk layanan dengan banyak *worker*?
8. Mengapa *shedding* di dalam *pod*, bukan di *gateway*?
9. Mengapa KEDA dibuang padahal ada di judul proposal?
10. Bagaimana memastikan *pod* yang NotReady tidak membuat HPA CPU mengabaikan CPU-nya?
11. Mengapa 2,1 × C? Apakah hasilnya sama pada 1,5 × C?
12. H1b menyatakan "setara". Bukankah keduanya hanya sama-sama gagal total, efek lantai?
13. Mengapa Holm atas tiga uji yang menjawab pertanyaan berbeda?
14. Bagaimana bila H3 "setara praktis"? Apakah itu bertentangan dengan temuan K1 "laju unggul"?
15. Apakah eksperimen ini mengubah atau menggantikan hasil K1? Mengapa hipotesis proposal diganti setelah data K1 ada?
16. Berapa biaya, dan bagaimana memastikan versi GKE tidak berubah di tengah kampanye?

## 7. Hal yang dicek dan ternyata tidak bermasalah

| Butir | Cara cek | Hasil |
|---|---|---|
| Efek perlindungan langsung tidak masuk uji mana pun | §23.4–23.6 | benar; semua kontras berada di dalam satu kondisi *shedding* |
| Angka daya dan peluang putusan §23.7 | simulasi ulang dengan `k2_stats` (Lampiran A.3) | tereproduksi dalam derau Monte Carlo (mis. H3 S3 = 0,03, SD 0,024: kecil 0,92, setara 0,07; H2 S2 = 0,19, n = 10: 0,83; H1b S1b = 0,03: 0,45) |
| n ≥ 7 untuk langkah pertama Holm | aritmetika eksak | benar (1/128 ≤ 0,0083 < 1/64) |
| Interval 95% di dalam ±δ ⇔ TOST 0,025 per sisi | definisi TOST | benar |
| T_CPU sama di kedua kondisi (tidak ada penolakan pada 0,88 × C) | *ladder* v2: *shed* 0,84% baru pada 1,0 × C dengan K = 48 | benar [H] |
| Perubahan DQ6 | `k2_dq.py:181–205`; kind porsi minimum ≥ 0,98 | perlu dan benar; *connection pinning* tidak mungkin dengan `noConnectionReuse` |
| Kegagalan setelah *onset* sebagai keluaran, bukan eksklusi | §23.10 | benar; mencegah bias ke nol pada H1–H2 |
| Efek berurutan antar-*run* | `RESET_WAIT` 120 s ≥ TIME_WAIT *conntrack* bawaan 120 s; *pod* baru setiap *run*; *grace period* 30 s; urutan acak | risiko rendah [P]; cek *lag*-1 cukup |
| *Restart liveness* di luar jendela | Part 08 §8.7: ±9,5 menit setelah *onset* > 420 s | benar |
| VU k6 cukup pada kondisi mati | pilot v1: maks 527 dari 788 VU | benar |
| Aturan perekaman menjumlahkan dilayani + ditolak (`or` dengan label berbeda) | `prometheus-values.yaml:153–159` | benar (dengan catatan K-2) |
| `/ready` lokal, tanpa *probe carrier* | `health_handler.py` | benar; *readiness* hanya gagal karena *event loop* jenuh |
| Jam, *run*, dan biaya | dihitung ulang dari §23.8–23.9 dan Part 22 §22.8 | benar |
| Fakta dokumentasi (`AverageValue`, *metrics-server*, *pod* tanpa metrik, toleransi 10%, syarat profil Performance, *release channel*) | bagian 3.2 | benar |
| Angka K1 di §23.2 selain B1-hidup | bagian 3.3 | benar |
| Penghapusan dari K2 (§23.3.3: *bulkhead*, r antar-layanan, emulasi, KEDA, *gradual*, *auth*) | dibandingkan dengan Part 19 | konsisten; tidak ada aturan K2 tersisa yang masih dirujuk tanpa dipakai, kecuali "kriteria terima K" (K-1) |

## 8. Fase 2: pemetaan ke tinjauan lama dan Part 16

Ditulis setelah bagian 0–7 dan Lampiran A selesai. Bahan yang dibaca:
- `19-review-redteam-k2-v0.8.3-desain.md` (K2 v0.8.3, 2026-10-26, skor 5/10);
- bagian terkait `19-review-redteam-k1-diperbaiki-v0.8.2-gerbang3.md` (K-1), `19-review-redteam-k1-diperbaiki-v0.6.1.md`
  (M-6), dan `17-review-redteam-ringan-v0.md`;
- Part 16 bagian "Literature check of topics A and B (2026-10-26)" dan ide #2;
- catatan serah-terima sesi saudara.

Fase 1 tidak diubah setelah pembacaan ini.

**Status:** **baru** = tidak ada di tinjauan lama; **mengulang** = sudah diangkat dan masih kurang; **berpindah bentuk** =
perbaikan lama memunculkan masalah serupa; **sudah ditutup** = desain sekarang menjawabnya.

| Temuan ini | Yang menyentuh sebelumnya | Status |
|---|---|---|
| K-1 syarat *goodput* ≥ C_SLO tidak terpenuhi *shipping* K1 | v0.6.1 M-6 mengutip verifikasi K1 "*goodput holds above C*" (`pilot-config.env`), yang menjadi angka "≥ C_SLO" di Part 19 v0.7; v0.8.2 K-1 (a) mengusulkan transien dengan ambang itu untuk *auth* (konteks kind, *shipping* W = 10 dengan CPU jauh di bawah *limit*) | **baru**, dengan unsur **berpindah bentuk**: kriteria yang masuk akal untuk *shipping* ber-*bulkhead* dipindah ke *shipping* K1 yang dibatasi CPU |
| K-2 makna penghitung berubah bersama *shedding* | Part 17 review (baris 446) menilai penghitung kedatangan benar untuk desain yang selalu ber-*shedding*; Part 08 §8.9 menolak penghitung kedatangan untuk kasus tanpa *shedding*; Part 16 sendiri membedakan "*served rate*" dan "*arrival rate including shed requests*" | **baru** (faktor tanpa *shedding* baru muncul di topik A) |
| M-1 B1-hidup 0,89, bukan 0,60 | tidak ada | **baru** |
| M-2 hipotesis dapat ditebak | Part 19 §19.4.7 ("hipotesis tanpa *load shedding* sudah dijawab pilot K1"); Part 16 ("*Answer predictable? Partly*"); Part 23 §23.13 | **mengulang** (diakui desain); tambahan **baru**: uji tanda membuat H2 lolos walau CPU-mati juga runtuh; 40/60 *run* |
| M-3 H3 paket jalur + sinyal | tinjauan K1 M-2 (efek metrik K1 = paket sinyal + jalur ukur), yang dijawab K2 dengan H2p (Part 19 §19.2) | **berpindah bentuk** (masalah yang sudah ditutup K2 muncul lagi) |
| M-4 δ = 0,05 | δ_min K2 dibahas di v0.6.1 M-5 (label DEC); tinjauan K2 v0.8.3 tidak membahas δ topik A | **baru** |
| M-5 parameter mekanisme mati tidak terdaftar | tinjauan K2 v0.8.3 M-6 (uvicorn, *probe*, httpx belum di register); §23.12 butir 5 mencatatnya sebagai tugas | **mengulang** untuk register; *readiness* sebagai *shedding* kasar dan umur *pod* vs periode inisialisasi CPU **baru** |
| M-6 definisi buta | λ_runtuh "buta" (v0.8.2 K-1 b → Part 19 v0.8.3) didefinisikan untuk *ladder*, bukan sebagai keluaran mekanisme | **berpindah bentuk** |
| M-7 judul/hipotesis dan pembimbing | tinjauan K2 v0.8.3 M-1 (kecocokan proposal; konfirmasi pembimbing dilewati) | **mengulang**, lebih berat untuk topik A |
| m-1 alasan keluarga Holm | v0.6.1 §3 butir 22 (keluarga uji tanpa koreksi dan alasannya) | **mengulang sebagian** |
| m-2 kalimat "kecil" | aturan K2 §19.4.8 ("mengungguli" hanya untuk bermakna) | **berpindah bentuk** (aturan K2 tidak terbawa) |
| m-3 kepekaan SD | tinjauan K2 v0.8.3 M-3 (SD proksi) | **mengulang** |
| m-4 nilai profil HPA | tinjauan K2 v0.8.3 M-7 (prasyarat profil); §23.12 butir 2 mengadopsinya | **sebagian ditutup** (syarat ada; nilai belum eksplisit) |
| K-1 tinjauan K2 (*release channel*) | §23.12 butir 1 | **ditutup di rencana**, belum di `create-cluster.sh` |
| K-2 tinjauan K2 (r antar-layanan, efek < δ_min) | topik A: satu layanan, λp tetap 2,1 × C | **ditutup oleh desain**; diganti risiko jendela beban (K-1 di sini) |
| M-2 tinjauan K2 (lingkup tidak sepadan S1) | topik A: 72 *run* | **ditutup** |
| M-10 tinjauan K2 (toleransi pemicu ±0,03) | R18 | **ditutup** |
| m-5 tinjauan K2 (aturan "ketiga ulangan lolos" peka satu kegagalan) | R08 BB dengan alternatif tertulis | **mengulang** (diakui) |
| m-9 tinjauan K2 (kedatangan k6 deterministik) | §23.13 | **ditutup** (ditulis sebagai batasan) |

**Orisinalitas (Part 16 vs fase 1).**
- Part 16 menilai ±7–7,5/10; saya ±6/10.
- Faktanya sama. Straesser dkk. (ICPE 2022) sudah mencatat bahwa metrik aplikasi "*may be missing or invalid under
  overload*" (Challenge 4). AWS Builders' Library menulis bahwa *shedding* yang salah konfigurasi dapat menunda sinyal
  *autoscaling*. TopFull (SIGCOMM 2024) menggabungkan kontrol beban dengan *autoscaler* Kubernetes.
- Selisih skor berasal dari bobot. Fenomena H1b/H2 sudah tercatat sebagai tantangan produksi, jadi kebaruan topik A ada
  pada kuantifikasi terkontrol dan H3, bukan pada fenomenanya.
- Celah yang ditulis Part 16 (*shedding* off / on / K × sinyal standar termasuk "*served*" vs "*arrival including
  shed*") justru menegaskan K-2. Topik A tanpa perbaikan mencampur dua sel yang Part 16 sendiri bedakan.
- Skor S1 tidak menuntut kebaruan tinggi. Bagi kelulusan, ±6/10 sudah cukup.

## Lampiran A. Analisis lokal (*scratchpad* sesi, bukan repositori)

Dijalankan dengan `PYTHONUTF8=1 tools/python312/python.exe` pada data repositori (hanya baca). Skrip `k1fb.py`,
`b1good.py`, dan `simA.py` ada di *scratchpad* sesi, bukan di repositori. Angka kind tetap indikatif.

**A.1 Fraksi buruk *shipping spike* pada SLO 1.000 ms, jendela k6 t [120, 540) s** (`k1fb.py`, *cache* `.npz` K1, cara
yang sama dengan `k2_sim.py k1-proxy`):

| Data | Konfigurasi | Fraksi buruk per *run* | Gagal | Lambat |
|---|---|---|---|---|
| Kampanye K1 (K = 48) | B1 | 0,874 / 0,885 / 0,864 / 0,949 / 0,871 (rerata 0,888) | 0,58–0,60 | 0,28–0,35 |
| | H2 (CPU 50%) | 0,198 / 0,133 / 0,160 / 0,171 / 0,132 (0,159) | 0,089–0,132 | 0,043–0,067 |
| | H3 (laju dilayani) | 0,117 / 0,101 / 0,078 / 0,093 / 0,089 (0,096) | 0,048–0,074 | 0,030–0,048 |
| | H2 − H3 | rerata 0,0632; SD berpasangan 0,0238; tak berpasangan 0,0312 | | |
| Pilot v1 (tanpa *shedding*) | B1 | 0,996 / 0,996 | 0,991 | 0,005 |
| | H2 | 0,250 / 0,338 | 0,247 / 0,320 | 0,003 / 0,017 |
| | H3 | 0,997 / 0,996 | 0,993 / 0,991 | 0,004 / 0,006 |
| | K1 (KEDA) | 0,990 / 0,996 | 0,980 / 0,991 | 0,010 / 0,005 |

**A.2 *Goodput* B1-hidup pada jendela syarat R03 (k6 t 190–540 s), kampanye K1** (`b1good.py`):

| Rep | *Goodput* (req/s) | Respons OK ≤ 1 s (req/s) | p95 respons OK (ms) |
|---|---|---|---|
| 1 | 43,42 | 12,76 | 1.326 |
| 2 | 43,12 | 11,51 | 1.339 |
| 3 | 43,74 | 13,75 | 1.305 |
| 4 | 41,54 | 5,01 | 1.767 |
| 5 | 43,60 | 13,35 | 1.312 |

C_SLO K1 = 50 req/s. Kelima *run* gagal syarat "*goodput* ≥ C_SLO".

**A.3 Peluang putusan H3 pada n = 10** (`simA.py`; Wilcoxon eksak satu sisi 0,025, HL dengan interval eksak 95% dari
`k2_stats`; selisih normal; 40.000 ulangan; δ = 0,05). Format: bermakna / kecil / CPU unggul / setara / tidak dapat
disimpulkan.

| S3 | SD 0,024 | SD 0,031 | SD 0,037 | SD 0,05 |
|---|---|---|---|---|
| 0 | 0 / 0,02 / 0,02 / 0,95 / 0 | 0 / 0,03 / 0,02 / 0,94 / 0,01 | 0 / 0,02 / 0,02 / 0,88 / 0,07 | 0 / 0,02 / 0,02 / 0,57 / 0,38 |
| 0,02 | 0 / 0,63 / 0 / 0,36 / 0,01 | 0 / 0,43 / 0 / 0,50 / 0,07 | 0,01 / 0,32 / 0 / 0,49 / 0,19 | 0,03 / 0,16 / 0 / 0,34 / 0,46 |
| 0,025 | 0 / 0,81 / 0 / 0,18 / 0,01 | 0,01 / 0,60 / 0 / 0,32 / 0,08 | 0,02 / 0,44 / 0 / 0,34 / 0,20 | 0,06 / 0,22 / 0 / 0,25 / 0,47 |
| 0,03 | 0,01 / 0,92 / 0 / 0,07 / 0,01 | 0,02 / 0,73 / 0 / 0,17 / 0,07 | 0,05 / 0,56 / 0 / 0,21 / 0,19 | 0,10 / 0,28 / 0 / 0,17 / 0,44 |
| 0,04 | 0,10 / 0,89 / 0 / 0 / 0 | 0,16 / 0,78 / 0 / 0,03 / 0,03 | 0,21 / 0,64 / 0 / 0,05 / 0,10 | 0,26 / 0,34 / 0 / 0,07 / 0,34 |
| 0,05 | 0,50 / 0,50 / 0 / 0 / 0 | 0,50 / 0,49 / 0 / 0 / 0,01 | 0,50 / 0,45 / 0 / 0,01 / 0,03 | 0,49 / 0,30 / 0 / 0,02 / 0,19 |
| 0,063 | 0,95 / 0,05 / 0 / 0 / 0 | 0,90 / 0,10 / 0 / 0 / 0 | 0,86 / 0,14 / 0 / 0 / 0 | 0,77 / 0,16 / 0 / 0 / 0,07 |

Pemeriksaan lain dari skrip yang sama:
- Kesetaraan pada ½ × δ (0,025) bila S3 = 0: 0,63 (SD 0,024) dan 0,29 (SD 0,031). Ini cocok dengan §23.7.
- H2 normal pada α 0,0125, SD 0,15:
  - S2 = 0,10 → 0,23 / 0,28 / 0,38 untuk n = 8 / 10 / 12;
  - S2 = 0,19 → 0,70 / 0,83 / 0,93;
  - S2 = 0,30 → 0,98 / 1,00 / 1,00.
  - Ini cocok dengan §23.7, tetapi modelnya tidak cocok di dekat batas 0,996 (M-2).
- H1b P(setara) n = 10:
  - S1b = 0 → 1,00 (SD 0,014) dan 0,99 (SD 0,03);
  - S1b = 0,03 → 0,45; S1b = 0,05 → 0,02 (SD 0,03).
  - Ini cocok dengan §23.7.

**A.4 Hitungan pendukung.**
- T_CPU K1 [H]: CPU 1 *pod* 256m pada 40 req/s dan 370m pada 50 req/s (Part 08 §8.5), jadi CPU(44) ≈ 302m dan T_CPU ≈
  275m. Rasio maksimum pada *limit*: 500 / 275 ≈ 1,8, sehingga satu ronde dari 1 *pod* paling banyak meminta 2 *pod*.
  Target 50% di pilot (125m) memungkinkan sampai 4.
- δ_min K2 pada r = 2,1 [H]: (1 − 1/2,1) × 15 / 420 = 0,0187.
- Umur *pod* saat *onset* [H]:
  - kind KIND1 `runs/kind1-b01-p1-ship-b1-spike/metadata.json`: `deployment_ready` → `stabilize_end` 90,4 s (sebelum
    keputusan F19), tunda 1,9 s, *Job* k6 1,1 s;
  - dengan `STABILIZE_WAIT` 120 s, *pod* siap ±5–15 s setelah dibuat, tunda rata-rata 7,5 s, dan pemanasan 120 s, umur saat
    *onset* ±250–270 s;
  - NotReady setelah 6 kegagalan *readiness* × 15 s (+ *timeout* 10 s) = ±75–100 s setelah *onset* → umur ±325–370 s.
