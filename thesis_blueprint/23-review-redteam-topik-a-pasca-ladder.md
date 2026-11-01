# Tinjauan *red team* independen pasca-*ladder* atas hipotesis topik A (Part 23 v0.5.4)

> **Tanggal:** 2026-10-31. **Objek:** hipotesis H1a, H1b, H1c, H2, H3, H4a, bacaan deskriptif H4b, dan klaim gabungan
> "urutan sinyal berbalik" di [Part 23](23-topik-a-shedding-sinyal-v0.md) v0.5.4 (§23.4–§23.8, §23.11, §23.13). Semuanya
> dinilai terhadap angka *ladder* EKS 2026-10-30 dan 2026-10-31 ([Part 24](24-catatan-gerbang-topik-a.md) §24.14 dan §24.16).
>
> **Permintaan pemilik (2026-10-31):** "Kirim red team tentang hasil ladder dan hipotesis topik a … minta red team untuk
> menilai masing-masing hipotesis, beserta saran perbaikan/improvement/perubahan hipotesis. Saran yang diberikan harus
> berdasarkan alasan dan bukti yang jelas (referensi juga kalau bisa)."
>
> **Status.**
> - Tinjauan ini adalah pengecualian bertanggal atas §23.1.1 butir 2 (Part 24 §24.16.8 D11). **Ini bukan gerbang 6.**
> - Hasilnya masukan untuk keputusan pemilik di gerbang 2 dan 5. Tidak ada saran yang berlaku otomatis.
> - Saran yang mengubah lingkup (hipotesis, konfigurasi, sinyal) hanya dapat diambil pemilik sebagai deviasi bertanggal.
>
> **Cara kerja.**
> - Yang dibaca: Part 23 (lengkap), Part 24 §24.5–§24.8, §24.14, §24.16, Part 08 §8.5–§8.11 lewat rujukan Part 23, dan
>   tinjauan v0.1 dan v0.4 beserta §23.16–§23.17 (supaya tidak mengulang yang sudah ditutup).
> - Data yang dibaca: `experiment-results-topik-a-eks/ladder-2026-10-31/` (`analysis/`, `checks/`, `transients/`,
>   `cpubench/`) dan `experiment-results-topik-a-eks/ladder/analysis/` (10-30).
> - Kode yang diperiksa: `k2_topik_a.py` (`run_outcomes`), `k2_runner.py` (nama ekspor), `k2_sim.py`, `k2_stats.py`,
>   `k2_raw.py`, `prometheus-adapter-values.yaml`.
> - Hitungan dan simulasi dikerjakan di *scratchpad* sesi, tidak di repositori (Lampiran A). Modul `k2_sim.py`,
>   `k2_stats.py`, dan `k2_raw.py` dipakai tanpa perubahan.
> - Dokumentasi dan literatur dibaca 2026-10-31 (§9). Sumber yang tidak dapat dibuka diberi [BD] dan tidak dipakai sebagai
>   dasar.
>
> **Batasan.**
> - Hanya membaca, ditambah menulis berkas ini. Tidak ada perintah *cloud*, tidak ada *commit*, dan tidak ada perubahan
>   Part 19–24, data, atau kode.
> - Folder `private/` tidak dibuka. Item privat (akun, kredit, anggaran, nama pembimbing) tidak ditulis.
> - **Tanpa skor**, karena pemilik menilai kesiapan dengan daftar cek (§23.1.1).
>
> **Label** sama dengan Part 23:
> - [F] fakta dari berkas, data, atau dokumentasi; [H] hitungan; [P] pendapat; [BD] belum diverifikasi.
> - "Dari mana" = jawaban satu baris untuk pertanyaan pembimbing "dari mana nilai ini?".
> - **BELUM BERBASIS** = pilihan tanpa dasar; cara mendapatkan dasarnya ditulis.
>
> **Penomoran.** Saran ditulis SR-1 … SR-20, dan *must-fix* MF-1 … MF-4. Keduanya tidak terkait dengan nomor register R01–R60.
>
> **Tambahan 2026-10-31 (permintaan pemilik):** §10 berisi usulan pengganti untuk hipotesis yang lemah (H3, H4a, dan klaim
> gabungan), lengkap dengan bukti, alasan, dan rujukan. Semua usulan di §10 mengubah lingkup, jadi hanya dapat diambil
> pemilik sebagai deviasi bertanggal sebelum gerbang 5.
>
> **Tambahan kedua 2026-10-31:** §11 berisi hipotesis yang lebih kuat bila desain boleh diubah. Usulan utamanya H1d (ambang
> laju di bawah laju terima saat kewalahan), dalam paket desain B.
>
> **Koreksi dan status 2026-10-31 (setelah pertanyaan pemilik):**
> - **H1d dicabut sebagai usulan konfirmatori.** Rumusannya terlalu spesifik dan tampak dibuat setelah melihat *ladder*.
>   Hasilnya juga sudah dapat ditebak dari aritmetika (25 > 14,85), jadi kelemahannya sama dengan yang dikritik pada H4a.
>   Wawasannya cukup ditulis sebagai teori di BAB 3 (prinsip batas rasio) dan syarat S14 di BAB 5.
> - **H4a′ tidak dianjurkan** karena alasan yang sama. H4a asli (pra-*ladder*) dengan MF-3 dipertahankan.
> - **H3′ dan klaim gabungan "penyamaan sinyal" diterapkan** di Part 23 v0.6 (§23.19; Part 24 D13, §24.18).

## 0 Ringkasan

**Putusan per hipotesis** (rincian §3):

| Hipotesis | Penilaian | Alasan utama |
|---|---|---|
| H1a | **kuat** | S1a ≈ 0,75–0,8 [H]. Satu-satunya celah: margin runtuh dengan *shedding* belum terbukti 1,25 × λp (SR-1) |
| H1b | **kuat untuk ambang ini; klaim umumnya lemah** | kedua lengan di lantai (B1-mati 0,991). Hasilnya hampir ditentukan aritmetika ambang: tanpa *shedding*, laju yang diterima aplikasi saat kewalahan hanya 22–27 req/s, di bawah 1,1 × L\* = 39,6 (SR-3) |
| H1c | **layak dengan perbaikan** | hasil hampir dapat ditebak dari langkah 1b ("tidak terbukti"). Kalimat simpulan untuk tingkat "didukung (kecil)" dapat menghasilkan klaim mekanisme yang salah (**MF-2**) |
| H2 | **kuat untuk arah** | CPU-mati tetap dapat memicu (batas rasio 1,42 > 1,1), sedangkan laju-mati buta. Besar efek tidak dapat diambil dari K1 (SR-7). Gerbang 1 (c) harus ditutup sebelum pilot (**MF-4**) |
| H3 | **lemah pada r = 1,5** | dengan N_perlu = 2, yang tersisa hanya selisih evaluasi pemicu pertama (≤ 15 s). Di transien 10-31, selisih itu ditentukan margin kalibrasi T_CPU 1,3%, padahal T_CPU bergeser 31% antarklaster (**MF-1**, SR-9–SR-11) |
| H4a | **lemah** | dengan L\* = 36 yang dibekukan, rasio jenuh ≥ 1 pada kedua klaster yang teramati, jadi klaim RM4 (3) kemungkinan tidak dapat dibuat. Uji S4a hampir pasti "didukung" di kedua rezim. Baris tabel kalimat RM4 dipilih dari rasio yang belum terdefinisi untuk klaster kampanye (**MF-3**) |
| H4b (deskriptif) | **tetap deskriptif** | rangkap dengan H1b, tetapi murah dan mereplikasi kebutaan laju selesai pilot K1 di EKS (SR-15) |
| "Urutan sinyal berbalik" | **lemah** | peluangnya ≈ peluang H3 bermakna, yang bergantung pada *host* dan T_CPU. Kalimat cadangan belum ditulis (SR-16) |

**Tiga temuan baru dari *ladder*** (belum ada di tinjauan v0.1 dan v0.4):
1. **r = 1,5 meniadakan mekanisme pembeda utama H3** (§2.1–§2.2, §5.1).
   - Pada N_perlu = 2, laju dan CPU sama-sama hanya perlu satu keputusan 1 → 2 *pod*. Batas rasio CPU (≤ 1,64) tidak lagi
     memperlambat penskalaan bertahap.
   - Yang tersisa: evaluasi aturan perekaman pertama yang melewati ambang. Di transien B1-hidup 10-31, laju diterima
     melewati 39,6 pada evaluasi +45,9 s. Pada evaluasi yang sama CPU H2p bernilai 0,330, tepat di bawah ambang 0,334
     (selisih 1,3%), sehingga baru lewat 15 s kemudian [F].
   - Dengan T_CPU ≤ 299m keduanya lewat bersamaan. Cek pemicu langsung di klaster yang sama memberi ±288m, bukan 304m [H].
   - Akibatnya, efek H3 yang diharapkan ≈ 0–2 × δ (< 1 siklus HPA), dan tandanya bergantung pada kalibrasi T_CPU dan pada
     *host*.
2. **Tanpa *shedding*, penghitung diterima dibatasi laju penerimaan aplikasi saat kewalahan** (§2.3, §5.3).
   - Laju itu 25,4–26,5 req/s di EKS (langkah 1b) dan 21,8–23,5 di kind, dengan *endpoint* metrik di *thread* terpisah dan
     `up` = 1 [F].
   - Rasio terhadap ambang HPA hanya 0,64–0,67. Jadi laju-mati dan laju-mati-T sama-sama tidak dapat memicu pada
     L\* = 0,8 × C, apa pun letak *endpoint*-nya.
   - H1b dan H1c ditentukan aritmetika ambang, seperti H4a. Klaim "*shedding* adalah prasyarat" perlu syarat berlaku baru
     (S14, SR-3).
3. **Variasi CPU per permintaan antarklaster mengenai H3 dan H4a lewat dua jalur berbeda** (§2.4, §5.2).
   - H3: CPU jenuh dibatasi *limit* (±0,43–0,47 *core* di kedua hari), jadi batas rasio CPU = CPU jenuh / T_CPU berubah
     menurut cara T_CPU dikalibrasi. Batas rasio laju λp / L\* tetap 1,875.
   - H4a: plato P berubah (41,82 vs 43,89), sementara L\* dibekukan.

***Must-fix*: 4.** Semuanya murah (≤ ½ hari kerja; MF-1 menambah ±20 menit klaster per sesi). Rinciannya di §6.
**Diterapkan 2026-10-31** (Part 23 v0.5.5 §23.18; Part 24 D12, §24.17).
- MF-1: kalibrasi T_CPU dan batas rasio CPU di paket H3.
- MF-2: kalimat H1c "didukung (kecil)" di lantai.
- MF-3: definisi rasio jenuh yang memilih baris RM4.
- MF-4: gerbang 1 (c) dan (d) terhadap urutan protokol sebelum pilot.

**Saran lain:**
- 12 perbaikan murah dan 3 batasan BAB 5 (rekap §7).
- Satu opsi mengubah lingkup (SR-14, H4a menjadi deskriptif). Opsi ini **tidak** direkomendasikan.

**Usulan §24.16.6** (ukur ulang R09 di setiap *node* `sut` baru dan hitung ulang T_CPU): **setuju dengan perbaikan**
(§5.4). T_CPU sebaiknya diukur langsung di 1,1 × L\* dengan cek pemicu langkah 5, bukan diturunkan dari *grid* C. Batas
rasio CPU dilaporkan per sesi, karena kalibrasi ulang menjaga kesetaraan pemicu tunak, tetapi dapat membalik tanda H3 pada
*host* yang lebih cepat.

## 1 Yang diperiksa

| Bahan | Isi yang dipakai |
|---|---|
| Part 23 v0.5.4 | §23.1.1, §23.2, §23.4–§23.8, §23.10, §23.11 (terutama R03, R04, R09, R16–R18, R21, R27, R45, R47, R48), §23.13, §23.13.1 |
| Part 24 | §24.5.1, §24.6–§24.8 (kind), §24.14 (EKS 10-30), §24.16 (EKS 10-31) |
| *Ladder* 10-31 | `analysis/calibration.json`, `ladders.md`, `diagnosa/timeline.md`; `checks/*.json`; `cpubench/cpubench.jsonl` |
| Transien 10-31 | `transient-ship-b1-hidup-spike-p67p5-090936/` dan `transient-ship-b1-mati-spike-p67p5-085031/`: `prom_k2_received.json`, `prom_k2_served.json`, `prom_k2_cpu_ready.json`, `prom_k2_cpu_all.json`, `prom_up_services.json`, `prom_cpu_throttled_ratio.json`, dengan *onset* dari `k2_raw.load` |
| *Ladder* 10-30 | `ladder/analysis/ladders.md`, `calibration.json` |
| Kode | `k2_runner.py:531–545` (ekspor `k2_received` = `k2:http_requests_received:rate1m`, `k2_cpu_ready` = `k2:container_cpu_usage_cores:rate1m_ready` = deret H2p yang dibaca *adapter*); `k2_topik_a.py:110–263` (`t_first_ratio_over_1_1_s`, status tiga komponen, T_cukup); `k2_sim.py:151–184` (`power_at`, `b_rule`); `prometheus-adapter-values.yaml:7–8, 65–75` |
| Tidak dibuka | `private/`, `scripts/k2/aws/aws.env`. Berkas `metadata.json` transien memuat URL ECR dengan ID akun; URL itu tidak dikutip |

## 2 Bukti dari *ladder* yang dipakai tinjauan

### 2.1 Batas rasio tiap sinyal pada satu *pod* yang kewalahan

HPA menaikkan replika dari 1 hanya bila rasio metrik/target > 1,1 (toleransi bawaan 0,1; replika = ⌈N × rasio⌉) [F, dok
HPA §9]. Karena itu yang menentukan apakah sebuah sinyal **dapat** memicu adalah nilai jenuhnya dibagi target. Tinjauan
ini menyebutnya **batas rasio**.

| Sinyal (kondisi) | Nilai jenuh satu *pod* | Target | Batas rasio | Dapat memicu dari 1 *pod*? | Sumber |
|---|---|---|---|---|---|
| laju diterima (hidup) | 67,44 req/s | L\* = 36 | **1,87** | ya | transien B1-hidup `received_rps_r59` [F] |
| laju selesai (hidup) | 40,19 req/s (rerata +70…+420 s; 38,9–40,7) | 36 | **1,12** | nyaris (di atas 1,1 hanya 1,5%) | `prom_k2_served.json` [F]; [H] |
| CPU H2p (hidup) | 0,465 *core* (*throttling* ±0,995) | T_CPU = 0,304 | **1,53** | ya | `prom_k2_cpu_ready.json`, `prom_cpu_throttled_ratio.json` [F]; [H] |
| CPU cAdvisor semua *pod* (hidup) | 0,435 *core* | 0,304 | 1,43 | ya | `prom_k2_cpu_all.json` [F] |
| CPU (mati) | 0,431 *core* | 0,304 | **1,42** | ya | transien B1-mati `prom_k2_cpu_all.json` [F] |
| laju diterima (mati, *thread* terpisah) | 25,4 / 26,5 req/s pada 75 / 105 req/s k6, `up` = 1 | 36 | **0,71–0,74** | tidak | langkah 1b (10-30) [F]; kind F-T4: 21,8–23,5 [F] |
| laju diterima (mati, jalur permintaan) | ≤ 13,4 req/s sebelum `up` = 0 (antara +14 dan +24 s) | 36 | ≤ 0,37 | tidak | transien B1-mati [F] |
| laju selesai (mati) | ≤ 12,5 req/s sebelum `up` = 0 | 36 | ≤ 0,35 | tidak | transien B1-mati [F] |

Batas rasio CPU di kolom di atas memakai T_CPU 304m. Dengan T_CPU 232m (angka 10-30) batasnya menjadi 0,465 / 0,232 =
**2,00**, di atas batas laju 1,875 [H].

### 2.2 Waktu lintas ambang di transien B1-hidup 10-31

- Transien ini tanpa HPA, jadi seluruh jendelanya memperlihatkan apa yang akan dibaca HPA laju-hidup dan CPU-hidup sebelum
  keputusan penskalaan pertama.
- Sebelum keputusan pertama, *pod* dan beban di semua konfigurasi hidup sama. Kedua deret dihitung grup aturan yang sama,
  dengan evaluasi tiap 15 s (nilai berubah pada +15,9, +30,9, +45,9, … s).

| Evaluasi (s setelah *onset* k6) | Laju diterima (ambang 39,6) | Laju selesai (ambang 39,6) | CPU H2p (ambang 0,3344 = 1,1 × 304m) |
|---|---|---|---|
| +15,9 | 9,22 | 9,11 | 0,060 |
| +30,9 | 24,58 | 18,84 | 0,212 |
| **+45,9** | **44,07 (lewat)** | 28,76 | **0,330 (belum)** |
| +60,9 | 63,36 | 38,89 | 0,419 (lewat) |
| +75,9 | 67,51 | 39,27 | 0,500 |
| +90,9 | 67,49 | 39,60 (= ambang, belum > 1,1) | 0,412 |
| +105,9 | 67,47 | **39,89 (lewat)** | 0,500 |

[F, ekspor transien; ambang dari `calibration.json`]

- **Laju vs CPU:** CPU tertinggal **satu evaluasi (15 s)**. Margin yang memutuskannya 0,330 vs 0,3344, yaitu 1,3%.
  - T_CPU ≤ 299m (1,1 × T ≤ 0,329) membuat keduanya lewat pada evaluasi yang sama [H].
  - Cek pemicu langkah 5 di klaster yang sama membaca rasio H2p rerata 1,0405 pada 1,1 × L\* (bukan 1,10). Jadi CPU tunak
    di titik pemicu ±0,316 *core*, dan T_CPU yang menyamakan pemicu tunak ±288m (= 304 × 1,0405 / 1,1) [H, Part 24
    §24.16.5].
  - Selisih kurva *ladder* (304m) dan bacaan langsung (±288m) ±5%. Kedua angka lolos toleransi R18 (±0,075), tetapi
    selisih ini sudah cukup untuk membalik hasil evaluasi kritis di atas.
- **Laju selesai vs laju diterima:** laju selesai baru lewat ±60 s (empat evaluasi) setelah laju diterima, dan nilainya
  hanya 0,7% di atas ambang.
- **Laju naik `rate[1m]` CPU** saat *spike* ±0,0068 *core*/s (0,06 → 0,465 dalam ±60 s). Jadi 1% T_CPU ≈ 0,5 s waktu lintas,
  dan pergeseran T_CPU 31% antarklaster (232 → 304m) ≈ ±15 s, yaitu satu evaluasi penuh [H].

### 2.3 Tanpa *shedding*: dua mekanisme buta yang berimpit

- **Laju-mati (jalur permintaan):** `up` = 0 sejak antara +14 dan +24 s setelah *onset*. Nilai terakhir laju diterima
  `rate[1m]` 13,4 req/s [F, transien B1-mati].
- **Laju-mati-T (*thread* terpisah):** *scrape* bertahan (`up` minimum 1), tetapi penghitung hanya 25,4–26,5 req/s dari
  75–105 req/s k6. Antrean *accept* 2.049 = *backlog* 2.048 penuh [F, langkah 1b; kind F-T4 sama].
  - Penghitung naik di *middleware* terluar setelah permintaan keluar dari antrean *accept* kernel. Jadi penghitung itu tidak
    melihat koneksi yang masih menunggu di *backlog* [F, `listen(2)`: *backlog* adalah antrean soket yang sudah tersambung
    dan menunggu `accept`; R15 "batasan"].
- **Akibatnya:**
  - laju-mati-T terbaca HPA ±0,7 × ambang ("tersedia tetapi kurang", komponen 2);
  - laju-mati tidak tersedia (komponen 1);
  - keduanya tidak memicu, jadi diperkirakan laju-mati ≈ laju-mati-T ≈ B1-mati.
- Kind memperlihatkan hal yang sama: laju-mati-T 0,987, laju-mati 0,991, B1-mati 0,989; S1c = +0,004 (n = 1) [F, Part 24
  §24.7, indikatif].

### 2.4 Antarklaster

| Besaran | 10-30 | 10-31 | Catatan |
|---|---|---|---|
| CPU per permintaan *pod* layanan | 5,4–6,6 ms | 8,3–9,1 ms | §24.16.6 [F] |
| T_CPU (kurva K final) | 232m | 304m | +31% [F] |
| CPU jenuh dengan *shedding* (langkah 55–105 req/s) | 0,40–0,48 *core* | 0,41–0,50 *core* | dibatasi *limit* 500m pada kedua hari [F, `ladders.md`] |
| Plato P | 43,89 | 41,82 | −5% [F] |
| λ_runtuh_hidup | 125 (buta), 150 (runtuh) | 100 (runtuh) | [F] |
| Rasio jenuh pada 0,8 × C (L\* klaster sendiri) | 0,997 | 1,056 | [F] |
| Rasio jenuh dengan **L\* = 36 tetap** | 43,89 / 39,6 = **1,108** | 1,056 (*ladder*); 1,015 (transien) | [H] |

CPU jenuh hampir sama pada kedua hari, sedangkan T_CPU tidak. Karena itu batas rasio CPU bergantung pada T_CPU, bukan pada
beban.
- T_CPU 304m dipakai pada *host* mana pun: batas rasio ±1,4–1,5.
- T_CPU dikalibrasi ulang pada *host* seperti 10-30 (±232m): batas rasio ±2,0.
- Batas rasio laju tetap 1,875.

### 2.5 Margin λp

- *Grid* putaran 2 10-31 melompat dari 75 req/s (bertahan, *goodput* 40,92) ke 100 req/s (runtuh, *goodput* 2,62) [F].
- λ_runtuh_hidup = 100 adalah titik *grid* pertama yang runtuh, jadi titik runtuh sebenarnya ada di (75, 100].
- Margin R03 meminta ≥ 1,25 × 67,5 = 84,4 req/s. Yang terbukti dari data hanya 75 / 67,5 = **1,11** [H].
- Aturan dipenuhi secara harfiah, tetapi maksudnya (cadangan 25% terhadap runtuh) belum terbukti.

### 2.6 Peluang tingkat putusan H3 pada r = 1,5 (simulasi)

δ = δ_min(1,5) = 0,0119. Satu siklus HPA = 0,947 × 15 / 420 = **0,0338** (fraksi buruk B1-hidup transien 10-31, n = 1).
Jadi δ ≈ **0,35 siklus**, bukan "±setengah siklus" [H].

Model bimodal: S3 per blok = 0,0338 × Bernoulli(p) + N(0, σ), dengan p = peluang CPU tertinggal satu evaluasi. Uji
Wilcoxon eksak satu sisi 0,025 dan HL dengan interval 95% (fungsi `k2_sim`/`k2_stats`), 20.000 ulangan per sel. Isi sel:
bermakna / kecil / CPU unggul / tersingkir / tidak dapat disimpulkan [H].

| Skenario | b = 10 | b = 17 | b = 24 | b = 36 |
|---|---|---|---|---|
| normal, S3 = δ, SD 0,024 (asumsi 23.7) | 0,26 / 0,01 / 0 / 0,03 / 0,70 | 0,41 / 0,05 / 0 / 0,02 / 0,52 | 0,48 / 0,14 / 0 / 0,02 / 0,35 | 0,51 / 0,30 / 0 / 0,02 / 0,17 |
| bimodal p = 0,5, σ 0,010 | 0,56 / 0,02 / 0 / 0 / 0,42 | 0,80 / 0,05 / 0 / 0 / 0,15 | 0,88 / 0,08 / 0 / 0 / 0,04 | 0,93 / 0,07 / 0 / 0 / 0,01 |
| bimodal p = 0,5, σ 0,020 | 0,40 / 0,01 / 0 / 0,01 / 0,59 | 0,63 / 0,02 / 0 / 0 / 0,35 | 0,78 / 0,05 / 0 / 0 / 0,17 | 0,86 / 0,09 / 0 / 0 / 0,05 |
| bimodal p = 0,25, σ 0,010 | 0,13 / 0,05 / 0 / 0,11 / 0,71 | 0,15 / 0,15 / 0 / 0,15 / 0,55 | 0,14 / 0,31 / 0 / 0,19 / 0,36 | 0,09 / 0,54 / 0 / 0,22 / 0,14 |
| bimodal p = 0,25, σ 0,020 | 0,13 / 0,01 / 0 / 0,06 / 0,80 | 0,18 / 0,03 / 0 / 0,09 / 0,70 | 0,20 / 0,10 / 0 / 0,11 / 0,58 | 0,17 / 0,27 / 0 / 0,15 / 0,41 |
| *host* cepat, T_CPU dikalibrasi ulang: S3 = −0,4 × δ, SD 0,020 | 0 / 0 / 0,09 / 0,54 / 0,37 | 0 / 0 / 0,13 / 0,74 / 0,13 | 0 / 0 / 0,19 / 0,78 / 0,03 | 0 / 0 / 0,28 / 0,72 / 0 |

- **Efek terkecil yang terdeteksi** (daya 0,8, SD 0,024): 0,0245 / 0,0181 / 0,0147 / 0,0118 pada b = 10 / 17 / 24 / 36,
  yaitu 0,73 / 0,54 / 0,43 / 0,35 siklus [H].
- **b_perlu pada δ = 0,0119:** 36 (SD 0,024), **58** (SD 0,031), **> 80** (SD 0,037) [H]. Angka 36 sama dengan
  `calibration.json`.
- **Bacaan:** peluang "laju unggul (bermakna)" pada b = 36 berkisar 0,1–0,9, bergantung p, dan ≈ 0 pada *host* cepat
  dengan T_CPU yang dikalibrasi ulang. Ketidakpastian utama ada pada mekanisme dan kalibrasi, bukan pada jumlah blok.

## 3 Tabel penilaian per hipotesis

| Hipotesis | Dapat diuji dengan desain dan angka *ladder*? | Peluang kesimpulan bermakna | Ancaman terbesar | Penilaian |
|---|---|---|---|---|
| **H1a** (S1a = B1-hidup − laju-hidup > 0) | ya. B1-hidup 0,947 (n = 1). Laju-hidup diperkirakan ±0,15–0,2: lintas ambang +46 s, *sync* dan *pod* Ready ±20–40 s, lalu 2 *pod* × 33,75 req/s < C [H] | ≈ 1 [H, 23.7 dan kind 0,668] | margin runtuh dengan *shedding* belum terbukti (§2.5). B1-hidup yang runtuh pada *host* lebih lambat **memperbesar** S1a, jadi tidak membalik arah. Dapat ditebak (sudah ditulis §23.13) | **kuat** |
| **H1b** (S1b ∈ (−δ, δ)) | ya. Kedua lengan tidak memicu (§2.1, §2.3); B1-mati 0,991 | "setara" ≈ 1 (SD selisih ≤ 0,005 di lantai; 23.7) [H] | hasilnya hampir ditentukan aritmetika: batas rasio laju-mati 0,37–0,74 < 1,1. Kalimat "*shedding* adalah prasyarat" tidak menyebut syarat ambang ini | **kuat untuk ambang ini; klaim umum lemah** tanpa SR-3 |
| **H1c** (S1c = laju-mati − laju-mati-T > 0) | ya, tetapi langkah 1b sudah memperlihatkan mekanismenya: *scrape* bertahan, nilainya ±0,7 × ambang | "didukung (bermakna)" ≈ 0; "tidak terbukti" tinggi [P, dari §2.3] | di lantai, pergeseran kecil yang konsisten (kind +0,004) dapat lolos Wilcoxon (10 pasangan positif → p = 1/1024). Tabel 23.6 lalu memetakan "didukung (kecil)" ke kalimat "HPA laju buta karena *endpoint* metrik", yang bertentangan dengan mekanisme (**MF-2**) | **layak dengan perbaikan** (hasil hampir dapat ditebak) |
| **H2** (S2 = laju-mati − CPU-mati > 0) | ya. CPU-mati batas rasio 1,42 > 1,1, laju-mati buta | "didukung (bermakna)" tinggi [P; kind S2 = 0,815, n = 1] | besar efek: target CPU 304m (122% *request*, batas rasio ≤ 1,64) jauh dari K1 (target 50% = 125m, batas rasio ±4), jadi proksi S2 = 0,60 tidak berlaku. *Pod* pertama yang runtuh tidak pulih selama menerima > ±26 req/s (§4.4). Gerbang 1 (c) masih terbuka (**MF-4**) | **kuat (arah)**; besar efek belum dapat diramalkan |
| **H3** (S3 = CPU-hidup − laju-hidup > 0) | secara statistik ya. Secara konstruk tinggal selisih evaluasi pemicu pertama | 0,1–0,9 pada b = 36 (bergantung p); ≈ 0 pada *host* cepat dengan T_CPU dikalibrasi ulang (§2.6) [H] | kalibrasi T_CPU dan CPU per permintaan *host* dapat membalik tafsir dan tidak tertulis di paket 23.5.4 (**MF-1**). b_perlu sangat peka SD. Kind (r = 1,8, N_perlu 2): S3 = −0,012 / −0,0045 (n = 1) [F, indikatif] | **lemah** pada r = 1,5 |
| **H4a** (S4a = dilayani-hidup − laju-hidup > 0, bersyarat rasio jenuh < 1) | uji sah. Syarat S13 kemungkinan tidak terpenuhi dengan L\* = 36 (rasio 1,02–1,11, §2.4) | uji "didukung" ≈ 1 di kedua rezim: laju selesai terlambat ±60 s, jadi S4a ≥ ±0,13 [H]. Klaim RM4 (3) rendah [P] | baris tabel RM4 dipilih dari "rasio jenuh terukur" yang tidak terdefinisi untuk klaster kampanye (**MF-3**). Uji tidak membedakan "tidak dapat memicu" dari "terlambat memicu" | **lemah** |
| **H4b** (deskriptif) | ya, deskriptif | — (batas rasio laju selesai-mati ≤ 0,35, jadi dilayani-mati ≈ B1-mati) | rangkap dengan H1b (sudah ditulis 23.5.6 B) | **tetap deskriptif** |
| **"Urutan sinyal berbalik"** (H2 bermakna dan H3 laju unggul bermakna) | gabungan | ≈ P(H3 bermakna) | sama dengan H3; tidak ada kalimat untuk hasil lain | **lemah** |

## 4 Saran per hipotesis

Setiap saran memuat isi, alasan, bukti, alternatif, kepekaan, jawaban "dari mana", klasifikasi §23.1.1, dan apakah ia
mengubah lingkup.

### 4.1 H1a

**SR-1 — Buktikan margin runtuh dengan *shedding* di hari pilot, dan laporkan "B1-hidup tidak runtuh" per blok.**
- **Isi:**
  - Di hari pilot, bersama ukur ulang R09, jalankan langkah K = 50 pada 80, 85, dan 90 req/s di *pod* baru (1 ulangan ×
    150 s; ±8 menit klaster). λ_runtuh_hidup diganti nilai terendah yang runtuh di *grid* halus ini.
  - Bila nilainya < 84,4 req/s, margin R03 gagal. R04 tidak punya λp lebih rendah dari 1,5 × C, jadi menurut aturan yang
    sudah tertulis desain ditinjau ulang sebelum pembekuan.
  - Di kampanye, "B1-hidup runtuh (*goodput* t 190–540 s < ½ × P)" dilaporkan per blok penuh sebagai keluaran, bukan alasan
    eksklusi.
- **Alasan:**
  - margin yang terbukti hanya 1,11 (§2.5);
  - titik runtuh dengan *shedding* sudah bergeser 125 → 100 req/s antarklaster;
  - menolak juga memakan CPU, sehingga titik runtuh ikut bergeser bila CPU per permintaan berubah.
- **Bukti:**
  - `ladders.md` 10-31 putaran 2 (75 req/s bertahan; 100 req/s *goodput* 2,62 dengan *shed* hanya 8%) [F];
  - 10-30 (105 bertahan, 125 buta, 150 runtuh) [F];
  - AWS Builders' Library: penolakan beban tidak gratis, dan server dapat kehabisan sumber daya bahkan untuk menolak
    (Yanacek 2019) [F].
- **Alternatif:**
  - (i) Terima bacaan harfiah. Murah, tetapi margin tidak terbukti.
  - (ii) Transien B1-hidup pada 84,4 req/s (±20 menit). Lebih dekat ke bentuk *run*, tetapi lebih mahal.
  - (iii) *Grid* halus (usulan). Paling murah yang menutup celah.
- **Kepekaan:**
  - rendah untuk H1a (B1-hidup yang runtuh memperbesar S1a);
  - sedang untuk H3, H4a, dan RM3, karena *pod* pertama yang runtuh sebelum pemicu mengubah kedua lengan sekaligus dan
    menjatuhkan laju selesai.
- **Dari mana:** "84,4 = 1,25 × λp dari aturan margin R03. Langkah 80–90 mengisi celah *grid* 75–100 yang terukur
  2026-10-31."
- **Klasifikasi:** perbaikan murah (pengukuran untuk aturan yang sudah tertulis). **Mengubah lingkup:** tidak.

### 4.2 H1b

**SR-2 — (ditempatkan di SR-17: koreksi arti δ, berlaku untuk semua uji arah dan margin H1b.)**

**SR-3 — Tambahkan syarat berlaku S14 "rasio terima-mati < 1", dan tulis mekanisme kedua di paket H1b/H1c dan di kalimat
H1.**
- **Isi:**
  - Tabel 23.13.1 mendapat baris S14: "Tanpa *shedding*, laju yang diterima aplikasi saat kewalahan, A_mati, berada di
    bawah 1,1 × L\* (rasio A_mati / (1,1 × L\*) < 1)". Nilainya 0,64–0,67 (EKS 1b) dan 0,55–0,59 (kind).
  - Paket 23.5.4 H1b dan H1c mendapat baris "batas atas penghitung diterima tanpa *shedding* = laju penerimaan saat
    kewalahan (penghitung berada sesudah antrean *accept* kernel)".
  - Kalimat H1 di 23.6 mendapat anak kalimat "pada ambang di atas laju penerimaan aplikasi saat kewalahan".
- **Alasan:**
  - pada L\* = 0,8 × C, laju-mati dan laju-mati-T tidak dapat memicu, apa pun letak *endpoint*-nya (§2.1, §2.3);
  - pada ambang yang lebih rendah, misalnya ambang K1 0,3 × C (1,1 × L\* ≈ 15 req/s < 25 req/s), laju-mati-T kemungkinan
    memicu [P]. Hasil H1b dan H1c lalu dapat berbalik;
  - tanpa S14, klaim "*shedding* adalah prasyarat sinyal laju yang dihitung aplikasi" melampaui yang diuji. Kelasnya sama
    dengan temuan M-3 tinjauan v0.4 untuk H4a.
- **Bukti:**
  - langkah 1b 10-30 (25,4 / 26,5 req/s, `up` = 1, antrean 2.049) [F];
  - kind F-T4 [F];
  - transien B1-mati 10-31 (`up` = 0 sejak ≤ +24 s) [F];
  - `listen(2)` (*backlog* = antrean koneksi yang menunggu `accept`) [F];
  - dok HPA (toleransi 0,1) [F].
- **Alternatif:**
  - (i) Biarkan, dan tulis batasannya di BAB 5 saja. Klaim RM1 tetap terlalu umum di BAB 4.
  - (ii) Tambah varian laju-mati-T pada L\* rendah. Mengubah lingkup, jadi tidak diusulkan sekarang; ditulis sebagai saran
    penelitian lanjutan.
- **Kepekaan:** nol terhadap uji; **tinggi** terhadap cakupan klaim RM1.
- **Dari mana:** "A_mati diukur di langkah 1b *ladder* (25,4–26,5 req/s), dibagi ambang efektif HPA 1,1 × L\* (R16,
  toleransi HPA 0,1)."
- **Klasifikasi:** perbaikan murah (teks syarat berlaku dan kalimat; tanpa *run*). **Mengubah lingkup:** tidak.

### 4.3 H1c

**SR-4 — Pisahkan baris "H1 didukung + H1c didukung (kecil)" dari "bermakna", dan perluas catatan lantai ke H1c (MF-2).**
- **Isi:**
  - Di tabel kalimat RM1, kalimat "Tanpa *shedding*, HPA laju buta karena *endpoint* metrik berbagi jalur permintaan …"
    hanya untuk **H1c didukung (bermakna)** (HL ≥ δ).
  - Baris baru untuk **H1c didukung (kecil)**: "Dengan *endpoint* terpisah, fraksi buruk lebih rendah secara statistik,
    tetapi < δ. Letak *endpoint* tidak terbukti memulihkan penskalaan; klaim prasyarat tetap berlaku untuk sinyal laju yang
    dihitung aplikasi pada ambang ini (S14)."
  - Catatan lantai 23.6 diperluas: bila laju-mati-T juga ≥ 0,95, kalimatnya "ketiganya runtuh".
  - Replika maksimum dan status sinyal laju-mati-T dilaporkan bersama kalimat.
- **Alasan:**
  - di lantai fraksi buruk (±0,99), SD selisih sangat kecil (≤ 0,005, §23.7). Pergeseran kecil yang konsisten dapat lolos
    Holm walau laju-mati-T tidak pernah menskalakan. Sumbernya bisa apa saja, misalnya beban *scrape* yang pindah dari
    *event loop* ke *thread*;
  - tabel sekarang memetakan hasil itu ke klaim mekanisme yang berlawanan dengan data 1b.
- **Bukti:**
  - tabel kalimat 23.6 (baris "didukung | didukung (bermakna atau kecil)") [F];
  - kind S1c = +0,004 di lantai (laju-mati-T 0,987, laju-mati 0,991; n = 1) [F];
  - p eksak terkecil dengan 10 pasangan = 1/1024, di bawah langkah Holm 0,0083 (§23.6) [H];
  - langkah 1b: HPA laju-mati-T membaca ±0,7 × ambang [F].
- **Alternatif:**
  - (i) Syarat mekanisme tambahan (laju-mati-T mencapai ≥ 2 *pod* di ≥ setengah blok). Ambang "setengah" BELUM
    BERBASIS.
  - (ii) Pakai δ yang sudah dipra-registrasi (usulan). Dasarnya R27, jadi tanpa angka baru.
- **Kepekaan:** nol terhadap galat tipe I; **tinggi** terhadap kalimat RM1.
- **Dari mana:** "batas 'bermakna' = δ R27; tingkat putusan = `decision_level` K2 yang sudah dipakai untuk H3 dan H2."
- **Klasifikasi:** ***must-fix* (a)**, karena aturan putusan memetakan keluaran ke klaim mekanisme yang tidak diukur.
  Penyelesaiannya satu baris tabel dan satu catatan. **Mengubah lingkup:** tidak (aturan kalimat, sebelum gerbang 5).

**SR-5 — Perbarui prediksi H1c di 23.4 dengan bukti 1b, sebelum pilot.**
- **Isi:** kalimat 23.4 "cukup masuk akal bahwa ia tetap ter-*scrape* dan HPA sempat menskalakan" diganti: "*scrape*
  bertahan (1b, kind), tetapi penghitung hanya ±0,7 × ambang, jadi diperkirakan tidak menskalakan; prediksi H1c: tidak
  terbukti". Prediksi ini ditulis bertanggal sebelum pilot.
- **Alasan:** prediksi yang dipra-registrasi harus memakai bukti yang sudah ada. Kalau tidak, hasil "tidak terbukti" akan
  tampak sebagai kejutan, padahal sudah terlihat di *ladder*.
- **Bukti:** §2.3; Part 24 §24.14.4 (langkah 1b), F-T4 [F].
- **Alternatif:** tidak menulis prediksi (tafsir *post hoc* lebih lemah).
- **Kepekaan:** nol terhadap uji.
- **Dari mana:** "langkah 1b *ladder* EKS 2026-10-30 dan kind 2026-10-27."
- **Klasifikasi:** perbaikan murah (koreksi fakta yang terbukti salah oleh data). **Mengubah lingkup:** tidak.

### 4.4 H2

**SR-6 — Tutup gerbang 1 (c) dan (d) dengan bukti yang sudah ada sebelum pilot, atau catat deviasi bertanggal (MF-4).**
- **Isi:** Part 24 §24.16.10 menulis (c) dan (d) "tetap terbuka, butuh pilot". Pemilik memilih satu dari dua jalan:
  - **(i) menutup keduanya sekarang:**
    - (c) dengan dok HPA (CPU *pod* yang belum siap disisihkan; periode inisialisasi 5 menit; *initial-readiness-delay*
      30 s), kode `replica_calculator.go` (diverifikasi tinjauan v0.4), dan *run* kind CPU-mati yang menskalakan ke 5 *pod*
      dengan T_cukup-Ready 64 s;
    - (d) dengan transien EKS 0,991 → 0,947, kind 0,989 → 0,889, dan K1 0,996 → 0,888;
    - ditambah catatan bahwa pilot memperhalus angka;
  - **(ii)** mencatat pelewatan gerbang 1 untuk pilot sebagai deviasi bertanggal, dengan risikonya.
- **Alasan:** protokol (`~/.claude/CLAUDE.md`) meminta gerbang 1–3 lolos sebelum pilot *cloud*. Butir gerbang yang
  "butuh pilot" membuat syarat pilot melingkar.
- **Bukti:** Part 24 §24.16.10, §24.6 butir 5, §24.7 (`kinda-b02f-p6`) [F]; dok HPA §9 [F].
- **Alternatif:** (i) atau (ii). Tidak ada alternatif yang patuh protokol selain keduanya.
- **Kepekaan:** nol terhadap hasil; menyangkut kepatuhan protokol.
- **Dari mana:** "aturan gerbang protokol pemilik 2026-10-11."
- **Klasifikasi:** ***must-fix* (c)** (protokol), dengan penyelesaian murah. **Mengubah lingkup:** tidak.

**SR-7 — Tulis bahwa besar efek H2 tidak dapat diambil dari K1, dan pra-registrasi mekanisme *pod* pertama yang tidak
pulih.**
- **Isi:**
  - Prediksi 23.4 dan skenario daya 23.7 untuk H2 diberi catatan bahwa proksi S2 = 0,60 berasal dari K1 dengan target CPU
    50% *request* (125m, batas rasio ±4), sedangkan di sini T_CPU = 304m (batas rasio ≤ 1,64). Penskalaan CPU-mati karena
    itu ⌈N × ≤ 1,64⌉ per *sync*, bukan 1 → 4.
  - Mekanisme berikut ditulis di lembar konstruk dan dilaporkan lewat T_cukup-sehat dan laju selesai per *pod* yang sudah
    ada: *pod* pertama yang runtuh menyimpan *backlog* basi (±2.048 koneksi) dan tidak pulih selama kedatangannya > ±26
    req/s.
- **Alasan:**
  - S2 hampir pasti ≫ δ (laju-mati di lantai), tetapi besarnya menentukan kalimat "bermakna";
  - besarnya juga menentukan tafsir RM3 (CPU-mati dapat menskalakan berlebih: kind 5 *pod* untuk N_perlu 2);
  - pola "sistem tetap di keadaan buruk setelah pemicunya hilang, karena kerja yang sia-sia" dikenal di literatur sebagai
    *metastable failure* (Huang dkk. 2022; Bronson dkk. 2021 [BD untuk definisi persisnya]);
  - AWS Builders' Library menjelaskan bahwa permintaan yang kliennya sudah *timeout* tetap dikerjakan server, dan kerja
    sia-sia itu memperparah kelebihan beban (Yanacek 2019) [F].
- **Bukti:**
  - §23.2 (K1 H2 target 50%) [F];
  - `calibration.json` (T_CPU 304) [F];
  - transien B1-mati (antrean *accept* 2.050, *listen overflow* 39.503, laju selesai → 0) [F];
  - langkah 1b (A_mati ±26) [F];
  - kind CPU-mati 0,176, replika maks 5 [F, indikatif].
- **Alternatif:** biarkan proksi K1 tanpa catatan. Daya H2 tidak bermasalah, tetapi angka "S2 0,60" akan dikutip seolah
  berlaku di sini.
- **Kepekaan:** nol terhadap uji arah; sedang terhadap kalimat besar efek H2 dan RM3.
- **Dari mana:** "batas rasio CPU = *limit* 500m / T_CPU 304m; K1 = 500m / 125m."
- **Klasifikasi:** perbaikan murah (teks) + batasan BAB 5 (besar efek H2 bergantung pada T_CPU). **Mengubah lingkup:**
  tidak.

### 4.5 H3

**SR-8 — Kalibrasi T_CPU langsung di 1,1 × L\* pada setiap *node* `sut` baru, catat batas rasio CPU di paket H3, dan buat
kalimat H3 bersyarat (MF-1).**
- **Isi:**
  1. Untuk setiap *node* `sut` baru (klaster baru, atau *node group* yang dinaikkan dari 0), jalankan cek pemicu langkah 5
     sebelum *run* pertama sesi: `k2_checks.py trigger`, 39,6 req/s, 3 ulangan, *pod* baru, ±20 menit.
     - **T_CPU sesi = rerata CPU H2p terukur pada 1,1 × L\* dibagi 1,1.** Ini rumus R17 dengan CPU diukur langsung, bukan
       diinterpolasi dari kurva *ladder*.
     - L\*, λp, K, δ, dan b tetap. CPU-mati memakai T_CPU yang sama (R17).
  2. Toleransi R18 dicek ulang dengan angka itu, dan galat baku kalibrasi dilaporkan (SD H2p 0,037 / √3 ≈ ±2%).
  3. Paket 23.5.4 H3 mendapat baris "batas rasio CPU = CPU jenuh / T_CPU, bergantung CPU per permintaan *host*: 1,43–1,53
     di 10-31; ±2,0 pada CPU per permintaan seperti 10-30 dengan T_CPU dikalibrasi ulang. Batas rasio laju λp / L\* =
     1,875. Selisih waktu lintas ambang ditentukan keduanya". Angka "rasio ≤ ±1,75" yang sekarang ada di paket diganti.
  4. Kalimat H3 menyebut batas rasio CPU dan T_CPU per sesi. HL H3 per sesi dilaporkan sebagai kepekaan pra-registrasi,
     di samping HL per jenis blok (23.5.3).
  5. Pemilik memilih sebelum pilot antara kalibrasi per *node* (usulan) dan T_CPU tetap.
- **Alasan:**
  - (i) pada r = 1,5, satu-satunya pembeda H3 adalah evaluasi pemicu pertama, dan di transien 10-31 margin yang
    memutuskannya 1,3% (§2.2);
  - (ii) dua cara mengukur T_CPU pada klaster yang sama berbeda ±5% (304m vs ±288m);
  - (iii) pergeseran antarklaster 31% setara ±15 s waktu lintas, sebesar seluruh efek yang diharapkan;
  - (iv) CPU jenuh dibatasi *limit* dan hampir sama pada kedua hari, sehingga cara kalibrasi menentukan batas rasio CPU,
    yang lalu dapat melampaui batas rasio laju (2,0 > 1,875).
  - Paket 23.5.4 menulis dinamika transien sebagai bagian "jenis sinyal" dengan angka tetap, tanpa ketergantungan ini.
- **Bukti:**
  - transien B1-hidup (`prom_k2_cpu_ready.json`, `prom_k2_received.json`, `prom_cpu_throttled_ratio.json`) [F];
  - `trigger-check-ship.json` (H2p 1,066 / 0,998 / 1,058; Part 24 §24.16.5) [F];
  - `calibration.json` 10-30 dan 10-31 [F];
  - dok Kubernetes *Resource Management*: *limit* CPU ditegakkan dengan *throttling* [F];
  - Leitner & Cito 2016: kinerja instans dengan konfigurasi yang persis sama dapat sangat berbeda [F];
  - simulasi §2.6 [H].
- **Alternatif:**
  - **(a) kalibrasi langsung per *node* (usulan).** Menjaga konstruk "titik pemicu tunak yang sama" yang ditulis kalimat
    H3. Harganya: batas rasio CPU berubah per *host*, dan pada *host* cepat tanda H3 dapat berbalik ke arah CPU (model
    linear: CPU lintas ±1 s lebih dulu) [H]. Harga ini dilaporkan, bukan disembunyikan.
  - **(b) T_CPU tetap 304m.** Batas rasio CPU hampir tetap (±1,4–1,5), karena CPU jenuh dibatasi *limit*. Tetapi pada
    *host* lain kesetaraan pemicu tunak gagal: dengan CPU per permintaan 10-30, rasio cek pemicu H2p ±0,76, jauh di luar
    toleransi ±0,075 [H]. Kalimat "titik pemicu tunak yang sama" lalu salah.
  - **(c) memilih *node* sampai CPU per permintaan cocok.** Mempersempit generalisasi dan menambah biaya ganti *node*.
    Kriteria "cocok" BELUM BERBASIS.
  - **(d) usulan §24.16.6 apa adanya** (ukur ulang C di 0,9 / 1,0 / 1,1 × C, lalu T_CPU dari kurva). Titik 39,6 tidak
    diukur langsung, dan bias kurva ±5% terwarisi (§5.4).
- **Kepekaan:** **tinggi** untuk H3 (dapat membalik tafsir); sedang untuk besar S2; nol untuk H1a, H1b, H1c; rendah untuk
  H4a.
- **Dari mana:** "T_CPU = CPU H2p yang diukur pada 1,1 × L\* dibagi 1,1 (rumus R17), di *node* `sut` yang dipakai sesi
  itu."
- **Klasifikasi:** ***must-fix* (a)**, karena perancu ini dapat membalik tafsir H3 dan tidak tertulis di paket 23.5.4.
  Penyelesaiannya murah: teks, ditambah ±20 menit klaster per sesi (±US$0,17 per sesi pada c ≈ US$0,504 per jam klaster,
  §23.9) [H]. **Mengubah lingkup:** tidak. Ini pengisian angka dari rumus R17 yang sudah tertulis. Frekuensi pengukurannya
  mengubah aturan R09, jadi perlu keputusan pemilik bertanggal.

**SR-9 — Pra-registrasi keluaran mekanisme H3: selisih waktu pemicu per blok dan selisih evaluasi di dalam *run*.**
- **Isi:** dua keluaran deskriptif, dilaporkan bersama putusan H3 (median, HL, dan proporsi Δ_eval ≥ 1):
  - (a) per blok: Δ_pemicu = `t_first_ratio_over_1_1_s` CPU-hidup − `t_first_ratio_over_1_1_s` laju-hidup. Angka ini sudah
    dihitung `k2_topik_a.run_outcomes`;
  - (b) per *run* dengan *shedding*, sebelum keputusan penskalaan pertama: Δ_eval = jumlah evaluasi aturan antara saat laju
    diterima > 1,1 × L\* dan saat H2p > 1,1 × T_CPU. B1-hidup dibaca sepanjang jendela; CPU-hidup, laju-hidup, dan
    dilayani-hidup sampai *scale-up* pertama. Datanya dari deret yang sudah diekspor tiap *run*.
- **Alasan:**
  - S3 pada r = 1,5 adalah campuran "0 atau ±1 siklus" (§2.6);
  - Δ_eval di dalam satu *run* membaca mekanisme itu tanpa derau antar-*run* (fase *sync* HPA dan waktu *pod* Ready
    berbeda antar-*run*);
  - dengan Δ_eval, putusan "kecil" atau "tidak dapat disimpulkan" dapat dijelaskan, dan SR-10 punya dasar.
- **Bukti:**
  - transien B1-hidup: Δ_eval = 1 pada T_CPU 304m, 0 pada T_CPU ≤ 299m [F/H];
  - simulasi: p = 0,25 vs 0,5 mengubah P(bermakna) pada b = 36 dari 0,09–0,17 menjadi 0,86–0,93 [H];
  - `k2_runner.py:531–545` (deret diekspor untuk semua *run*) [F].
- **Alternatif:**
  - (i) emulasi HPA K2 (`k2_replay.py`). Sudah dibuang di 23.3.3 dan lebih berat.
  - (ii) hanya Δ_pemicu (a). Lebih berderau.
- **Kepekaan:** nol terhadap uji; tinggi terhadap tafsir H3.
- **Dari mana:** "dihitung dari deret `k2:http_requests_received:rate1m` dan `k2:container_cpu_usage_cores:rate1m_ready`
  yang sudah diekspor tiap *run*, dengan ambang L\* dan T_CPU."
- **Klasifikasi:** perbaikan murah (analisis atas ekspor yang ada). **Mengubah lingkup:** tidak mengubah hipotesis,
  konfigurasi, atau sinyal; menambah keluaran sekunder (23.5.5). Pemilik menilai apakah tambahan ini termasuk "perluasan".

**SR-10 — Beri label BELUM BERBASIS pada SD proksi untuk r = 1,5, dan pilih b_H3 lewat simulasi daya dari pilot
(protokol gerbang 4).**
- **Isi:**
  1. Dasar "SD selisih 0,024 (proksi K1)" di R47 diberi label **BELUM BERBASIS untuk r = 1,5**.
     - Cara mendapat dasarnya: di gerbang 4, simulasi daya dengan p dari Δ_eval (SR-9) dan derau per *run* dari pilot
       (8 *run* hidup dalam 2 blok penuh).
     - Ini yang diminta protokol gerbang 4 ("*estimate the variance and choose the number of repetitions by a power or
       sample-size simulation*"). Yang sekarang berlaku adalah deviasi 23.1.
     - Data pilot tidak masuk uji, jadi memakai varians pilot untuk memilih b tidak menaikkan galat tipe I [P, praktik
       *sample-size re-estimation*].
  2. Sampai saat itu berlaku aturan tertulis b_H3 = min(36, b_max). Bila b_max < 36, efek terkecil yang terdeteksi
     dibekukan di muka (§2.6): 0,0245 / 0,0181 / 0,0147 / 0,0118 pada b = 10 / 17 / 24 / 36.
  3. Biaya ditulis supaya pemilik dapat menimbang:
     - 26 blok H3 tambahan = 52 *run* ≈ 16,0 jam klaster ≈ US$8,1 *node* + ±US$1,6 *control plane* [H, c §23.9];
     - λp2 yang gugur menghemat 18 *run* ≈ 5,6 jam;
     - kampanye menjadi 10 × 8 + 26 × 2 + 3 = **135 *run*** (±47 jam dengan *run* ulang 10% dan 5 sesi), dibanding 115 di
       §23.9 [H].
- **Alasan:**
  - proksi SD K1 berasal dari r = 2,1, N_perlu 3, jalur CPU AKS ±61 s, dan target CPU 50%. Mekanisme H3 di sini berbeda
    (§5.1);
  - b_perlu sangat peka SD: 36 / 58 / > 80 pada SD 0,024 / 0,031 / 0,037 [H];
  - menambah blok hanya mengurangi galat sampel; ketergantungan pada *host* dan T_CPU (SR-8) sistematis dan tidak
    berkurang.
- **Bukti:** §2.6; §23.7 (proksi K1, kepekaan SD); kind H3 (r = 1,8, N_perlu 2) S3 −0,012 / −0,0045 [F, n = 1].
- **Alternatif:**
  - (i) proksi K1 apa adanya. Konsisten dengan Part 19, tetapi dasarnya lemah.
  - (ii) δ setengah siklus terukur (SR-17), yang memberi b_perlu 19.
  - (iii) b dari pilot (usulan).
- **Kepekaan:** sedang (daya dan biaya; galat tipe I tidak berubah).
- **Dari mana:** "SD dan p dari pilot topik A di EKS pada r = 1,5, bukan dari K1 AKS pada r = 2,1."
- **Klasifikasi:** perbaikan murah (aturan 23.7 belum beku). **Mengubah lingkup:** tidak. Aturan b berubah, jadi perlu
  deviasi bertanggal (arahnya kembali ke protokol).

**SR-11 — Tambah syarat berlaku S15 "N_perlu = 2 (satu langkah penskalaan)", dan sebut dalam kalimat H3.**
- **Isi:**
  - Tabel 23.13.1 mendapat baris S15: "beban puncak cukup dilayani 2 *pod* (λp / C_SLO = 1,5); klaim RM2 tentang waktu
    pemicu pertama, bukan penskalaan bertahap".
  - Kalimat H3 ditambah "pada beban yang perlu satu langkah penskalaan".
  - Di BAB 5: pada r = 2,1 (N_perlu 3), batas rasio CPU (≤ 1,64) akan memperlambat langkah kedua, tetapi r itu tidak dapat
    diuji karena *shedding* di dalam *pod* runtuh di ≤ 100 req/s.
- **Alasan:** mekanisme yang membedakan sinyal pada beban berat (penskalaan bertahap dengan batas rasio CPU) tidak ada pada
  N_perlu = 2 (§5.1). Kalimat H3 tanpa syarat ini akan dibaca berlaku umum.
- **Bukti:** `calibration.json` (N_perlu 2, R03/R04); §2.1; dok HPA (⌈N × rasio⌉) [F].
- **Alternatif:** menaikkan λp untuk H3 saja. Mengubah lingkup, dan margin gagal di atas 67,5, jadi tidak diusulkan.
- **Kepekaan:** nol terhadap uji; tinggi terhadap cakupan klaim RM2.
- **Dari mana:** "N_perlu = ⌈λp / C_SLO⌉ = ⌈67,5 / 45⌉ = 2 (23.5.5)."
- **Klasifikasi:** batasan BAB 5 + perbaikan murah (teks). **Mengubah lingkup:** tidak.

### 4.6 H4a

**SR-12 — Definisikan "rasio jenuh terukur" yang memilih baris tabel RM4 dari data kampanye sendiri (MF-3).**
- **Isi:**
  - Rasio jenuh untuk tabel RM4 = **median per blok penuh dari laju selesai per *pod* B1-hidup pada t 190–540 s, dibagi
    1,1 × L\***. B1-hidup ada di setiap blok penuh, jadi tidak ada *run* tambahan.
  - Rasio per blok dan kedua angka *ladder* dilaporkan juga.
  - Baris baru untuk kasus rasio per blok di kedua sisi 1: "ambang berada di tepi plato satu *pod*; laju selesai
    menskalakan di sebagian *run* dan terlambat".
  - Kalimat "penghitung harus berada sebelum titik *shedding*" hanya ditulis bila semua rasio per blok < 1.
- **Alasan:**
  - angka *ladder* berada di kedua sisi 1 (0,997 dan 1,056);
  - dengan L\* = 36 tetap, plato 10-30 memberi 1,108 dan transien 10-31 memberi 1,015 (§2.4);
  - tanpa definisi, kalimat RM4 dapat bertentangan dengan lintasan dilayani-hidup di kampanye.
- **Bukti:**
  - `calibration.json` 10-30 dan 10-31 [F];
  - `prom_k2_served.json` transien (plato 38,9–40,7) [F];
  - dok HPA (toleransi 0,1; ⌈N × rasio⌉) [F];
  - tabel RM4 23.6 ("Rasio jenuh terukur" tanpa sumber pengukuran) [F].
- **Alternatif:**
  - (i) rasio *ladder* yang dibekukan. Murah, tetapi berasal dari klaster lain.
  - (ii) rasio dari *run* dilayani-hidup sendiri sebelum *scale-up*. Lebih langsung, tetapi bergantung pada keluaran yang
    diuji.
  - (iii) pita ±x di sekitar 1. Lebar pita BELUM BERBASIS; dasarnya baru ada dari sebaran plato per *run* di pilot.
- **Kepekaan:** nol terhadap uji S4a; **tinggi** terhadap kalimat RM4.
- **Dari mana:** "P diukur dari B1-hidup di blok kampanye yang sama; 1,1 = toleransi bawaan HPA."
- **Klasifikasi:** ***must-fix* (a)**, karena kalimat simpulan uji konfirmatori dipilih dari besaran yang tidak terdefinisi
  untuk data uji. **Mengubah lingkup:** tidak (aturan kalimat).

**SR-13 — Tulis prediksi H4a sebelum pilot, dan jadikan lintasan dilayani-hidup bacaan utama mekanisme.**
- **Isi:**
  - Prediksi bertanggal: "S4a didukung (bermakna) di kedua rezim. Bila rasio ≥ 1, laju selesai lewat ambang ±60 s setelah
    laju diterima (±4 evaluasi, S4a ≥ ±0,13); bila < 1, tidak lewat (S4a ≈ 0,79)".
  - Keluaran mekanisme yang dilaporkan: `t_first_ratio_over_1_1_s` dilayani-hidup, replika maksimum, dan proporsi *run*
    dilayani-hidup yang menskalakan sebelum +120 s.
- **Alasan:** uji S4a tidak membedakan "tidak dapat memicu" dari "terlambat memicu". Yang membedakan adalah lintasan
  replika.
- **Bukti:** §2.2 (laju selesai lewat +105,9 s vs laju diterima +45,9 s); §23.7 RM4 (S4a ≈ 0,79 bila rasio < 1) [F/H].
- **Alternatif:** hanya tingkat putusan (kurang informatif).
- **Kepekaan:** nol terhadap uji.
- **Dari mana:** "waktu lintas dari transien B1-hidup 10-31; ±0,0338 per siklus dari fraksi buruk B1-hidup."
- **Klasifikasi:** perbaikan murah. **Mengubah lingkup:** tidak.

**SR-14 — (Opsi pemilik, tidak direkomendasikan) Turunkan H4a menjadi deskriptif.**
- **Isi:** RM4 tanpa uji konfirmatori; dilayani-hidup tetap di blok penuh sebagai bacaan deskriptif.
- **Alasan:** syarat S13 kemungkinan tidak terpenuhi, dan uji hampir pasti "didukung".
- **Bukti:** §2.4, SR-12.
- **Alternatif:** mempertahankan H4a dengan SR-12 dan SR-13 (usulan). Uji tetap murah (*run* sudah ada di blok), dan RM4
  tetap terjawab dengan kalimat yang jujur.
- **Kepekaan:** menghilangkan satu keluarga uji; tidak mengubah *run*.
- **Dari mana:** —
- **Klasifikasi:** opsi. **Mengubah lingkup: ya** (hipotesis), jadi hanya sebagai deviasi bertanggal pemilik di gerbang 5.

### 4.7 H4b (deskriptif)

**SR-15 — Tidak ada perubahan. Tulis prediksinya dan fungsinya sebagai replikasi K1.**
- **Isi:**
  - Prediksi: dilayani-mati ≈ B1-mati, dengan batas rasio laju selesai-mati ≤ 0,35 (§2.1), sehingga S4b ≈ S1b.
  - Di BAB 4, H4b ditulis sebagai replikasi pilot K1 di EKS: sinyal laju selesai (sinyal H3/K1) tidak menskalakan tanpa
    *shedding*.
- **Alasan:** biayanya kecil (3 *run*), dan hasilnya menghubungkan topik A dengan temuan K1 yang menjadi asal topik ini.
- **Bukti:** transien B1-mati (laju selesai ≤ 12,5 sebelum `up` = 0) [F]; Part 08 §8.7 [F lewat §23.2].
- **Alternatif:** membuang dilayani-mati. Menghemat ±1 jam, tetapi mengubah lingkup dan kehilangan replikasi.
- **Kepekaan:** nol terhadap uji.
- **Dari mana:** —
- **Klasifikasi:** batasan BAB 5 (rangkap dengan H1b, sudah ditulis 23.5.6 B). **Mengubah lingkup:** tidak.

### 4.8 Klaim gabungan "urutan sinyal berbalik"

**SR-16 — Tulis kalimat untuk hasil gabungan yang lain.**
- **Isi:** 23.6 sekarang hanya mengatur kapan klaim ditulis. Tambahan:

  | H2 | H3 | Kalimat |
  |---|---|---|
  | bermakna | laju unggul (kecil) / tidak dapat disimpulkan | "Tanpa *shedding* CPU lebih andal. Dengan *shedding*, pada beban satu langkah penskalaan, keunggulan laju < δ atau tidak dapat disimpulkan; urutan berbalik tidak terbukti." |
  | bermakna | keunggulan laju ≥ δ tersingkir / CPU unggul | "Tanpa *shedding* CPU lebih andal, dan dengan *shedding* laju tidak lebih andal; urutan tidak berbalik pada rancangan ini." |
  | tidak bermakna | apa pun | "Urutan berbalik tidak dapat ditulis, karena keunggulan CPU tanpa *shedding* tidak bermakna." |

- **Alasan:** peluang klaim gabungan ≈ P(H3 bermakna), yang lebar (§2.6). Kalimat untuk hasil lain harus ada sebelum data.
- **Bukti:** tabel 23.6 [F]; §2.6 [H].
- **Alternatif:** menulis kalimat setelah data. Itu eksploratori menurut protokol.
- **Kepekaan:** nol terhadap uji.
- **Dari mana:** "kombinasi tingkat putusan H2 dan H3 yang sudah dipra-registrasi."
- **Klasifikasi:** perbaikan murah. **Mengubah lingkup:** tidak.

### 4.9 Lintas hipotesis

**SR-17 — Betulkan arti δ pada r = 1,5: ±⅓ siklus HPA, bukan "±setengah siklus".**
- **Isi:**
  - Di 23.0, 23.6 (kalimat H2 dan H3), 23.13, dan R27, frasa "±setengah siklus HPA" diganti "±⅓ siklus HPA pada r = 1,5"
    (0,0119 / 0,0338 = 0,35).
  - Kolom 2 × δ (0,024) ditulis "≈ 0,7 siklus", bukan "≈ satu siklus".
  - Tabel putusan memuat juga tingkat pada satu siklus terukur (0,034).
- **Alasan:**
  - premis δ_min ("*pod* yang kurang kapasitas tetap melayani C dengan baik") tidak berlaku (§23.6, tinjauan v0.4 M-2);
  - akibatnya makin besar pada r yang lebih kecil: δ_min turun sebanding (1 − 1/r), padahal harga satu siklus tetap ±0,034,
    karena fraksi buruk B1-hidup ±0,95 hampir tidak bergantung r.
- **Bukti:** transien B1-hidup 0,947 [F]; `k2_stats.delta_min` [F]; §2.6 [H].
- **Alternatif (pemilik):**
  - δ = ½ × f_B1-hidup × 15 / 420 = 0,0169. Arti "setengah siklus" terjaga, dan b_perlu turun ke 19 [H].
  - Ini perubahan aturan yang sudah diputuskan 2026-10-27 (M-2 opsi a), jadi deviasi bertanggal.
  - Tidak direkomendasikan bila alasannya hanya biaya. Kepekaannya: H3 (tingkat bermakna lebih sulit dicapai) dan margin
    kesetaraan H1b (lebih longgar).
- **Kepekaan:** nol terhadap uji (koreksi teks); arti kata "bermakna" berubah di naskah.
- **Dari mana:** "satu siklus HPA = fraksi buruk B1-hidup 0,947 × 15 s / 420 s jendela; δ = δ_min(1,5) konvensi K2."
- **Klasifikasi:** perbaikan murah (koreksi fakta). **Mengubah lingkup:** tidak (alternatifnya mengubah aturan δ, bukan
  lingkup).

**SR-18 — Catat CPU per permintaan pada λ0 per *run*, dan ekspor pembagian CPU *user*/*system*.**
- **Isi:**
  - Kovariat per *run*: CPU per permintaan *pod* layanan pada t 0–120 s (λ0 = 9 req/s), dari `k2_cpu_all` dan
    `k2_received` yang sudah diekspor.
  - Prometheus menyimpan `container_cpu_user_seconds_total` dan `container_cpu_system_seconds_total` untuk *pod* layanan
    (perbaikan implementasi).
  - `lscpu` dan model CPU tetap dicatat per sesi (DQ8).
- **Alasan:** penyebab selisih ±40% belum diketahui (§24.16.6). Kovariat λ0 memperlihatkan apakah selisih hanya antarklaster
  atau juga berubah di dalam sesi, dan pembagian *user*/*system* membedakan kerja aplikasi dari kerja *kernel*.
- **Bukti:** §24.16.6 (kelebihan sudah ada pada 10–20 req/s; data *user*/*system* tidak tersedia) [F]; Leitner & Cito 2016
  [F].
- **Alternatif:** cek CPU per *node* seperti D8 di tiap sesi. Lebih mahal dan tidak memperlihatkan beban layanan.
- **Kepekaan:** nol terhadap uji; tinggi terhadap penjelasan BAB 4–5.
- **Dari mana:** "dihitung dari ekspor yang sudah ada pada 120 s pertama tiap *run*."
- **Klasifikasi:** perbaikan murah (implementasi, diizinkan §23.1.1 butir 1). **Mengubah lingkup:** tidak.

**SR-19 — Bekukan K = 50, dan laporkan K tersirat per sesi.**
- **Isi:**
  - K tetap 50 (hasil aturan R10/R11).
  - Di ukur ulang R09, K tersirat ⌈C_SLO × SLO⌉ dilaporkan per sesi.
  - Di BAB 5 ditulis bahwa K = 50 > K tersirat 45 di klaster 10-31. Waktu tinggal ≈ K / P = 1,2 s > SLO, sehingga fraksi
    buruk B1-hidup 0,947 menentukan harga satu siklus dan arti δ.
- **Alasan:** konvergensi K membandingkan C dari dua klaster (D9) dan berada tepat di batas 10%.
- **Bukti:** `calibration.json` (`K_implied` 45, `change_vs_previous` 0,1) [F]; cek K′ 10-30 (fraksi lambat 0,10 dengan
  K′ = 44 vs 0,354 dengan K = 50) [F].
- **Alternatif:** putaran K ulang di hari pilot. Mengubah B1-hidup, δ, dan rasio jenuh di tengah tahap; tidak diusulkan.
- **Kepekaan:** sedang untuk RM3 dan δ; rendah untuk arah uji.
- **Dari mana:** "K = ⌈C₁ × SLO⌉ = 50 dari R10, diterima R11 (perubahan C 10%)."
- **Klasifikasi:** batasan BAB 5. **Mengubah lingkup:** tidak.

**SR-20 — Gabungkan perubahan teks hipotesis dari tinjauan ini ke satu bahan persetujuan pembimbing (S-L5).**
- **Isi:** SR-3, SR-4, SR-11, SR-12, SR-16, dan SR-17 mengubah kalimat dan syarat berlaku, bukan hipotesis. Semuanya
  dirangkum dalam satu halaman untuk S-L5, supaya pembimbing menyetujui rumusan yang akan dibekukan.
- **Alasan:** S-L5 masih terbuka, dan kalimat yang disetujui lalu diubah menambah putaran.
- **Bukti:** §23.1.1 S-L5; Part 24 §24.16.8 D1 [F].
- **Alternatif:** mengirim per perubahan.
- **Kepekaan:** nol.
- **Dari mana:** —
- **Klasifikasi:** perbaikan murah (protokol). **Mengubah lingkup:** tidak.

## 5 Bahasan khusus yang diminta

### 5.1 Akibat r = 1,5 dan b_perlu 36 terhadap H3

1. **Mekanisme menyempit.**
   - N_perlu = 2, jadi kedua sinyal hanya perlu satu keputusan 1 → 2 (batas rasio laju 1,87 dan CPU 1,43–1,53 sama-sama
     > 1,1).
   - Setelah dua *pod* Ready, beban per *pod* 33,75 req/s. Pada beban itu rasio laju ±0,94 dan rasio CPU ±0,9–0,95, jadi
     keduanya diam di 2 [H].
   - Selisih tinggal di evaluasi pemicu pertama. Pada r = 2,1 (N_perlu 3), batas rasio CPU ≤ 1,64 akan memperlambat
     langkah kedua. Itulah sumber keunggulan laju yang diharapkan 23.4, dan sumber itu hilang.
2. **Besar efek.**
   - Selisih waktu lintas ±0–11 s [H, model linear dan transien §2.2], jadi peluang CPU tertinggal satu evaluasi p ≈ 0–0,7.
   - E[S3] ≈ p × 0,034 ≈ 0–0,024 (0–2 × δ, < 1 siklus).
   - Kind pada r = 1,8 dengan N_perlu 2 memberi S3 −0,012 / −0,0045 (n = 1) [F, indikatif].
3. **δ dan b.**
   - δ = 0,0119 ≈ ⅓ siklus (SR-17), dan b_perlu 36 dengan proksi SD K1. Proksi itu tidak mewakili mekanisme bimodal ini
     (SR-10).
   - Pada b = 36, peluang "laju unggul (bermakna)" 0,1–0,9 bergantung p, dan ≈ 0 pada *host* cepat dengan T_CPU yang
     dikalibrasi ulang (§2.6).
4. **Kesimpulan.**
   - Menambah 26 blok (±16 jam klaster) mengurangi galat sampel, tetapi tidak menjawab apakah selisih yang terukur berasal
     dari "jenis sinyal" atau dari kalibrasi T_CPU.
   - Urutan yang disarankan:
     - selesaikan MF-1 dulu (aturan T_CPU dan baris paket);
     - ukur p lewat Δ_eval di pilot (SR-9);
     - baru pilih b (SR-10).
   - H3 tetap konfirmatori, dengan kalimat bersyarat N_perlu = 2 (SR-11).

### 5.2 Variasi CPU per permintaan antarklaster terhadap R17/R18 (H2, H3) dan rasio jenuh H4a

- **R17/R18 (kesetaraan pemicu tunak).** Toleransi R18 hanya berlaku di klaster tempat cek pemicu dijalankan.
  - Dengan T_CPU 304m dan CPU per permintaan seperti 10-30, rasio H2p pada 1,1 × L\* ±0,76. Itu di luar ±0,075 (H2p) dan
    ±0,198 (Resource) [H].
  - Kalimat H3 "titik pemicu tunak yang sama" karena itu hanya benar bila T_CPU dikalibrasi di *node* `sut` yang dipakai
    (SR-8).
  - Di dalam satu klaster pun, kurva *ladder* (304m) dan cek pemicu langsung (±288m) berbeda ±5%. Untuk H3 pada r = 1,5,
    selisih itu sudah menentukan (§2.2).
- **H3.** Kalibrasi menjaga kesetaraan tunak, tetapi menggeser batas rasio CPU transien (1,45 ↔ 2,0). Kalibrasi ulang
  menjaga konstruk yang ditulis, sedangkan T_CPU tetap menjaga dinamika transien. Keduanya tidak dapat dijaga sekaligus.
  - Usulan: pilih kalibrasi (konstruk tertulis) dan laporkan batas rasio CPU per sesi sebagai syarat tafsir (MF-1).
- **H2.**
  - Arah tidak terancam: batas rasio CPU-mati ±1,4 > 1,1 pada kedua cara kalibrasi.
  - Besar efek berubah. Dengan T_CPU yang lebih tinggi dari "seharusnya", *pod* sehat di N = 2 membaca rasio lebih rendah,
    sehingga langkah ke 3 *pod* dapat tidak terjadi [H, rata-rata CPU dua *pod* ±1,04–1,18 × T_CPU, di sekitar toleransi].
  - Klaim H2 tidak menyebut kesetaraan pemicu (paket H2 memang berbeda jalur), jadi cukup ditulis sebagai batasan (SR-7).
- **H4a.**
  - L\* dibekukan (36), sedangkan P bergantung *host*: rasio jenuh dengan L\* tetap 1,015–1,108 di dua klaster (§2.4).
  - Syarat S13 (< 1) hanya terpenuhi pada *host* yang lebih lambat dari 10-31, dan rasionya harus dibaca dari blok
    kampanye (MF-3).

### 5.3 Tanda H1c dari putaran 1b

- **Tanda yang diharapkan: ≈ 0, bukan berlawanan.**
  - Laju-mati-T bertahan ter-*scrape*, tetapi membaca 25,4–26,5 req/s, ±0,7 × ambang, sehingga HPA tidak menskalakan.
    Laju-mati kehilangan *scrape* sejak ≤ +24 s.
  - Keduanya tetap 1 *pod*, jadi fraksi buruk ≈ B1-mati ≈ 0,99 dan S1c ≈ 0 (kind: +0,004).
- **Putusan yang paling mungkin:** "tidak terbukti". Efek sebesar δ tersingkir karena SD di lantai kecil.
- **Risiko:** "didukung (kecil)" dari pergeseran kecil yang konsisten. Tabel kalimat sekarang memetakannya ke klaim
  *endpoint* yang salah (MF-2).
- **Arti 1b untuk RM1:**
  - penjelasan saingan "letak *endpoint*" tersingkir sebagai penyebab **tunggal** kebutaan pada ambang ini;
  - penyebab yang mengikat adalah posisi penghitung sesudah antrean *accept* kernel (S14, SR-3);
  - kalimat H1 "juga bila metrik dilayani di *thread* terpisah" benar untuk ambang ini, tetapi tidak untuk ambang di bawah
    A_mati / 1,1 ≈ 23 req/s (≈ 0,5 × C) [H].

### 5.4 Usulan §24.16.6: ukur ulang R09 di setiap *node* `sut` baru dan hitung ulang T_CPU

**Putusan: setuju dengan perbaikan.**

Yang disetujui:
- **frekuensi per *node* `sut` baru.** Penyebab selisih belum diketahui, dan instans dengan konfigurasi sama dapat berbeda
  kinerjanya (Leitner & Cito 2016);
- **L\*, λp, K, δ, dan b tetap.** Dengan begitu definisi perlakuan antarsesi sama, kecuali satu parameter yang konstruknya
  (kesetaraan pemicu) memang menuntut kalibrasi per *host*.

Perbaikannya:
1. **T_CPU diukur langsung di 1,1 × L\* = 39,6 req/s dengan cek pemicu langkah 5** (3 ulangan, ±20 menit). Usulan asli
   memakai *grid* C 0,9 / 1,0 / 1,1 × C lalu kurva.
   - Alasan: *grid* C tidak memuat titik 39,6, dan kurva sudah berbeda ±5% dari bacaan langsung di klaster yang sama
     (§2.2).
   - Cek pemicu juga menguji ulang R18 dan keempat `currentMetrics` sekaligus.
   - C_SLO tetap diukur ulang (R09) untuk dilaporkan, tetapi tidak dipakai menurunkan T_CPU.
2. **Batas rasio CPU (CPU jenuh / T_CPU) dan batas rasio laju (λp / L\*) dilaporkan per sesi**, dan kalimat H3 dibuat
   bersyarat (MF-1). Kalibrasi ulang dapat membalik tanda H3 pada *host* cepat; itu harus terlihat, tidak tersembunyi.
3. **Satu langkah margin** di 80–90 req/s dengan K = 50 ditambahkan ke ukur ulang yang sama (SR-1), karena titik runtuh
   dengan *shedding* ikut bergeser bersama CPU per permintaan.
4. **Kovariat CPU per permintaan pada λ0 per *run*** (SR-18), untuk melihat pergeseran di dalam sesi. Aturan eksklusi
   berbasis pergeseran **tidak** diusulkan (BELUM BERBASIS; dasarnya baru ada dari sebaran pilot). Pergeseran itu juga
   bukan cacat data menurut DQ.
5. **Aturan ditulis dan dibekukan di gerbang 5**, dan pilot menjadi penerapan pertamanya.

Unsur penilaian:
- **Alternatif yang ditolak:**
  - T_CPU tetap dari *ladder*: kesetaraan pemicu gagal pada *host* lain (§5.2);
  - memilih *node*: mempersempit generalisasi, dan kriteria cocok BELUM BERBASIS.
- **Kepekaan:** tinggi untuk H3, sedang untuk besar S2, nol untuk H1, rendah untuk H4a.
- **Dari mana:** "T_CPU = CPU H2p terukur pada 1,1 × L\* / 1,1 (rumus R17) di *node* `sut` sesi itu."
- **Klasifikasi:** bagian dari MF-1 (*must-fix* a). Frekuensi pengukuran mengubah aturan R09, jadi perlu keputusan pemilik
  bertanggal. **Mengubah lingkup:** tidak.

## 6 Daftar *must-fix*

| # | Saran | Hipotesis | Kriteria §23.1.1 | Penyelesaian (murah) | Bukti penutupan |
|---|---|---|---|---|---|
| **MF-1** | SR-8 (+ §5.4) | H3 (dan besar S2) | (a) perancu yang dapat membalik tafsir dan tidak tertulis di paket 23.5.4 | aturan T_CPU per *node* `sut` dari cek pemicu langsung; baris batas rasio CPU di paket; kalimat H3 bersyarat; HL per sesi | aturan tertulis di 23.11 (R09/R17) dan 23.5.4; cek pemicu di catatan gerbang tiap sesi |
| **MF-2** | SR-4 | H1c | (a) aturan putusan memetakan "didukung (kecil)" di lantai ke klaim mekanisme yang tidak diukur | pisahkan baris tabel kalimat RM1; perluas catatan lantai | tabel 23.6 diperbarui |
| **MF-3** | SR-12 | H4a | (a) kalimat simpulan dipilih dari "rasio jenuh terukur" yang tidak terdefinisi untuk data kampanye | definisi dari B1-hidup per blok penuh; baris "di kedua sisi 1" | tabel RM4 23.6 dan 23.8 diperbarui |
| **MF-4** | SR-6 | H2 (gerbang 1 c), H1a (d) | (c) protokol: gerbang 1–3 harus lolos sebelum pilot | tutup (c) dan (d) dengan bukti yang ada, atau deviasi bertanggal | catatan gerbang bertanggal |

Tidak ada temuan (b) (data tidak terpakai) dan tidak ada pelanggaran biaya atau privasi.

**Status 2026-10-31:** keempat *must-fix* sudah **diterapkan** dengan opsi yang direkomendasikan, atas keputusan pemilik
"Terapkan 4 must fix dulu".
- Teks dan pemetaan: Part 23 v0.5.5 §23.18.
- Keputusan, bukti, dan langkah operator: Part 24 D12 dan §24.17.
- Kode: `k2_topik_a.py` dan `k2_checks.py`; uji 76/76.
- MF-1 pertama kali dijalankan di pilot.
- MF-4 menutup butir (c) dan (d) di teks; centang gerbang 1 tetap keputusan pemilik.
- Saran lain (§7) dan usulan pengganti (§10) belum diputuskan.

## 7 Rekap klasifikasi semua saran

| Saran | Hipotesis | Klasifikasi | Mengubah lingkup? | Biaya klaster |
|---|---|---|---|---|
| SR-1 margin *grid* halus + B1-hidup per blok | H1a | perbaikan murah | tidak | ±8 menit (hari pilot) |
| SR-3 S14 rasio terima-mati | H1b, H1c | perbaikan murah | tidak | 0 |
| SR-4 baris "didukung (kecil)" H1c | H1c | ***must-fix* (a)** | tidak | 0 |
| SR-5 prediksi H1c | H1c | perbaikan murah | tidak | 0 |
| SR-6 gerbang 1 (c)(d) | H2, H1a | ***must-fix* (c)** | tidak | 0 |
| SR-7 besar efek H2, mekanisme *pod* tak pulih | H2 | perbaikan murah + batasan BAB 5 | tidak | 0 |
| SR-8 kalibrasi T_CPU per *node*, batas rasio | H3 (H2) | ***must-fix* (a)** | tidak (aturan R09 → deviasi bertanggal) | ±20 menit per sesi |
| SR-9 Δ_pemicu, Δ_eval | H3 | perbaikan murah | tidak (keluaran sekunder baru; pemilik menilai) | 0 |
| SR-10 SD BELUM BERBASIS untuk r = 1,5; b dari pilot | H3 | perbaikan murah | tidak (aturan b → deviasi bertanggal) | bergantung b |
| SR-11 S15 N_perlu = 2 | H3 | batasan BAB 5 + teks | tidak | 0 |
| SR-12 definisi rasio jenuh | H4a | ***must-fix* (a)** | tidak | 0 |
| SR-13 prediksi dan lintasan dilayani-hidup | H4a | perbaikan murah | tidak | 0 |
| SR-14 H4a deskriptif | H4a | opsi (tidak direkomendasikan) | **ya** | 0 |
| SR-15 H4b tetap | H4b | batasan BAB 5 | tidak | 0 |
| SR-16 kalimat gabungan | gabungan | perbaikan murah | tidak | 0 |
| SR-17 δ ±⅓ siklus | semua uji arah, H1b | perbaikan murah (koreksi fakta) | tidak (alternatifnya mengubah aturan δ) | 0 |
| SR-18 kovariat λ0, CPU *user*/*system* | lintas | perbaikan murah (implementasi) | tidak | 0 |
| SR-19 K = 50 dibekukan | lintas | batasan BAB 5 | tidak | 0 |
| SR-20 bahan S-L5 | lintas | perbaikan murah (protokol) | tidak | 0 |

SR-2 hanya penunjuk ke SR-17. Hitungannya: *must-fix* 4; perbaikan murah 12 (SR-1, 3, 5, 7, 9, 10, 13, 16, 17, 18, 20,
dan teks SR-11); batasan BAB 5 3 (SR-15, SR-19, dan bagian BAB 5 SR-11). SR-7 juga memuat batasan BAB 5. Opsi yang
mengubah lingkup: 1 (SR-14).

## 8 Yang dicek dan tidak bermasalah

- R03/R04 diterapkan sesuai aturan (D7). Margin gagal pada 94,5 dan 81 req/s, lolos pada 67,5; kedua transien memenuhi
  syarat R03 [F, `calibration.json`].
- λp2 gugur sesuai syarat R48 (λp < 1,8 × C) [F].
- δ = 0,0119 dan b_perlu = 36 dapat dihasilkan ulang dengan `k2_sim.power_at` (SD 0,024) [H, Lampiran A].
- Rasio jenuh 1,207 / 1,056 / 0,939 dapat dihasilkan ulang dari P = 41,82 dan L\* = 31,5 / 36 / 40,5 [H].
- Cek `received`: hitungan persis di bawah C pada kedua kondisi, dan diterima = selesai + ditolak (≤ 0,99%). Gerbang 1 (b)
  dan (f) dapat ditutup untuk EKS seperti usulan §24.14.8 [F].
- Cek 17: jalur Resource segar tiap ±15 s, sehingga R21 punya bukti terukur. *Event* `FailedGetResourceMetric` 2 belum
  dicek waktunya [BD, sudah dicatat Part 24].
- Cek pemicu: keempat `currentMetrics` terlapor di 41 dari 41 *poll* [F].
- Deret yang dibaca *adapter* untuk H2p dan laju diterima sama dengan deret yang diekspor transien (`k2_runner.py:531–545`,
  `prometheus-adapter-values.yaml:7–8`) [F]. Karena itu bacaan §2.2 sah sebagai pratinjau HPA.
- DQ: kegagalan setelah *onset* tetap keluaran. Tidak ada saran tinjauan ini yang menambah eksklusi.

## 9 Sumber

**Bahan internal:** Part 23 v0.5.4; Part 24 §24.5–§24.8, §24.14, §24.16; Part 08 §8.5–§8.11 (lewat §23.2); tinjauan
[v0.1](23-review-redteam-topik-a-v0.1.md) dan [v0.4](23-review-redteam-topik-a-v0.4.md); data dan kode di §1.

**Dokumentasi resmi (dibaca 2026-10-31):**
- Kubernetes, *Horizontal Pod Autoscaling*:
  <https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/>. Isi yang dipakai:
  - rumus ⌈replika × nilai / target⌉ dan toleransi 0,1;
  - metrik yang hilang dianggap 0% saat *scale-up* dan 100% saat *scale-down*;
  - CPU *pod* yang belum siap disisihkan (periode inisialisasi 5 menit, *initial-readiness-delay* 30 s);
  - *sync* 15 s; *scale-up* bawaan 100% atau 4 *pod* per 15 s; *scale-down* 300 s.

  [F] Dibaca lewat alat pengambil halaman. Kalimat persisnya belum dicocokkan karakter demi karakter dengan sumber
  `kubernetes/website`.
- Kubernetes, *Resource Management for Pods and Containers*:
  <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/>. *Limit* CPU ditegakkan *kernel* dengan
  *throttling*; kontainer tidak dihentikan karena memakai CPU berlebih [F].
- Kubernetes, `replica_calculator.go`:
  <https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/podautoscaler/replica_calculator.go>. Diverifikasi
  tinjauan v0.4; tidak dibaca ulang hari ini.
- Prometheus, *Querying basics*, bagian *Staleness*:
  <https://prometheus.io/docs/prometheus/latest/querying/basics/#staleness>. Deret yang tidak lagi dikembalikan *scrape*
  ditandai basi; *lookback* bawaan 5 menit [F]. Dipakai untuk membaca deret laju-mati setelah `up` = 0.
- Linux man-pages, `listen(2)`: <https://man7.org/linux/man-pages/man2/listen.2.html>. *Backlog* TCP adalah panjang antrean
  soket yang sudah tersambung dan menunggu `accept`; nilainya dibatasi `somaxconn` [F].

**Literatur dan praktik:**
- Yanacek, D. (2019). *Using load shedding to avoid overload*. Amazon Builders' Library.
  <https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/> (dialihkan ke `builder.aws.com`; dibaca
  2026-10-31) [F]. Isi yang dipakai:
  - penolakan tidak gratis, dan server dapat kehabisan sumber daya bahkan untuk menolak (SR-1);
  - kerja atas permintaan yang kliennya sudah *timeout* sia-sia dan memperparah kelebihan beban (SR-7);
  - interaksi *shedding* dengan penskalaan reaktif berbasis CPU, satu-satunya kutipan langsung di tinjauan ini: "If
    misconfigured, load shedding can disable reactive automatic scaling." Relevan untuk paket H3 (SR-8): batas rasio CPU
    di bawah *shedding* bergantung pada biaya CPU mekanisme *shedding*.
- Leitner, P., & Cito, J. (2016). *Patterns in the Chaos — a Study of Performance Variation and Predictability in Public
  IaaS Clouds*. arXiv:1411.2429v2. <https://arxiv.org/abs/1411.2429> [F: kinerja instans dengan konfigurasi sama dapat
  sangat berbeda, termasuk di EC2]. Versi jurnal ACM TOIT 16(3), DOI 10.1145/2885497 [BD: halaman penerbit tidak dapat
  dibuka].
- Huang, L., Magnusson, M., Bangalore Muralikrishna, A., Estyak, S., Isaacs, R., Aghayev, A., Zhu, T., & Charapko, A.
  (2022). *Metastable Failures in the Wild*. OSDI 22, 73–90. USENIX.
  <https://www.usenix.org/conference/osdi22/presentation/huang-lexiang> [F].
- Bronson, N., Aghayev, A., Charapko, A., & Zhu, T. (2021). *Metastable Failures in Distributed Systems*. HotOS '21.
  <https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf> [F: judul dan penulis; BD: definisi di
  badan makalah tidak dapat dibaca alat].
- Straesser, M., dkk. (2022). *Why Is It Not Solved Yet? Challenges for Production-Ready Autoscaling*. ICPE 2022 (DOI
  10.1145/3489525.3511680) [BD: tidak dapat dibuka hari ini; dikutip Part 23 dari Part 16]. Tidak dipakai sebagai dasar
  saran baru.
- Urgaonkar, B., & Shenoy, P. (2005). *Cataclysm: Policing Extreme Overloads in Internet Applications*. WWW 2005 [BD:
  halaman ACM dan situs penulis tidak dapat dibuka 2026-10-31]. Tidak dipakai sebagai dasar.
- Papadopoulos, A. V., dkk. *Methodological Principles for Reproducible Performance Evaluation in Cloud Computing*. IEEE
  TSE [BD: tidak dapat dibuka]. Tidak dipakai sebagai dasar.
- Little, J. D. C. (1961). A proof for the queuing formula L = λW. *Operations Research*, 9(3), 383–387 [literatur klasik,
  dikutip Part 23; tidak dicek ulang].
- Schuirmann (1987), Holm (1979), Cohen (1988): seperti Part 23 §23.14.

## 10 Usulan pengganti hipotesis yang lemah (tambahan 2026-10-31)

> **Permintaan pemilik:** "Sebagai red team, coba cari usulan pengganti hipotesis yang lemah itu, beserta bukti, alasan,
> dan referensi."
>
> **Status.** Semua usulan di bagian ini **mengubah lingkup**, karena hipotesis dan aturan putusannya berubah. Usulan ini
> hanya dapat diambil pemilik sebagai deviasi bertanggal sebelum gerbang 5, dan sebaiknya dibawa ke pembimbing bersama
> bahan S-L5 (SR-20).
>
> Yang **tidak** berubah: konfigurasi, sinyal, keluaran primer, dan *run*. Jumlah *run* justru berkurang (§10.2).

### 10.1 Prinsip pemilihan dan margin bersama m

**Prinsip.** Setiap pengganti harus memenuhi semua syarat berikut:
1. menjawab rumusan masalah yang sama (RM2, RM4) dengan data yang sama;
2. setiap ambang punya dasar mekanisme, bukan konvensi;
3. putusannya tidak ditentukan oleh tanda yang bergantung pada kalibrasi (§5.1–§5.2);
4. dapat gagal, yaitu ada hasil data yang membantahnya.

**Bukan HARKing [P].** Data *ladder* tidak memuat kontras CPU-hidup vs laju-hidup atau dilayani-hidup vs laju-hidup. Yang
terlihat hanya mekanismenya (kapan tiap sinyal melewati ambang di B1-hidup), bukan hasil uji. Mengganti rumusan sebelum
pilot dan sebelum gerbang 5 juga diizinkan protokol, asal dicatat bertanggal beserta alasannya.

**Margin bersama m = satu siklus HPA dalam satuan keluaran primer.**
- **Rumus:** m = f_B1-hidup × 15 s / 420 s.
  - f_B1-hidup = fraksi buruk B1-hidup, yaitu laju permintaan buruk per detik saat satu *pod* kurang kapasitas.
  - 15 s = periode *sync* HPA, juga interval evaluasi aturan perekaman.
  - 420 s = jendela keluaran primer.
- **Nilai:**
  - sekarang 0,947 × 15 / 420 = **0,0338** (transien 10-31, n = 1); K1 0,888 → 0,0317 [H];
  - usulan aturan: m dibekukan dari median fraksi buruk B1-hidup di pilot (2 *run*) sebelum gerbang 5.
- **Dasar:**
  - HPA hanya bertindak tiap 15 s (dok Kubernetes HPA) [F]. Selisih yang lebih kecil dari satu putaran adalah selisih fase
    *sync*, bukan perbedaan perilaku sinyal yang dapat dipakai operator [P];
  - Lakens (2017): batas kesetaraan ditetapkan di muka dari **efek terkecil yang penting** (*smallest effect size of
    interest*, SESOI) [F]. Satu siklus HPA adalah SESOI yang ditentukan mekanisme, bukan ditebak.
- **Alternatif:**
  - δ_min(1,5) = 0,0119 (⅓ siklus). Di bawah resolusi HPA, dan butuh b besar (§2.6);
  - ½ siklus (0,0169). Dasarnya sama, tetapi b' naik ke 19–30;
  - 2 siklus. Terlalu longgar; selisih dua putaran sudah terasa sebagai keterlambatan 30 s.
- **Kepekaan:** m dalam rentang 0,032–0,036 (K1 vs EKS). Perubahan sebesar itu hampir tidak menggeser peluang di §10.2 [P].
- **Dari mana:** "satu putaran HPA (15 s, dok Kubernetes) dikali fraksi buruk B1-hidup, dibagi jendela 420 s; fraksi buruk
  diukur di pilot."

### 10.2 H3 → **H3′ (kesetaraan jenis sinyal)**

**Rumusan.** "Dengan *shedding*, pada jalur dan titik pemicu tunak yang sama, HPA berbasis laju dan HPA berbasis CPU
menghasilkan fraksi buruk yang **setara secara praktis**: |S3| < m (satu siklus HPA)."

**Uji.**
- Uji kesetaraan dengan dua uji satu sisi (TOST, Schuirmann 1987). Kesetaraan disimpulkan bila interval HL eksak 95%
  (setara α 0,025 per sisi) berada di dalam (−m, m).
- Mesin ini sudah dipakai untuk H1b (R30, `k2_stats.hodges_lehmann`), jadi tidak ada kode statistik baru.
- RM2 tetap satu keluarga dengan satu uji. Minimum n = 6.

**Tingkat putusan** (bentuknya meniru bacaan H1b):

| Tingkat | Syarat | Kalimat simpulan |
|---|---|---|
| setara secara praktis | interval ⊂ (−m, m) | "Dengan *shedding*, pada beban satu langkah penskalaan, jenis sinyal (CPU vs laju) tidak mengubah fraksi buruk lebih dari satu siklus HPA." |
| laju unggul secara praktis | batas bawah > m | "Dengan *shedding*, laju mengungguli CPU lebih dari satu siklus HPA." (lebih kuat daripada "bermakna" H3 lama) |
| CPU unggul secara praktis | batas atas < −m | "Dengan *shedding*, CPU mengungguli laju lebih dari satu siklus HPA." |
| tidak dapat disimpulkan | selain itu | "Tidak dapat disimpulkan." HL, interval, dan Wilcoxon satu sisi dilaporkan deskriptif |
| tidak dapat diputuskan | n < 6 setelah DQ | seperti 23.6 |

**Jumlah blok.** b_H3′ = min(max(10, b′_perlu), b_max).
- b′_perlu = b terkecil dengan P(setara) ≥ 0,8 bila S3 = δ_min(1,5) = 0,0119, yaitu efek kecil yang diperkirakan model
  (§5.1). SD dari pilot (SR-10).
- Dengan proksi SD [H, `repl.py`]:

  | SD | b′_perlu |
  |---|---|
  | 0,024 | **13** |
  | 0,031 | 19 |
  | 0,037 | 26 |

  Pembanding H3 lama: 36 / 58 / > 80.

**Peluang hasil** (P(setara), interval HL 95%, m = 0,0338, 20.000 ulangan) [H, `h3eq.py`]:

| Skenario (dari §2.6) | b = 10 | b = 17 | b = 24 | b = 36 |
|---|---|---|---|---|
| S3 = 0, SD 0,024 | 0,94 | 1,00 | 1,00 | 1,00 |
| S3 = δ (0,0119), SD 0,024 | 0,71 | 0,93 | 0,99 | 1,00 |
| bimodal p = 0,25 (CPU telat 1 evaluasi di 25% *run*) | 0,78 | 0,96 | 0,99 | 1,00 |
| bimodal p = 0,5 | 0,41 | 0,66 | 0,82 | 0,95 |
| *host* cepat, CPU sedikit lebih dulu (−0,005) | 0,97 | 1,00 | 1,00 | 1,00 |
| S3 = 2δ (0,024) | 0,20 | 0,33 | 0,47 | 0,64 |
| S3 = m (efek sebesar satu siklus; seharusnya **tidak** setara) | 0,03 | 0,02 | 0,02 | 0,03 |
| S3 = 0, SD 0,037 | 0,46 | 0,85 | 0,97 | 1,00 |

**Alasan.**
- **Cocok dengan pertanyaan aslinya.** RM2 ditulis netral ("apakah jenis metrik **masih** memengaruhi responsivitas bila
  kedua sinyal dipicu pada beban yang sama dan dibaca lewat jalur yang sama?"). Arah "laju unggul" berasal dari K1, yang
  berbeda dalam jalur CPU (AKS ±61 s), target CPU (50%), dan N_perlu (3).
- **Tahan terhadap *host*.** Di semua skenario *host* yang masuk akal, efek yang diharapkan di bawah satu siklus. H3′
  mencapai putusan yang sama ("setara"), sedangkan H3 lama dapat berbalik antara "laju unggul" dan "tersingkir" (§2.6).
- **Tetap dapat gagal.** Bila efeknya ≥ satu siklus, H3′ tidak menyimpulkan "setara" (peluang salah 0,02–0,03 ≈ α). Bila
  efeknya sebesar K1 (0,063 ≈ 1,9 siklus), keluarannya "laju unggul secara praktis".
- **Lebih murah.** Pada b = 17, kampanye menjadi 10 × 8 + 7 × 2 + 3 = **97 *run*** (±34 jam klaster dengan *run* ulang 10%
  dan 5 sesi). Dengan H3 lama pada b = 36: 135 *run* (±47 jam). Selisihnya ±13 jam ≈ ±US$6,5 untuk *node* [H, c §23.9].

**Bukti.**
- Waktu lintas ambang di transien B1-hidup: selisih paling banyak satu evaluasi (§2.2) [F].
- Kind pada r = 1,8 dengan N_perlu 2: S3 −0,012 / −0,0045 (n = 1), keduanya di dalam ±m [F, indikatif].
- Simulasi di atas [H].

**Alternatif yang ditimbang dan ditolak.**
- **H3 lama + MF-1** (tanpa ganti rumusan). Sah, tetapi peluang hasil jelas 0,1–0,9 dan bergantung *host* (§2.6).
- **Non-inferioritas CPU** (hanya sisi "CPU tidak lebih buruk dari laju > m"). Dayanya hampir sama dengan H3′, karena batas
  bawah jarang mengikat. Pesan praktisnya ("CPU bawaan cukup") juga tidak berlaku, karena CPU-hidup memakai H2p lewat
  Prometheus dan *adapter*, bukan metrik Resource bawaan.
- **Waktu pemicu pertama sebagai keluaran primer.** Melanggar prinsip satu keluaran primer, dan nilainya terkuantisasi 15 s.
  Tetap dipakai sebagai keluaran mekanisme (SR-9).
- **Menaikkan λp atau *limit* CPU** supaya N_perlu ≥ 3. Mengubah konfigurasi, butuh *ladder* baru, dan memutus
  kesinambungan dengan K1.

**Yang tetap diperlukan.**
- MF-1 tetap berlaku, karena "titik pemicu tunak yang sama" tetap bagian rumusan. Kepekaan hasil terhadap kalibrasi turun
  dari "dapat membalik" menjadi "menggeser sedikit di dalam ±m".
- SR-9, SR-11, dan SR-17 tetap berlaku.

**Kepekaan:** rendah terhadap *host* dan T_CPU; sedang terhadap SD (b′ 13–26); tinggi terhadap m (dasarnya di §10.1).

**Dari mana:** "margin = satu siklus HPA (§10.1); b′ dari simulasi daya dengan SD pilot; uji TOST (Schuirmann 1987) lewat
interval HL yang sama dengan H1b."

**Rujukan:** Schuirmann (1987), lewat Lakens (2017); Lakens (2017); dok Kubernetes HPA (*sync* 15 s); ICH E9 (1998)
[judul dan tanggal F; isi §3.3.2 tentang margin kesetaraan BD].

**Klasifikasi:** perubahan hipotesis. **Mengubah lingkup: ya** (H3, aturan putusan RM2, aturan b). Konfigurasi, sinyal,
dan *run*: tidak (jumlah *run* turun). **Rekomendasi: dianjurkan.**

### 10.3 H4a → **H4a′ (efek minimum letak penghitung)**

**Rumusan.** "Dengan *shedding*, HPA laju selesai menghasilkan fraksi buruk lebih tinggi daripada HPA laju diterima
**sedikitnya satu siklus HPA** (S4a > m), karena penghitung sesudah titik *shedding* dibatasi plato satu *pod*."
- Syarat rasio jenuh < 1 dihapus sebagai syarat uji.
- Rasio jenuh per blok (dari B1-hidup, MF-3) tetap dihitung, tetapi dipakai untuk memilih kalimat penjelas, bukan untuk
  menentukan apakah klaim boleh ditulis.

**Uji.**
- Uji efek minimum: batas bawah interval HL eksak 95% > m. Ini setara dengan Wilcoxon satu sisi atas S4a − m pada 0,025.
- RM4 tetap satu keluarga dengan satu uji, di 10 blok penuh.

**Tingkat putusan dan kalimat:**

| Tingkat | Syarat | Kalimat simpulan |
|---|---|---|
| didukung | batas bawah > m | "Penghitung sesudah titik *shedding* memperlambat penskalaan sedikitnya satu siklus HPA pada ambang L\* = 0,8 × C (rasio jenuh r_j). Bila r_j < 1 di semua blok, laju selesai tidak memicu sama sekali." |
| tidak didukung | batas atas < m | "Pada ambang ini, letak penghitung terhadap titik *shedding* tidak memperlambat penskalaan lebih dari satu siklus HPA." |
| berlawanan | Wilcoxon satu sisi pada −S4a lolos | seperti 23.6 |
| tidak dapat disimpulkan | selain itu | — |
| tidak dapat diputuskan | n < 6 | seperti 23.6 |

**Peluang hasil** (b = 10) [H, `repl.py`]:

| Skenario | P(didukung) | Median HL |
|---|---|---|
| laju selesai terlambat 30–75 s (keadaan sekarang, §2.2: ±60 s) | 1,00 | 0,118 |
| 30% *run* tidak pernah memicu | 1,00 | 0,16–0,18 |
| 70% *run* tidak pernah memicu (rasio jenuh < 1) | 1,00 | 0,74–0,77 |
| laju selesai cepat, terlambat 5–20 s (rasio jenuh jelas > 1) | **0,00** | 0,028 |

**Alasan.**
- **Tidak ada syarat yang tak terdefinisi.** H4a lama menggantungkan klaimnya pada rasio jenuh < 1, padahal nilainya
  berada di kedua sisi 1 dan sumber pengukurannya tidak ditulis (MF-3).
- **Membedakan "terlambat bermakna" dari "terlambat sedikit".** H4a lama tidak dapat membedakan keduanya, karena
  keterlambatan beberapa detik pun cukup untuk "didukung". Batas m membuat H4a′ dapat gagal, yaitu bila plato jauh di
  atas ambang (5–20 s → P = 0).
- **Satu klaim untuk kedua rezim.** Kalimatnya berlaku untuk rasio < 1 maupun ≥ 1; rasio hanya menentukan penjelasnya.

**Bukti.**
- Transien B1-hidup: laju selesai lewat ambang ±60 s setelah laju diterima, dengan nilai jenuh hanya 0,7% di atas ambang
  (§2.2) [F].
- Plato P di dua klaster (§2.4) [F].
- Dok HPA: toleransi 0,1, ⌈N × rasio⌉ [F].

**Alternatif yang ditimbang.**
- **H4a lama + MF-3 dan SR-13.** Sah, tetapi klaim utamanya kemungkinan tidak dapat ditulis.
- **H4a deskriptif** (SR-14). Menghapus uji RM4.
- **L\* lain untuk laju selesai.** Mencampur ambang dengan letak penghitung, jadi konstruknya rusak.
- **H4a′ tanpa margin** (S4a > 0 saja). Hampir pasti didukung dan tidak dapat gagal.

**Kekurangan yang tetap ada.** Hasil H4a′ masih dapat diperkirakan dari aritmetika ambang (tinjauan v0.4 M-3), jadi
nilainya sebagai temuan baru rendah. Nilainya ada pada kuantifikasi: "berapa siklus terlambat, pada rasio jenuh berapa".

**Kepekaan:** tinggi terhadap m dan rasio jenuh (keduanya dilaporkan); nol terhadap konfigurasi.

**Dari mana:** "m = satu siklus HPA (§10.1); rasio jenuh dari B1-hidup di blok kampanye yang sama (MF-3)."

**Rujukan:**
- Lakens (2017), SESOI [F];
- uji efek minimum: Murphy & Myors (1999) dan Lakens, Scheel & Isager (2018) [BD: kedua halaman penerbit tidak dapat
  dibuka 2026-10-31; tidak dipakai sebagai dasar sampai dicek];
- dok Kubernetes HPA [F].

**Klasifikasi:** perubahan hipotesis. **Mengubah lingkup: ya** (H4a, syarat S13 menjadi kalimat penjelas). Konfigurasi,
sinyal, dan *run*: tidak. **Rekomendasi:** dianjurkan bila pemilik ingin RM4 tetap konfirmatori. Kalau tidak, pakai H4a
lama dengan MF-3 dan SR-13.

### 10.4 Klaim gabungan → **"penyamaan sinyal oleh *shedding*"**

**Rumusan.** "Tanpa *shedding*, HPA CPU lebih andal daripada HPA laju (H2 bermakna). Dengan *shedding*, keunggulan itu
hilang: kedua sinyal setara dalam satu siklus HPA (H3′ setara)."

**Cabang yang ditetapkan di muka:**

| H2 | H3′ | Kalimat |
|---|---|---|
| bermakna | setara | "*Shedding* menyamakan sinyal: keunggulan CPU tanpa *shedding* hilang dengan *shedding*." |
| bermakna | laju unggul secara praktis | "Urutan sinyal berbalik: tanpa *shedding* CPU lebih andal, dengan *shedding* laju lebih andal lebih dari satu siklus." (klaim asli, kini dengan ambang yang lebih kuat) |
| bermakna | CPU unggul secara praktis | "*Shedding* tidak menghapus keunggulan CPU." |
| bermakna | tidak dapat disimpulkan | "Tanpa *shedding* CPU lebih andal; dengan *shedding* perbedaannya tidak dapat disimpulkan." Tidak ada klaim gabungan |
| tidak bermakna | apa pun | Tidak ada klaim gabungan |

**Galat:** dua keluarga dibaca bersama, jadi ≤ 0,05 (Bonferroni atas keluarga). Ini sudah tertulis di 23.6.

**Peluang:** ≈ P(H2 bermakna) × P(H3′ setara). Dengan P(H2) tinggi [P] dan P(H3′) 0,66–1,00 pada b = 17–24 (§10.2),
hasilnya jauh di atas klaim lama.

**Alasan:**
- klaim lama hanya punya satu cabang yang dapat ditulis;
- rumusan baru memuat klaim lama sebagai salah satu cabang, jadi tidak ada yang hilang;
- rumusan baru menjawab RM1 dan RM2 bersama: *shedding* menentukan sinyal mana yang andal.

**Ditolak: uji interaksi** (S2 + S3, yaitu "keunggulan CPU mengecil dengan *shedding*" dalam satu uji). Uji ini
membandingkan CPU-mati dengan CPU-hidup, padahal jalurnya berbeda (Resource vs H2p) dan aturan *readiness*-nya berbeda.
§23.5.1 sengaja menghindari perbandingan itu.

**Klasifikasi:** perubahan klaim yang mengikuti H3′. **Mengubah lingkup: ya.**

### 10.5 Yang tidak diganti

- **H1a dan H2:** kuat, tidak diganti.
- **H1b dan H1c:** ujinya sah. Kelemahannya ada pada cakupan klaim, yang ditutup dengan SR-3 (S14) dan SR-4 (MF-2), bukan
  dengan mengganti hipotesis.
- **H4b:** tetap deskriptif (SR-15).

### 10.6 Rekap untuk keputusan pemilik

| Usulan | Menggantikan | Peluang hasil jelas [H] | Yang berubah | Biaya *run* | Rujukan utama | Rekomendasi |
|---|---|---|---|---|---|---|
| **H3′** kesetaraan, m = 1 siklus | H3 | 0,66–1,00 pada b 17–24, hampir tidak bergantung *host* | hipotesis, aturan putusan RM2, aturan b | turun (±97 vs ±135 *run*) | Schuirmann 1987; Lakens 2017; dok HPA | **dianjurkan** |
| **H4a′** efek minimum S4a > m | H4a | ±1,00 pada keadaan sekarang; 0 bila laju selesai cepat (dapat gagal) | hipotesis, S13 menjadi kalimat penjelas | sama | Lakens 2017; dok HPA; [BD] Murphy & Myors 1999 | dianjurkan bila RM4 tetap konfirmatori |
| **Penyamaan sinyal** | "urutan berbalik" | ≈ P(H2) × P(H3′) | klaim gabungan | sama | — | ikut H3′ |

**Langkah bila diambil:**
1. Keputusan pemilik bertanggal, ditulis sebagai deviasi di Part 23 sebelum gerbang 5.
2. Satu entri register baru untuk m (dasar §10.1). R27 (δ) tetap untuk H1a, H1b, H1c, dan H2.
3. Rumusan dibawa ke pembimbing (S-L5) bersama SR-20.
4. Perkakas `k2_analysis.py`: tingkat putusan H3′ dan H4a′ memakai `k2_stats.hodges_lehmann` yang sudah ada. Ini
   perbaikan implementasi, diuji di kind atau dengan data sintetis.

### 10.7 Sumber tambahan (dibaca 2026-10-31)

- Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. *Social
  Psychological and Personality Science*, 8(4), 355–362. <https://doi.org/10.1177/1948550617697177> (dibaca lewat PMC:
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/>) [F: TOST; batas kesetaraan dari efek terkecil yang penting dan
  ditetapkan di muka].
- Schuirmann, D. J. (1987). *Journal of Pharmacokinetics and Biopharmaceutics*, 15(6), 657–680 [atribusi TOST F lewat
  Lakens 2017; data bibliografi dari Part 23, halaman penerbit memerlukan *login*].
- ICH E9, *Statistical Principles for Clinical Trials* (CPMP/ICH/363/96, berlaku 1998-09-01).
  <https://www.ema.europa.eu/en/ich-e9-statistical-principles-clinical-trials-scientific-guideline> [F: judul dan tanggal;
  BD: isi §3.3.2 tentang margin kesetaraan, karena PDF tidak terbaca alat].
- Lakens, D., Scheel, A. M., & Isager, P. M. (2018). Equivalence testing for psychological research: A tutorial.
  *Advances in Methods and Practices in Psychological Science* [BD: halaman penerbit 403].
- Murphy, K. R., & Myors, B. (1999). Testing the hypothesis that treatments have negligible effects: Minimum-effect tests
  in the general linear model. *Journal of Applied Psychology*, 84(2), 234–248 [BD: halaman penerbit tidak memuat isi].
- Kubernetes, *Horizontal Pod Autoscaling* (§9) [F].

## 11 Hipotesis yang lebih kuat bila desain eksperimen boleh diubah (tambahan 2026-10-31)

> **Permintaan pemilik:** "Apakah ada usulan hipotesis lain yang lebih kuat, walaupun mengganti desain eksperimen? Cari,
> buktikan, beri alasan, dan referensinya."
>
> **Status.** Semua usulan di bagian ini mengubah lingkup **dan** desain (konfigurasi baru). Bila diambil, perlu:
> - deviasi bertanggal pemilik sebelum gerbang 5;
> - cek kind untuk konfigurasi baru (gerbang 3, sebagian dibuka ulang);
> - entri register baru;
> - persetujuan pembimbing (S-L5).
>
> Tidak ada yang diterapkan di Part 23.

### 11.1 Pelajaran struktural dari *ladder*: di mana efek besar dapat muncul

1. **HPA hanya dapat menambah replika sebesar batas rasio sinyal per *sync*:** replika baru = ⌈N × rasio⌉ (dok HPA). Jadi
   sinyal dengan batas rasio h butuh ±⌈log_h(N_perlu / N)⌉ keputusan [H].
2. ***Shedding* di dalam *pod* runtuh sendiri:** di 10-31 di antara 75 dan 100 req/s, dan di 10-30 di antara 105 dan 125
   req/s (buta pertama). Jadi batasnya ±1,7–2,5 × C.
   Menolak permintaan memakan CPU *pod* yang sama, sejalan dengan Yanacek (2019) [F]. Beban per *pod* dalam eksperimen yang
   aman karena itu ≤ ±1,7 × C.
3. **Batas rasio CPU ±1,4–1,5 (10-31) hampir menutupi seluruh jendela aman itu.** Dengan *shedding*, kontras apa pun
   antara dua sinyal yang sama-sama dapat memicu menghasilkan selisih **≤ 1 siklus HPA** pada beban yang dapat diuji. Hal
   ini sudah terlihat untuk H3 (§2.6) dan jalur metrik (H5, §11.4).
   - Kesimpulan [P]: hipotesis berarah RM2 secara struktural lemah di sistem ini. Bentuk yang kuat untuk RM2 adalah
     kesetaraan (H3′, §10.2).
4. **Efek besar hanya muncul pada *pergantian rezim*:** "runtuh vs pulih" atau "tidak pernah memicu vs memicu". Di situ
   fraksi buruk ±0,99 berhadapan dengan ±0,2, sehingga selisihnya puluhan siklus dan tidak peka kalibrasi.
   - Contoh yang sudah ada: H1a (S1a ≈ 0,8) dan H2.
   - Satu pergantian rezim yang belum diuji, padahal datanya sudah ada, adalah **ambang laju tanpa *shedding*** (§11.2).

### 11.2 Usulan utama: **H1d, ambang laju di bawah laju terima saat kewalahan**

**Rumusan.** "Tanpa *shedding*, HPA laju diterima yang metriknya dilayani di *thread* terpisah dapat menyelamatkan layanan
bila ambangnya di bawah laju yang masih diterima aplikasi saat kewalahan (L\* = 0,3 × C), tetapi tidak pada ambang efisien
(L\* = 0,8 × C)."
- Kontras: S1d = laju-mati-T(0,8 × C) − laju-mati-T(0,3 × C) > 0.
- Satu-satunya beda kedua konfigurasi adalah ambang L\*.

**Mekanisme dan prediksi kuantitatif [F/H]:**
- Tanpa *shedding*, penghitung diterima dengan *endpoint* terpisah membaca **A_mati = 25,4–26,5 req/s** per *pod* saat
  kewalahan, karena permintaan lain masih menunggu di antrean *accept* kernel. Datanya dari langkah 1b (`up` = 1; Ready = 0)
  dan kind F-T4 (21,8–23,5).
- Pada L\* = 0,8 × C, ambang efektif 1,1 × 36 = 39,6 > A_mati, sehingga HPA tidak pernah memicu (§2.3). Pada L\* = 0,3 × C,
  ambang efektif 1,1 × 13,5 = **14,85 < A_mati**, sehingga HPA memicu.
- Waktu pemicu: `rate[1m]` naik dari 9 ke ±26 dan melewati 14,85 ±20 s setelah *onset*, ditambah jeda jalur. Lalu ⌈26 /
  13,5⌉ = 2 *pod*, dan berikutnya ±4–5 *pod*.
- *Pod* pertama tetap runtuh selama kedatangannya > A_mati, karena *backlog* basi (pola *metastable failure*, Huang dkk.
  2022). *Pod* baru sehat pada beban 13–34 req/s < 55.
- Perkiraan fraksi buruk laju-mati-T(0,3 × C) ±0,2–0,25, laju-mati-T(0,8 × C) ±0,99, jadi **S1d ≈ 0,7** (±20 siklus HPA)
  [H].

**Mengapa kuat.**
- **Pergantian rezim yang besar.** Peluang uji lolos pada b = 10 dan langkah Holm pertama 0,0083 [H, `newhyp.py`,
  `h1dq.py`], bergantung pada q, yaitu proporsi *run* di mana laju-mati-T(0,3 × C) menyelamatkan:

  | q | 1,0 | 0,95 | 0,9 | 0,8 | 0,7 |
  |---|---|---|---|---|---|
  | b = 10 | 1,00 | 1,00 | 0,98 | 0,87 | 0,70 |
  | b = 7 (setelah 3 pasangan hilang) | 1,00 | 0,84 | 0,70 | 0,48 | 0,32 |

  q diperkirakan tinggi, karena *scrape* port terpisah bertahan di semua langkah 1b EKS [P].
- **Prediksi dari besaran terukur, dan dapat gagal.** Bila laju terima saat kewalahan di *host* kampanye ternyata < 14,85,
  atau *scrape* port terpisah gagal, H1d tidak didukung.
- **Menguji batas klaim utama RM1.** H1c sekarang hampir pasti "tidak terbukti" dan hanya berkata "letak *endpoint* tidak
  menolong pada ambang ini". H1d menjawab pertanyaan penguji "butanya karena *shedding*, cara menghitung, atau ambang?"
  dengan uji, bukan dengan syarat berlaku (S14). Kalimat RM1 menjadi: "*Shedding* adalah prasyarat sinyal laju **pada
  ambang efisien**; tanpa *shedding*, sinyal laju hanya berguna dengan ambang rendah di bawah laju terima saat kewalahan."
- **Memberi harga yang dapat diukur (RM3, judul pilihan 3 "Efisiensi *Resource*").** Ambang rendah menyelamatkan dengan
  replika berlebih: ⌈67,5 / 13,5⌉ = 5 *pod* vs N_perlu 2 saat beban puncak, dan ±2,7 × lebih banyak *pod* pada beban normal
  antara 13,5 dan 36 req/s per *pod* [H]. Ceritanya menjadi utuh: *shedding* memungkinkan ambang yang efisien.
- **Kesinambungan dengan K1.** 0,3 × C adalah ambang H3/K1. Di pilot K1, sinyal laju **selesai** pada ambang itu buta,
  karena turun ke 7,7–11,5 req/s < 16,5 (Part 08 §8.7). H1d memakai penghitung **diterima** dengan *endpoint* terpisah pada
  ambang yang sama, jadi perbedaan keduanya dapat dijelaskan dengan satu besaran (A_mati).

**Rincian desain.**
- **Konfigurasi baru: laju-mati-T-rendah.** Sama dengan laju-mati-T, kecuali L\* = 0,3 × C. Masuk 10 blok penuh (+10 *run*).
- **Aturan ambang** (ditulis di muka):
  - L\*_rendah = 0,3 × C_SLO, dengan syarat margin 1,1 × L\*_rendah ≤ A_mati / 1,25 (faktor 0,8 seperti margin λp R03).
  - A_mati diukur di hari pilot dengan langkah 1b tunggal (laju-mati-T, 75 req/s, 150 s; ±5 menit) di *node* `sut` yang
    dipakai.
  - Bila syarat gagal, L\*_rendah diturunkan ke 0,2 × C. Di bawah itu desain ditinjau ulang. Syarat 0,2 × C juga harus
    lolos uji DQ3 (tidak menskalakan pada λ0 = 0,2 × C, karena 0,67 < 1,1).
- **Dari mana:** "0,3 × C dari ambang K1; batas atasnya A_mati / (1,1 × 1,25) dari laju terima saat kewalahan yang terukur di
  langkah 1b (25,4 req/s → ≤ 18,5)."
- **Keluarga:**
  - H1d menggantikan H1c di Holm RM1, yaitu {H1, H1d, H2}. Strukturnya sama, n minimum tetap 7, galat RM1 ≤ 0,025.
  - H1c (laju-mati vs laju-mati-T pada 0,8 × C) menjadi bacaan deskriptif, karena hasilnya sudah dapat diperkirakan dari
    langkah 1b.
- **Bacaan tambahan, deskriptif:**
  - laju-mati-rendah (*endpoint* di jalur permintaan, 0,3 × C) di 3 blok (+3 *run*). Prediksinya: tidak memicu, karena
    *scrape* gagal sejak ≤ +24 s dengan nilai terakhir 13,4 < 14,85. Ini menunjukkan letak *endpoint* baru berpengaruh pada
    ambang rendah;
  - replika-detik laju-mati-T-rendah vs laju-hidup sebagai harga ambang rendah (RM3).
- **Implementasi** (±½ hari + kind):
  - konfigurasi di `k2lib.TOPIK_A` dengan faktor ambang;
  - `k2_runner` meneruskan L\* per konfigurasi ke templat (sekarang `L_STAR` = satu nilai layanan, `k2_runner.py:149`);
  - kontras di `k2_topik_a`;
  - cek kind satu blok.

**Risiko dan cara menangkapnya.**
- Laju terima saat kewalahan bergantung pada CPU per permintaan *host*, sama seperti T_CPU. Karena itu A_mati diukur di
  *node* yang dipakai, dan syarat margin ditulis di muka.
- *Scrape* port terpisah bertahan di semua langkah 1b EKS (`up` minimum 1). Di kind, 3 dari 168 sampel gagal.
- Prometheus memakai penemuan `role: pod` (`prometheus-values.yaml:120–123`), jadi *pod* NotReady tetap ter-*scrape*
  [F].
- Metrik Pods HPA tidak memakai aturan *readiness* CPU (R43, dok HPA) [F].

**Klasifikasi:** perubahan hipotesis dan konfigurasi. **Mengubah lingkup: ya.** **Rekomendasi: dianjurkan**; ini usulan
terkuat di bagian ini.

### 11.3 Paket desain B (yang dianjurkan bila desain boleh diubah)

| RM | Hipotesis | Sumber | Peluang hasil jelas [H] |
|---|---|---|---|
| RM1 | H1a (tetap), H1b (tetap), **H1d** (baru, menggantikan H1c di Holm), H2 (tetap) | §11.2 | H1 ≈ 1; H1d 0,98–1,00 bila q ≥ 0,9 (0,87 pada q = 0,8); H2 tinggi |
| RM2 | **H3′** kesetaraan jenis sinyal, margin satu siklus HPA | §10.2 | 0,66–1,00 pada b 17–24 |
| RM3 | deskriptif + harga ambang rendah (replika-detik) | §11.2 | — |
| RM4 | H4a′ (efek minimum), atau deskriptif | §10.3 | ±1 / — |

- **Konfigurasi (9 di blok penuh):** B1-mati, CPU-mati, laju-mati, laju-mati-T, **laju-mati-T-rendah**, B1-hidup, CPU-hidup,
  laju-hidup, dilayani-hidup. Ditambah laju-mati-rendah (deskriptif) dan dilayani-mati (deskriptif), masing-masing di 3 blok.
- **Jumlah *run* (b′ = 17):** 10 × 9 + 7 × 2 + 3 + 3 = **110 *run***, ±40 jam klaster (110 × 18,5 menit = 33,9 jam, ditambah
  *run* ulang 10%, 5 sesi, dan MF-1 ±1,7 jam) [H]. Rencana sekarang (H3 berarah, b = 36) 135 *run*, ±47 jam.
- **Biaya tambahan sebelum kampanye:**
  - kode ±½ hari;
  - cek kind satu blok ±2,5 jam laptop;
  - langkah A_mati di hari pilot ±5 menit klaster;
  - revisi Part 23 menjadi v0.6.
- **Kalimat utama yang dapat ditulis bila semuanya didukung:** "*Shedding* menentukan sinyal mana yang andal. Tanpa
  *shedding*, sinyal laju yang dihitung aplikasi hanya berguna dengan ambang rendah yang boros replika, sedangkan CPU tetap
  terbaca. Dengan *shedding*, ambang efisien dapat dipakai, dan jenis sinyal (laju atau CPU) tidak lagi membedakan
  responsivitas lebih dari satu siklus HPA."

### 11.4 Kandidat yang dinilai dan **tidak** dianjurkan sebagai konfirmatori

| Kandidat | Perubahan | Efek yang diharapkan | Peluang hasil jelas [H] | Alasan ditolak |
|---|---|---|---|---|
| **H5 jalur metrik:** CPU lewat Resource (*metrics-server*) vs CPU lewat Prometheus (H2p), dengan *shedding* | +1 konfigurasi (CPU-hidup-R) | jalur Resource lebih cepat ±15 s di 2 dari 3 tepi cek 17 (jeda setengah 22,8 vs 37,8–38,2 s) [F], jadi 0,5–0,7 siklus | lolos Holm 0,0125: 0,20–0,92 pada b = 10–17, bergantung p dan SD | ≤ 1 siklus, masalahnya sama dengan H3. Pesan praktisnya menarik ("*pipeline* metrik kustom menambah ±1 siklus"), jadi **cukup sebagai bacaan deskriptif** (3 blok) |
| **H4a″:** L\* = C untuk laju diterima dan laju selesai, supaya rasio jenuh < 1 di kedua klaster (0,84 / 0,89) | +2 konfigurasi | S4a ≈ 0,79 (pergantian rezim) | ≈ 1 | kuat secara statistik, tetapi hanya mengonfirmasi aritmetika ambang (tinjauan v0.4 M-3) dengan ambang yang tidak dipakai praktisi |
| **Menaikkan beban** supaya N_perlu ≥ 3 | λp > ±1,8 × C | penskalaan bertahap membedakan batas rasio CPU (≤ 1,6) dari laju | — | margin *shedding* gagal di atas 67,5 req/s (§2.5); tidak dapat diuji dengan *shedding* di dalam *pod* |
| **Menaikkan *limit* CPU** (mis. 1000m) atau ***shedding* di *gateway*** | desain besar | plato dan titik runtuh naik; penskalaan bertahap dapat diuji | belum dapat dihitung | *ladder* baru, memutus kesinambungan K1, dan mengubah syarat S3/S4; **saran penelitian lanjutan** |
| **K′ = ⌈P × SLO⌉** (Hukum Little dengan plato terukur) menggantikan K = ⌈C × SLO⌉ | parameter kondisi hidup + putaran *ladder* K′ (±1 jam) | cek K′ 10-30 pada 105 req/s: fraksi lambat 0,10 vs 0,354, *goodput* 48,5–48,9 vs 42,8 [F, §24.14.4] | — | bukan hipotesis baru. Ini memperbaiki makna "*shedding* melindungi" (fraksi buruk satu *pod* ±0,95 → ±0,64 pada langkah 105 req/s 10-30) [H], tetapi mengubah plato, harga siklus, dan rasio jenuh, sehingga perlu *ladder* ulang. **Opsional**, keputusan pemilik |

### 11.5 Ringkasan rekomendasi

1. **Ambil H1d** (§11.2). Ini satu-satunya usulan yang sekaligus berefek besar, dapat gagal, menguji batas klaim utama, dan
   memberi harga efisiensi. Biayanya ±13 *run* dan ±½ hari kode.
2. **Ambil H3′** (§10.2) untuk RM2. Di sistem ini kontras berarah antarsinyal secara struktural ≤ 1 siklus, jadi kesetaraan
   adalah bentuk RM2 yang kuat.
3. **RM4:** H4a′ (§10.3) bila tetap konfirmatori; kalau tidak, deskriptif.
4. **Bacaan deskriptif murah:** H5 jalur metrik (3 blok) dan laju-mati-rendah (3 blok).
5. **Opsional:** K′ (Little), bila pemilik ingin "*shedding* melindungi pengguna" benar secara angka. Harganya *ladder* ulang.

### 11.6 Sumber tambahan

- Kubernetes, *Horizontal Pod Autoscaling* (rumus ⌈N × rasio⌉, toleransi 0,1, aturan *readiness* hanya untuk CPU) [F, §9].
- Yanacek (2019), Amazon Builders' Library: penolakan memakan sumber daya, dan server dapat terlalu sibuk bahkan untuk
  menolak [F, §9].
- Huang dkk. (2022), *Metastable Failures in the Wild*, OSDI 22: kegagalan yang bertahan setelah pemicunya hilang [F, §9].
- Linux `listen(2)`: antrean *accept* [F, §9].
- `infrastructure/k2/helm/prometheus-values.yaml:120–123` (`role: pod`) [F]; `scripts/k2/k2_runner.py:149` (`L_STAR` satu
  nilai per layanan) [F].
- Data: langkah 1b (Part 24 §24.14.4), kind F-T4 dan §24.7, transien 10-31 (§2.1–§2.3), cek 17 (`fresh-check-ship.json`),
  cek K′ (§24.14.4), pilot K1 (Part 08 §8.7 lewat Part 23 §23.2).

## Lampiran A — Hitungan dan simulasi (*scratchpad* sesi, tidak di repositori)

| Skrip | Isi | Keluaran yang dipakai |
|---|---|---|
| `tr.py` | membaca ekspor transien 10-31 relatif terhadap *onset* (`k2_raw.load`); rerata plato +70…+420 s | §2.1 (laju selesai 40,19; CPU H2p 0,465; cAdvisor 0,435; *throttling* 0,995; B1-mati: diterima ≤ 13,4, selesai ≤ 12,5, `up` = 0 sejak ≤ +24 s) |
| `cross.py` | titik evaluasi aturan pertama di atas ambang, untuk beberapa T_CPU dan L\* | §2.2 (laju diterima +45,9 s; H2p +60,9 s pada T 304m, +45,9 s pada T ≤ 299m; laju selesai +105,9 s) |
| `h3sim.py` | tingkat putusan H3 (Wilcoxon eksak satu sisi, HL dengan interval 95%, δ_min(1,5)) untuk skenario normal dan bimodal; MDE | §2.6 |
| `bperlu.py` | b_perlu (daya ≥ 0,8 untuk uji lolos, `k2_sim.power_at`) untuk beberapa efek dan SD | 36 / 58 / > 80; δ ½ siklus → 19; satu siklus → 7 |
| `h3eq.py` | H3′: peluang interval HL 95% di dalam ±m (m = 0,0338) untuk skenario normal, bimodal, dan *host* cepat | §10.2 |
| `repl.py` | H3′: b terkecil dengan P(setara) ≥ 0,8; H4a′: peluang batas bawah HL 95% > m untuk campuran "terlambat" dan "tidak pernah" | §10.2, §10.3 |
| `newhyp.py` | H5 (jalur Resource vs H2p, unggul 1 siklus dengan peluang p) dan H1d (ambang 0,3 × C menyelamatkan dengan peluang q) pada α langkah Holm | §11.2, §11.4 |
| `h1dq.py` | H1d pada q = 0,95 / 0,9 / 0,8, b = 7 dan 10, α 0,0083 | §11.2 |

Semua memakai `k2_sim.py`, `k2_stats.py`, dan `k2_raw.py` tanpa perubahan, dengan Python `tools/python312` dan *seed*
20261031.

**Model linear waktu lintas (§2.2, §5.1)** [H]:
- laju diterima naik (67,5 − 9) / 60 ≈ 0,975 req/s per s, jadi lintas 39,6 ±31 s setelah *onset* (ditambah jeda jalur
  yang sama untuk kedua sinyal);
- CPU naik (0,465 − 0,06) / 60 ≈ 0,0068 *core*/s, jadi lintas 1,1 × T_CPU pada ±41 s (T 304m), ±38 s (T 288m), atau ±30 s
  (T 232m, *host* seperti 10-30);
- model ini kasar. Transien §2.2 menunjukkan CPU sudah 0,330 pada evaluasi +45,9 s, lebih cepat dari model, karena CPU
  langsung menempel di *limit* saat beban naik.
