# Tinjauan *red team* independen atas desain topik A (Part 23 v0.4)

> **Tanggal:** 2026-10-26. **Objek:** [23-topik-a-shedding-sinyal-v0.md](23-topik-a-shedding-sinyal-v0.md) v0.4, §23.0–§23.14.
> **Atas permintaan pemilik**, sebagai bahan menimbang K2 vs topik A. **Ini bukan gerbang 6**: rencana belum dibekukan dan
> belum ada data pilot.
>
> **Tindak lanjut (2026-10-27):** pemilik memutuskan "Perbaiki semua temuan … dengan opsi yang direkomendasikan tinjauan
> (termasuk hapus konkurensi dan persempit RM4)". Semua temuan ditindaklanjuti di Part 23 v0.5; pemetaan per temuan ada di
> Part 23 §23.17. Yang masih terbuka: persetujuan pembimbing dan implementasi kode/kind (Part 23 §23.12). Teks tinjauan di
> bawah tidak diubah.
>
> **Cara kerja agar tidak bias.**
> - **Fase 1 (§0–§7)** dikerjakan tanpa membaca tinjauan lama (`*review-redteam*`), §23.15–§23.16, bagian "*Literature
>   check of topics A and B (2026-10-26)*" di Part 16, dan catatan serah-terima sesi tentang tinjauan topik A atau K2.
>   Alasan yang ditulis desain diperlakukan sebagai klaim. Klaim diperiksa ke data K1, kode, dan dokumentasi resmi.
> - **Fase 2 (§8)** ditulis setelah fase 1 selesai: temuan dipetakan ke tinjauan v0.1, ke §23.16, dan ke Part 16. Teks
>   fase 1 tidak diubah setelah pembacaan itu.
>
> **Batasan.** Hanya membaca: Part 19/21/22/23, kode, data, dan memori tidak diubah. Tidak ada perintah *cloud*, tidak ada
> biaya, tidak ada *commit*. Simulasi hanya di *scratchpad* sesi (Lampiran A). Item privat (jenis akun, kredit, angka
> anggaran, nama pembimbing) tidak ditulis; rujukannya "catatan privat pemilik".
>
> **Label** sama dengan Part 23: [F] fakta dari berkas, data, atau dokumentasi; [H] hitungan; [P] pendapat; [BD] belum
> diverifikasi.

## 0 Ringkasan

**Putusan umum.** Inti desain kuat dan dapat dibela: pembalikan urutan sinyal yang terlihat di pilot K1 diubah menjadi
kontras terkontrol di dalam satu kondisi *shedding*, dengan B1 sebagai kontrol di setiap blok. Semua angka K1 yang
dirujuk dan semua tabel daya §23.7 dapat dihasilkan ulang. Tiga masalah membuat klaim utama belum dapat dibuat dengan
*confidence* tinggi:
- penjelasan saingan RM1 (letak *endpoint* metrik) lebih kuat dari yang ditulis, tetapi hanya diuji secara deskriptif;
- aturan putusan H1 dan dasar δ tidak cocok dengan data K1;
- RM4 sebagian besar sudah ditentukan aritmetika ambang.

Ketiganya murah diperbaiki, dan sebagian harus diputuskan sebelum *ladder*.

**Skor** (0–10; dimensi "Kecocokan dengan proposal" **sengaja dikeluarkan**, keputusan pemilik 2026-10-26; rincian §5):

| Dimensi | Skor |
|---|---|
| Validitas konstruk | 6,0 |
| Ketepatan statistik | 6,5 |
| Kesiapan menuju *ladder* | 5,0 |
| Kelayakan S1 (beban, waktu, biaya) | 7,0 |
| Dapat dijelaskan dan dibela | 5,5 |
| Kepatuhan register | 6,0 |
| **Keseluruhan** (rata-rata tanpa bobot) | **6,0** |

**Tiga temuan terpenting.**
1. **K-1 (Kritis): penjelasan saingan utama RM1 hanya diuji deskriptif.** `/metrics`, `/health`, `/ready`, dan
   dependensi tiap permintaan beban adalah fungsi *sync*. Semuanya antre di *threadpool* anyio (40 token) dan di *event
   loop* yang sama. *Scrape* dihitung gagal setelah 10 s. Parameter ini tidak tercatat. Varian laju-mati-T, yang menguji
   penjelasan ini, hanya 3 *run* tanpa aturan putusan. Padahal hasilnya menentukan apakah klaim "*shedding* adalah
   prasyarat" berlaku umum atau hanya untuk arsitektur metrik ini.
2. **M-1 + M-2 (Mayor): aturan putusan H1 dan dasar δ tidak cocok dengan data.**
   - H1b "laju masih membantu", termasuk interval yang seluruhnya di atas δ, tetap dibaca "H1 didukung sebagian".
   - H1b berada di luar keluarga Holm RM1, jadi galat keluarga RM1 ≤ 0,05, bukan 0,025 seperti ditulis.
   - δ disebut "satu siklus HPA". Pada data K1, satu siklus HPA bernilai 0,032–0,036 fraksi buruk, bukan 0,0187, karena
     permintaan yang diterima pun melanggar SLO.
3. **M-3 (Mayor): H4a hampir ditentukan rasio P / (1,1 × L\*), dan H4b mengulang informasi H1b.**
   - Pada data K1 rasio itu 0,96 / 0,98 / 1,01 pada 105 / 80 / 60 req/s: pada 60 req/s HPA sudah menskalakan, pada 105
     req/s marginnya ±4%.
   - K1 sendiri menunjukkan HPA laju dilayani dengan *shedding* bekerja baik pada ambang 0,3 × C (fraksi buruk 0,096,
     terbaik di kampanye). Jadi kalimat "sinyal laju harus dihitung sebelum titik *shedding*" melampaui yang diuji.

**BELUM BERBASIS:** 5 dari 53 entri register (R04, R33, R49, R51 yang sudah diakui, ditambah **R32** yang dasarnya
melingkar), ditambah 1 parameter yang belum tercatat (versi dependensi *image*). Total 6. Selain itu ada 9 entri dengan
label, dasar, atau kepekaan yang keliru, dan 9 parameter yang belum tercatat (§4).

**Harus selesai sebelum *ladder*** (selain butir 23.12 desain sendiri):
1. Catat *threadpool* 40, `/metrics` *sync*, dan `scrape_timeout` 10 s di register. Tambahkan cek laju-mati-T di kind dan
   satu langkah laju-mati-T di *ladder* putaran 1 (K-1 b–c).
2. Pilih **aturan** δ sebelum angka *ladder* diketahui: konvensi K2 yang dilabeli jujur, atau δ dari laju buruk B1 yang
   diukur (M-2).
3. Tulis H4a bersyarat rasio jenuh **sebelum** rasio itu diukur (M-3 a).
4. Kunci versi dependensi *image*, dengan satu *build* untuk kind dan GKE (M-4).
5. Tambah langkah 2,5 × C₁ di putaran 2 dan aturan margin untuk λp (m-7).
6. Cek kuota untuk opsi `sut` yang lebih besar (m-11; rincian di catatan privat pemilik).

## 1 Yang diperiksa

| Sumber | Yang dicek | Hasil |
|---|---|---|
| `experiment-results-pilot-openloop/analysis/cache` + `k6-output.log` | fraksi buruk SLO 1.000 ms di [120, 540) per *run* (skrip sendiri, aturan sama dengan `k2_sim.py`) | *shipping*: B1 0,9960 / 0,9960; H2 0,2496 / 0,3375; H3 0,9969 / 0,9960 = §23.2 [F] |
| `experiment-results-openloop/analysis/cache` lewat `k2_sim.py k1-proxy` | sel K1, SD proksi | B1 *spike* 0,888 (0,864–0,949); H2 0,159; H3 0,096; SD H2−H3 berpasangan 0,0238, tak berpasangan 0,0312 = §23.2, §23.7 [F] |
| sama, skrip sendiri | komposisi B1 dan *goodput* | gagal 0,580–0,601, lambat 0,284–0,348, *goodput* t 190–540 s 41,5–43,7 req/s; H2 *error* median 10,64%; H3 5,19% = §23.2 [F] |
| `experiment-results-openloop/analysis/ladder.json` | *ladder* v2 *shipping* (K = 48) | *goodput* 44,43 / 43,34 / 42,36 pada 60 / 80 / 105; *shed* 59,66%; 0 *timeout*; runtuh pada 140 (0 req/s, 97,73% *timeout*); CPU 500m pada 60–140 = §23.2 [F] |
| `experiment-results-openloop/pilot-config.env`, `experiment-results-pilot-openloop/pilot-config.env` | asal K, λ0, λp, SLO K1 | K = ⌈C × p99(C)⌉ = 48; λp 105 dari "75% plafon B2", konflik dengan ≥ 2,5 × C; SLO K1 1.200 ms (desain memakai 1.000 ms dan menghitung ulang) [F] |
| Part 08 §8.5, §8.7, §8.9–§8.11; Part 13 §13.3, §13.6.3–§13.6.6 | kutipan dan angka | cocok; Part 08 §8.9 menolak penghitung kedatangan K1 karena "*still not scrapeable from a collapsed pod*" [F] |
| `backend/services/shipping-rate-service/` | *middleware*, *handler*, *probe*, `Dockerfile`, `requirements.txt` | lihat K-1, M-4, m-9, m-10 |
| `scripts/k2/` (`k2_runner.py`, `k2_stats.py`, `k2_sim.py`, `k2_dq.py:181–205`, `k2_analysis.py:779–783`), `infrastructure/k2/` | langkah *run*, statistik, aturan perekaman, *adapter*, templat | rujukan baris desain benar; aturan `k2:http_requests_served:rate1m` sudah ada di grup `k2-diagnostics` [F] |
| `experiment-results-k2-kind/runs/*/metadata.json` | umur *pod* saat *onset* | 231–245 s dengan `STABILIZE_WAIT` 90 s; 261–275 s dengan 120 s, dari pembuatan *Job* k6 + 120 s; *start* k6 menambah beberapa detik [H] |
| Dokumentasi resmi (dibaca 2026-10-26) | §4 kolom "dasar yang ditemukan"; §7 | ringkasan di §7 |
| Simulasi (Lampiran A) | §23.7 | semua tabel dihasilkan ulang dalam ±0,01 |
| Pencarian web/arXiv (2026-10-26) | orisinalitas | §2.8 |

## 2 Jawaban pertanyaan 1: kelayakan dan keabsahan

### 2.1 Apakah rancangan menjawab tiap hipotesis dengan *confidence* tinggi?

| Hipotesis | Daya / presisi [H] | Keabsahan | *Confidence* |
|---|---|---|---|
| H1a | lolos ≈ 1,00 (S1a ≈ 0,79) | arah sudah pasti; tidak ada perancu yang berarti | **tinggi**, tetapi sumbangannya kecil (desain mengakuinya) |
| H1b | P(setara) 0,91 pada SD 0,014; P("membantu") 0,78 pada S = 0,10 | atribusi ke *shedding* terancam penjelasan saingan *endpoint* metrik (K-1); aturan putusan H1 keliru (M-1) | **sedang–rendah** untuk klaim "prasyarat" |
| H2 | 0,94 pada S2 = 0,19 (SD 0,15); 0,45 pada 0,10 | paket jujur (jalur platform + aturan *readiness* + jenis sinyal); bergantung H1b; ambang "bermakna" tidak berarti "satu siklus" (M-2) | **sedang** |
| H3 | b_H3 = 17: lolos 0,82 pada δ; δ tersingkir 0,80 pada S = 0 | paket jujur (batas CPU di *limit*, visibilitas *pod* baru, g(N)); peka SD (0,61 pada SD 0,031) | **sedang–tinggi** pada SD proksi |
| H4a | lolos ≈ 1 bila rasio jenuh < 1 | hasil hampir ditentukan rasio P / (1,1 × L\*); kalimat simpulan terlalu umum (M-3) | arah **tinggi**, keabsahan klaim **rendah** |
| H4b | sama dengan H2 | dilayani-mati hampir pasti ≈ B1-mati, jadi S4b ≈ S1b; informasinya rangkap dengan H1b (M-3) | **sedang**, nilai tambah kecil |

### 2.2 Apakah tiap kontras hanya mengubah satu hal, atau paketnya ditulis jujur?

- **Kontras di dalam satu kondisi *shedding*** (H1a, H1b, H2, H3, H4a, H4b) adalah keputusan rancangan yang tepat. Efek
  perlindungan langsung *shedding* (0,996 → 0,888) tidak masuk uji mana pun. Tidak ada uji yang membandingkan mati dengan
  hidup secara langsung.
- **H1a dan H1b** hanya mengubah "*autoscaler* ada/tidak". Namun arti "mati" memuat dua hal yang tidak ditulis sebagai
  bagian paket:
  - (a) *readiness* sebagai *shedding* kasar. Ini sudah ditulis (gerbang 1 e).
  - (b) **letak dan cara *endpoint* metrik dilayani.** `/metrics` *sync* di *threadpool* bersama, di *event loop* yang
    sama, dengan `scrape_timeout` 10 s. Ini **belum** ditulis (K-1).
- **H2** adalah paket "CPU sebagaimana dibaca HPA dari platform vs laju yang dihitung aplikasi", dan 23.5.4 menulisnya
  jujur. Yang kurang adalah sisi laju: kebutaannya bergantung pada *threadpool*, *timeout scrape*, dan *staleness*
  Prometheus. Sisi itu tidak ada di tabel paket.
- **H3** menyamakan jalur, jendela, tipe, dan titik pemicu tunak. Paketnya ditulis: visibilitas *pod* baru, g(N), dan CPU
  yang mentok di *limit*. Ada satu catatan: titik pemicu hanya sama **dalam keadaan tunak**. Pada transien, `rate[1m]` CPU
  mencapai 1,1 × T_CPU lebih lambat daripada `rate[1m]` laju, karena CPU mentok di 500m (rasio ≤ 1,75) sedangkan laju
  naik ke ±2,6 × L\*.
  - Hitungan kasar pada angka K1 [H]: CPU 54m → 500m menuntut ±59% jendela 1 menit di atas *onset* (±35 s); laju 10 → 105
    req/s menuntut ±36% (±22 s).
  - Ini bagian sah dari "jenis sinyal", tetapi sebaiknya ditulis sebagai mekanisme yang diduga, bukan "pemicu setara".
- **H4** disebut hanya mengubah letak penghitung. Ada dua hal lain yang ikut berubah:
  - penghitung dilayani juga menghitung penyelesaian permintaan yang sudah ditinggalkan klien (*timeout* k6 5 s) dan
    respons 5xx dari *carrier* (m-9);
  - pada N = 1, keluarannya ditentukan aritmetika rasio P / L\* (M-3).

### 2.3 Perancu yang belum tertutup

| Perancu | Status di desain | Penilaian tinjauan |
|---|---|---|
| Penghitung diterima vs dilayani | definisi jelas; cek kind 23.12 butir 4 | konstruk sah. Dua celah: penghitung dilayani = penyelesaian, termasuk yang sudah ditinggalkan klien dan 5xx (m-9); penghitung diterima berbasis *path*, jadi ikut menghitung `/`, `/docs`, dan penolakan 403 *gateway* (m-10; tidak berbahaya untuk k6) |
| Jalur CPU berbeda per kondisi | tidak ada uji lintas kondisi; bacaan deskriptif "efek *shedding* pada HPA CPU" dengan catatan | benar. Bacaan deskriptif itu sebaiknya dihapus, karena perbedaannya tidak dapat dipisahkan dari jalur dan aturan *readiness* |
| Aturan *readiness* HPA | dok + kind + gerbang 1 c | **diverifikasi ke kode** `replica_calculator.go`. `GetRawResourceReplicas` meneruskan nama *resource* (`cpu`), sehingga logika *readiness* berlaku untuk Resource `AverageValue`. Metrik Pods dipanggil dengan nama kosong, jadi tanpa logika *readiness* [F]. *Pod* pertama aman karena R39: NotReady paling cepat ±75 s setelah *onset*, jadi umur ±340 s > 300 s. Mekanisme yang sebenarnya menentukan adalah *pod* baru CPU-mati, yang selalu berada dalam periode inisialisasi selama jendela beban (m-8) |
| Efek berurutan | *lag*-1 dan kovariat "konfigurasi sebelumnya" (eksploratori) | risiko rendah: *pod* baru setiap *run*, `RESET_WAIT` 120 s, *carrier-mock* tanpa status, *grace period* 30 s memutus kerja basi. Cukup sebagai eksploratori |
| Blok 8–9 konfigurasi | urutan acak, *lag*-1 | jarak pasangan ≤ ±2,8 jam. Proksi SD K1 berasal dari pasangan per *rep* di blok *rep* ±12 jam (36 *run* × ±20 menit), jadi proksi itu kemungkinan konservatif [P]. Blok H3 bercampur (10 blok penuh + 7 blok dua konfigurasi) dan perlu dilaporkan per jenis blok (m-15) |
| Titik runtuh yang bergeser di GKE | syarat R03 + aturan R04 | syarat benar, tetapi λp = 2,1 × C adalah langkah K1 terakhir yang tidak runtuh **dengan** *shedding* (runtuh di antara 105 dan 140 req/s). Tidak ada aturan margin, dan *grid* putaran 2 melompat dari 2,1 ke 3 × C₁ (m-7) |
| **Arsitektur *endpoint* metrik** (tidak disebut sebagai perancu) | varian laju-mati-T, 3 *run*, deskriptif | **perancu utama RM1** (K-1) |
| **Versi dependensi *runtime*** (tidak disebut) | — | `uvloop`/`httptools` menentukan batas *accept*/*parse* yang membuat *pod* runtuh pada 2,1–2,8 × C (Part 08 §8.11); versinya tidak dikunci (M-4) |

### 2.4 Kebenaran aturan keputusan

| Aturan | Penilaian |
|---|---|
| Keluarga Holm per rumusan masalah | RM2 dan RM4 benar. **RM1 tidak benar seperti ditulis**: klaim RM1 adalah {H1, H2}, dengan H1 = H1a ∧ H1b, tetapi Holm hanya memuat {H1a, H2}, dan kesetaraan H1b diuji terpisah pada 0,025. Galat keluarga RM1 ≤ 0,025 + 0,025 = 0,05 (Bonferroni), bukan "dikendalikan per rumusan masalah" pada 0,025 (§23.6 baris 431–436; M-1) |
| δ = δ_min(r) = (1 − 1/r) × 15 / 420 | aritmetika benar (0,0187 pada r = 2,1) [H]. **Dasarnya tidak berlaku**: turunan Part 19 §19.3.7 baris 751–757 mengandaikan *pod* yang kurang kapasitas tetap melayani C permintaan baik. Pada data K1, laju buruk keadaan itu 0,888 (hidup) dan 0,996 (mati). Satu siklus HPA = 0,032–0,036 (M-2) |
| Kesetaraan H1b (interval HL 95% di dalam ±δ) | setara dengan TOST α = 0,025 per sisi (benar). **Pemetaan ke putusan H1 keliru**: "laju masih membantu" mencakup interval yang seluruhnya > δ, dan itu membantah prasyarat (M-1) |
| n ≥ 7 untuk Holm, n ≥ 6 untuk H3 dan HL | benar: 1/2⁷ = 0,0078 ≤ 0,0125 < 1/2⁶ = 0,0156; HL 95% n = 6 → k = 1 [H] |
| b = 10 blok penuh | aritmetika benar (7 + 3 cadangan). Cadangan 3 tidak punya dasar sendiri (R32 melingkar; m-5). Daya H2/H4b 0,94 pada 0,19, tetapi hanya 0,15 pada 0,05 [H] |
| b_H3 = 17 | dihasilkan ulang (daya 0,826; r = 1,8 → 22; r = 1,5 → 36) [H]. Nilainya terikat pada δ: dengan δ satu siklus (0,032), b_perlu = 8 (daya 0,84), sehingga b_H3 = 10 sudah cukup [H] |
| Alasan satu sisi H4 | kesimpulannya dapat diterima, tetapi alasannya tidak tepat. "Penghitung diterima ≥ penghitung dilayani" berlaku untuk jumlah kumulatif, bukan untuk `rate[1m]`: saat *backlog* dikuras (setelah *scale-out* atau di ekor), laju dilayani per *pod* dapat melebihi laju diterima. Alasan yang tepat: prediksi berarah yang dipra-registrasi, dengan ekor sebaliknya dilaporkan (m-13) |

### 2.5 Apakah perluasan deskriptif (23.5.6 A–C) sahih dan tidak membocorkan klaim inferensial?

- **A (λp2 = 1,5 × C).** Sahih sebagai bukti deskriptif dosis–respons. Tidak ada uji, dan tafsirnya dibatasi.
  - Satu angka keliru: dengan tanda acuan yang tetap (estimasi HL tingkat utama), peluang "searah" secara kebetulan =
    (1/2)³ = **0,125**, bukan 0,25. Angka 0,25 adalah peluang ketiga tanda sama ke arah mana pun (m-2).
- **B (laju-mati-T).** **Bocor ke arah sebaliknya.** Hasil deskriptif n = 3 dipakai untuk menentukan cakupan klaim
  konfirmatori ("bila laju-mati-T jauh lebih baik …, klaim H1 ditulis dengan syarat", §23.5.6 baris 399–400). Padahal
  "jauh lebih baik" tidak didefinisikan. Cakupan klaim utama jadi diputuskan setelah data (K-1).
  - Aturan bacaan R51 juga tidak punya tanda acuan untuk B dan C, karena tidak ada estimasi tingkat utama untuk kontras
    itu.
- **C (konkurensi-hidup).** Tidak membocorkan klaim, tetapi informasinya rendah.
  - *Gauge* dibatasi K menurut konstruksinya (`admission_control.py:62–84`), jadi rasio maksimum K / I\* sudah diketahui
    sebelum data.
  - Konkurensi Knative diukur di *queue-proxy*, di luar dan sebelum kontainer aplikasi. *Gauge* di sini diukur sesudah
    penerimaan, jadi dasar "metrik bawaan Knative" hanya mendukung jendela 60 s, bukan konstruknya (M-5).

### 2.6 Apa yang berlebihan dan apa yang kurang

**Berlebihan:**
- H4b, yang mengulang H1b (M-3);
- konkurensi-hidup (M-5);
- tabel putusan lima tingkat × tiga δ untuk enam uji, yang membebani BAB 4;
- b_H3 = 17, yang besar karena δ yang lebih kecil dari arti yang ditulisnya (M-2).

**Kurang:**
- uji inferensial untuk penjelasan saingan *endpoint* metrik (K-1);
- parameter mekanisme yang belum tercatat: *threadpool*, `scrape_timeout`, versi dependensi, *carrier-mock*, kapasitas
  `sut` (K-1, M-4);
- aturan margin λp terhadap titik runtuh dengan *shedding* (m-7);
- syarat berlaku "L\* ≥ P / (1 + toleransi)" untuk RM4 (M-3);
- definisi T_cukup yang tidak menghitung *pod* runtuh yang sempat Ready (m-12).

### 2.7 Dapat dijelaskan dan dibela di depan penguji S1?

- **Ceritanya kuat dan pendek:** "di pilot K1, tanpa *shedding* HPA laju buta dan CPU unggul; dengan *shedding* sebaliknya;
  di sini hal itu diuji terkontrol".
- **Bebannya berat untuk S1:** 4 RM, 7 komponen hipotesis, 3 keluarga uji ditambah IUT dan kesetaraan, tabel putusan lima
  tingkat pada ½δ/δ/2δ, 8 + 2 konfigurasi, 3 perluasan, dan 53 parameter.
- **Titik serang yang paling mungkin dipakai penguji:**
  - "jadi masalahnya *endpoint* metrik, bukan *shedding*?" (K-1);
  - "dari mana 0,0187 bila satu siklus bernilai 0,032?" (M-2);
  - "K1 sendiri menunjukkan laju dilayani bekerja dengan *shedding*" (M-3).
- Ketiganya dapat dijawab bila perbaikan di §3 dilakukan sebelum pembekuan.

### 2.8 Orisinalitas (cek sendiri, 2026-10-26)

- **Tidak ditemukan studi terkontrol "*shedding* × sinyal HPA standar".** Pencarian web dan arXiv yang dipakai: *load
  shedding* + *autoscaling* + HPA; *admission control* + *autoscaler*; metrik buta saat *overload*. Hasil terdekat:
  - TopFull (SIGCOMM 2024): *overload control* di titik masuk, dipasangkan dengan *autoscaler* Kubernetes;
  - DAGOR (arXiv 1806.04075);
  - makalah *autoscaler* multi-sinyal tanpa *shedding* (arXiv 2512.23415, 2501.18734).
- **Straesser dkk. (ICPE 2022), dicek ke teks PDF:** "*Scaling metrics might be delayed, invalid, or unavailable*". Makalah
  itu juga mencatat bahwa *health monitoring* me-*restart* layanan yang kewalahan, dan menyerukan interaksi yang lebih
  kuat antara *autoscaling*, *load balancing*, dan mekanisme ketahanan. Rujukan desain akurat, dan topik A menjawab
  tantangan yang memang disebut terbuka.
- **Hal yang sudah dikenal praktisi:**
  - KEDA HTTP add-on dan Knative mengukur beban di luar kontainer aplikasi, sebelum titik penolakan;
  - laporan isu Knative SRVKS-45 (Red Hat) menyebut respons 503 yang cepat menekan rata-rata konkurensi sehingga *scale-up*
    melambat. Ini indikasi praktis untuk RM4 (laporan *bug*, bukan studi).
- **Nilai baru topik A** ada pada pengukuran terkontrol dan besar efeknya, bukan pada mekanismenya. Penilaian orisinalitas
  ±6/10 [P], sedikit di bawah angka desain (6–7,5), karena RM4 dan mekanisme kebutaan sudah dikenal di praktik.

## 3 Temuan

Skala: **Kritis** = mengancam klaim utama atau keabsahan putusan; **Mayor** = mengubah putusan, tafsir, atau biaya
secara berarti; **Minor** = teks, label, atau celah kecil.

### K-1 (Kritis) — Penjelasan saingan RM1, yaitu arsitektur *endpoint* metrik, lebih kuat dari yang ditulis tetapi hanya diuji deskriptif

**Bukti.**
- *Handler* `/metrics` dari prometheus-fastapi-instrumentator 6.1.0 adalah fungsi *sync* `def metrics(request: Request)`
  (kode pustaka tag v6.1.0, `instrumentation.py`) [F].
- FastAPI menjalankan *path operation* dan dependensi `def` di *threadpool* eksternal (dok FastAPI "*Concurrency and
  async / await*") [F]. Pembatas *thread* anyio bawaan bernilai 40 (dok anyio "*Working with threads*") [F].
- Di layanan *shipping*:
  - `/health` dan `/ready` juga *sync* (`internal/handler/health_handler.py:9`, `:14`);
  - **setiap permintaan beban** memakai dependensi *sync* `get_shipping_service` (`internal/handler/shipping_handler.py:51`,
    `:58`).
- Jadi tanpa *shedding*, *scrape* dan *probe* antre di belakang ribuan permintaan, di *event loop* yang sama **dan** di
  pembatas 40 token yang sama.
- Prometheus menandai *scrape* gagal (`up` = 0) setelah `scrape_timeout: 10s` (`infrastructure/k2/helm/prometheus-values.yaml:15`).
- Tidak satu pun dari tiga hal ini tercatat di register: R14, R20, dan R41 tidak menyebutnya.
- Varian laju-mati-T (`start_http_server`) berjalan di *thread* sendiri, di luar *event loop* dan di luar pembatas anyio
  (kode `client_python` `exposition.py`: `threading.Thread(target=httpd.serve_forever)`, `daemon = True`) [F].
  Penghitung diterima naik di *middleware* terluar, **sebelum** perpindahan ke *threadpool*. Karena itu cukup masuk akal
  [P] bahwa laju-mati-T tetap ter-*scrape*, penghitungnya mengikuti kedatangan, dan HPA sempat menskalakan.
- K1 menolak penghitung kedatangan dengan asumsi yang sama dengan prediksi H1b: "*still not scrapeable from a collapsed
  pod*" (Part 08 §8.9 baris 253–255). Asumsi itu tidak pernah diuji.
- Laju-mati-T hanya 3 *run* (R49), tanpa uji, dengan aturan bacaan R51. Cakupan klaim H1 ditentukan oleh "bila jauh
  lebih baik" yang tidak didefinisikan (§23.5.6 baris 399–400; §23.13.1 S1).

**Akibat.**
- Bila laju-mati-T menskalakan, "*shedding* adalah prasyarat sinyal laju" hanya benar untuk layanan yang melayani metrik
  dari jalur permintaan yang sama. Penyebabnya adalah arsitektur metrik, bukan ketiadaan *shedding*.
- Putusan konfirmatori H1 "didukung" lalu berdampingan dengan bukti deskriptif yang membatasinya, tanpa aturan yang
  dibekukan. Ini titik serang terkuat penguji.
- RM1 sendiri ("apakah *load shedding* menentukan …") dapat salah alamat.

**Saran.**
- (a) Jadikan laju-mati-T konfigurasi di **10 blok penuh**, bukan 3. Pra-registrasi satu kontras di keluarga RM1:
  - pilihan 1: **H1c** S1c = laju-mati − laju-mati-T > 0 ("letak *endpoint* metrik menentukan kebutaan tanpa
    *shedding*");
  - pilihan 2: kesetaraan laju-mati-T vs B1-mati dengan margin yang sama dengan H1b.
- Tulis kalimat simpulan bersyarat di muka. Contoh: "bila H1 didukung dan H1c didukung (bermakna), klaim prasyarat hanya
  berlaku untuk metrik yang dilayani jalur permintaan".
- (b) Catat sebagai parameter: *threadpool* anyio 40; `/metrics`, `/health`, `/ready`, dan dependensi `get_shipping_service`
  *sync*; `scrape_timeout` 10 s. Tambahkan ke S1 di 23.13.1.
- (c) Cek di kind (gerbang 3, biaya nol), lalu satu langkah laju-mati-T di *ladder* putaran 1 pada 1,5 dan 2,1 × C. Catat
  `up` dan penghitung diterima dengan server metrik terpisah. Pertanyaan "apakah *scrape* bertahan" lalu terjawab sebelum
  pilot.

**Biaya.**
- +7 *run* kampanye (±2,2 jam klaster, ±US$1,6) dan +1 uji.
- *Ladder* +2 langkah (±5 menit + *overhead* ±3 menit).
- Kode sudah direncanakan (`METRICS_PORT`, 23.12 butir 3).

**Sebelum *ladder*?** **Ya** untuk (b) dan (c). Untuk (a): sebelum pembekuan (gerbang 5).

### M-1 (Mayor) — Aturan putusan H1 menyebut "didukung sebagian" untuk hasil yang membantah H1, dan H1b di luar keluarga Holm RM1

**Bukti.**
- §23.6 baris 457–466 menetapkan "didukung sebagian = H1a didukung dan H1b 'laju masih membantu' atau tidak dapat
  disimpulkan". "Laju masih membantu" = batas bawah > 0 dan interval tidak di dalam ±δ (baris 459).
- Pada S1b = 0,10 (SD 0,10) dan n = 10 [H, Lampiran A]:
  - P("membantu") = 0,78;
  - P(batas bawah > δ) = 0,61, yaitu interval yang seluruhnya di atas δ. Itu bantahan langsung terhadap "tanpa *shedding*,
    laju tidak memberi manfaat praktis".
- Aturan K2 sendiri memakai prinsip "komponen yang terbantah membantah konjungsi" (`h1_verdict` di `k2_stats.py`, v0.8.3
  m-9). Part 23 tidak mengikutinya.
- §23.6 baris 423–436: Holm atas {H1a, H2}, H1b terpisah pada 0,025, lalu "galat keluarga dikendalikan per rumusan
  masalah". Klaim RM1 = {H1, H2}. Bila nol H1b dan nol H2 sama-sama benar, peluang satu klaim palsu ≤ 0,05.

**Akibat.**
- Hasil yang membantah prasyarat akan ditulis sebagai dukungan sebagian ("prasyarat tidak mutlak", tabel RM1 baris 477).
- Pernyataan galat di BAB 3 keliru.

**Saran.**
- (i) Pecah "laju masih membantu" menjadi:
  - **"terbantah"**: batas bawah > δ → H1 **tidak didukung**;
  - **"membantu kecil"**: 0 < batas bawah ≤ δ → didukung sebagian.
- Tulis putusan H1 untuk H1b "tidak dapat disimpulkan" sebagai "H1 tidak dapat disimpulkan", atau beri nama jujur
  ("didukung pada bagian a saja").
- (ii) Masukkan H1, dengan p_H1 = maks(p_H1a, p_TOST,H1b), dan H2 ke satu keluarga Holm. Cara lain: tulis terus terang
  galat keluarga RM1 ≤ 0,05.
- Harga cara Holm: bila p H1b terkecil, kesetaraannya diuji pada 0,0125 per sisi (interval 97,5%). P(setara) pada SD
  0,014 turun dari 0,91 ke 0,75 [H].

**Biaya.** Teks dan `k2_analysis.py`; tanpa *run*.

**Sebelum *ladder*?** Tidak. Sebelum pembekuan.

### M-2 (Mayor) — Dasar δ ("satu siklus HPA") tidak berlaku pada sistem ini; δ ≈ 0,55 siklus

**Bukti.**
- Turunan δ_min (Part 19 §19.3.7 baris 751–757): bila kapasitas tertunda 15 s, kekurangan tambahan = 15 × (r − 1) × C.
  Artinya *pod* yang kurang kapasitas tetap melayani C permintaan **baik**.
- Pada K1 itu tidak terjadi:
  - B1-hidup: laju buruk 0,888 (gagal 0,58–0,60 + lambat 0,28–0,35) [F, Lampiran A], bukan 1 − 1/r = 0,524.
    Penyebabnya, K = C × SLO dan P < C, sehingga waktu tinggal ≈ K / P ≈ 1,1 s > SLO (§23.2 baris 99–102).
  - B1-mati: 0,996.
- Satu siklus 15 s pada keadaan kurang kapasitas = 0,888 × 15 / 420 = **0,032** (hidup) dan 0,996 × 15 / 420 = **0,036**
  (mati) [H]. δ = 0,0187.

**Akibat.**
- Kalimat simpulan "selisih ≥ satu siklus HPA" (tabel RM1 baris 474, RM2 baris 484, RM4 baris 494–496) **keliru**:
  "bermakna" berarti ≥ ±0,55 siklus.
- Margin kesetaraan H1b lebih ketat daripada yang dijelaskan. Ini konservatif.
- b_H3 = 17 berasal dari δ yang kecil. Dengan δ = 0,032, b_perlu = 8 (daya 0,84) [H].
- Kolom 2 × δ (0,037) kebetulan hampir sama dengan satu siklus yang sebenarnya.

**Saran.** Pilih **aturannya sebelum *ladder***, supaya pilihannya tidak bergantung angka *ladder*:
- (a) Pertahankan δ_min(r) sebagai **konvensi K2** (label DEC). Tulis ulang kalimatnya ("≥ δ_min, ±setengah siklus HPA
  pada sistem ini") dan sebut kolom 2 × δ sebagai "± satu siklus".
- (b) Definisikan δ = f_B1 × 15 / 420, dengan f_B1 laju buruk B1 dari transien *ladder*, terpisah untuk mati dan hidup
  (B-rumus dari pengukuran). b_H3 lalu turun ke ±10, tetapi konsistensi dengan K2 hilang.

Tinjauan ini condong ke (a) karena konsistensi dengan Part 19 dan karena δ yang lebih kecil konservatif untuk kesetaraan.

**Biaya.** (a) teks saja; (b) −14 *run* (±−4,3 jam).

**Sebelum *ladder*?** **Ya, pilihan aturannya.** Angkanya tetap dihitung setelah *ladder*, sebelum pilot.

### M-3 (Mayor) — H4a hampir ditentukan aritmetika ambang, klaim RM4 melampaui yang diuji, dan H4b mengulang H1b

**Bukti.**
- §23.4 baris 200–206 menulis rasio maksimum P / L\* = 1,08 terhadap toleransi 1,1. Dari `ladder.json` (L\* = 40 req/s):
  P / L\* = **1,11 / 1,08 / 1,06** pada 60 / 80 / 105 req/s [H]. Pada 60 req/s rasionya sudah melewati 1,1. Pada 105
  req/s margin hanya ±4%. Plato kampanye B1 41,5–43,7 → 1,04–1,09.
- Rumus HPA ⌈N × rasio⌉: pada N = 1, rasio apa pun > 1,1 langsung memberi 2 *pod* [F, dok HPA]. Jadi "menskalakan pelan
  (satu langkah kecil per ronde)" (baris 204) tidak tepat untuk langkah pertama. Hasil per *run* dapat bimodal.
- K1 kampanye: HPA laju **dilayani** dengan *shedding* (H3 K1, ambang 0,3 × C) adalah konfigurasi terbaik, dengan fraksi
  buruk 0,096 (Part 13 §13.6.3) [F]. Kalimat RM4 "sinyal laju harus dihitung sebelum titik *shedding*" (baris 494)
  dibantah K1 pada ambang lain.
- H4b: tanpa *shedding*, laju penyelesaian per *pod* di pilot K1 7,7–11,5 req/s (Part 08 §8.7), jauh di bawah 1,1 × L\* ≈
  44. Jadi dilayani-mati ≈ B1-mati hampir pasti, dan S4b ≈ S1b: data laju-mati yang sama dibandingkan dengan kontrol yang
  hampir sama.
- Biaya RM4: 24 *run* termasuk pilot, ±9,8 jam bersama konkurensi (§23.9 baris 624–625).

**Akibat.**
- H4a adalah uji atas angka yang sudah diketahui dari *ladder*.
- Kalimat simpulannya menggeneralisasi ke semua ambang.
- H4b menambah satu uji Holm tanpa informasi baru.

**Saran.**
- (a) Rumuskan ulang H4a **bersyarat**: "pada ambang L\* ≥ P / (1 + toleransi), penghitung sesudah titik *shedding* tidak
  dapat memicu HPA dari satu *pod*; dengan ambang di bawah itu (K1: 0,3 × C) ia bekerja". Tambahkan S13 "rasio jenuh"
  ke 23.13.1.
- (b) Laporkan rasio jenuh untuk L\* = 0,7 / 0,8 / 0,9 × C dari data *ladder*. Ini analitis, tanpa biaya, dan sekaligus
  menutup kepekaan R16.
- (c) Turunkan H4b menjadi deskriptif (dilayani-mati di 3 blok, −7 *run*, −1 uji), atau hapus. Kalau sebuah kontras
  dilayani konfirmatori tetap diinginkan, versi yang informatif memvariasikan ambang dilayani-hidup (0,8 vs 0,3 × C).

**Biaya.** (a)–(b) teks; (c) menghemat ±2–3 jam.

**Sebelum *ladder*?** **Ya untuk (a)**: rumusan dibekukan sebelum rasio diukur. (c) sebelum pembekuan.

### M-4 (Mayor) — Parameter yang menentukan titik runtuh dan kelangsungan *scrape* belum tercatat atau belum dikunci

**Bukti.**
- `Dockerfile:1` memakai `python:3.11-slim` (tag bergerak). `requirements.txt` hanya mengunci paket langsung;
  `prometheus_client`, `anyio`, `uvloop`, dan `httptools` (lewat `uvicorn[standard]`) tidak dikunci.
- `build-push.sh` membangun *image* untuk GKE terpisah dari `kind-up.sh`, jadi kind dan GKE dapat berbeda versi
  dependensinya. Part 08 §8.10 sudah memperingatkan hal ini untuk K1.
- R01 menyebut "kode yang sama dengan K1", tetapi *runtime* belum tentu sama.
- Batas *accept*/*parse* satu *worker* menentukan λ_runtuh_hidup (Part 08 §8.11: "*single-worker accept/parse limit*").
- Juga tidak tercatat:
  - *carrier-mock* (5 replika, *resource*, sebaran *delay*, *pool* `deps` n2d-standard-2);
  - ukuran `sut` dan kapasitas *pod*-nya (±28 *pod* pada 250m di n2d-standard-8);
  - jendela *goodput* t 190–540 s untuk "runtuh" (§23.8 butir 3).

**Akibat.**
- Titik runtuh dan λp bergantung pada versi yang tidak tercatat.
- Data kind (gerbang 3) dan GKE dapat berasal dari *runtime* berbeda.
- Kapasitas `sut` dapat mengikat sebelum `maxReplicas` 100.

**Saran.**
- Satu *build* dengan *constraints*/*lock file* dan `pip freeze` di catatan gerbang 1.
- *Digest* yang sama untuk kind dan GKE (*push* ke kind dari *image* yang sama).
- Tambahkan R54–R60 (§4.2).

**Biaya.** Rendah (±1 jam kerja).

**Sebelum *ladder*?** **Ya**, karena *ladder* mengukur C dan titik runtuh dengan *image* itu.

### M-5 (Mayor) — Beban konsep untuk S1, dan perluasan konkurensi berinformasi rendah

**Bukti.**
- 4 RM, 7 komponen hipotesis, 3 keluarga + IUT + kesetaraan, tabel lima tingkat pada ½δ/δ/2δ, 8 + 2 konfigurasi,
  3 perluasan, 53 parameter (§23.4–§23.6, §23.11).
- Konkurensi-hidup:
  - *gauge* hanya diperbarui bila K > 0 dan dibatasi K menurut konstruksinya (`admission_control.py:62–84`);
  - pertanyaan 23.5.6 C ("berperilaku seperti sinyal yang mentok") sudah terjawab oleh konstruksi itu;
  - konkurensi Knative diukur *sidecar queue-proxy* di luar dan sebelum kontainer [F, dok Knative: *sidecar* menyediakan
    metrik ke *autoscaler*], jadi konstruknya berbeda.

**Akibat.**
- Penulisan BAB 3–4 dan pembelaan memakan waktu yang tidak sebanding dengan informasi tambahannya.
- Penguji dapat menyerang analogi Knative.

**Saran.**
- Hapus konkurensi-hidup (−4 *run*, −R53).
- Turunkan RM4 sesuai M-3.
- Pusatkan cerita pada RM1 + RM2 + K-1 (laju-mati-T).
- Sisakan konkurensi sebagai saran penelitian lanjutan, dengan pengukuran di luar kontainer.

**Biaya.** Menghemat ±1,2 jam dan banyak halaman.

**Sebelum *ladder*?** Tidak. Sebelum pembekuan. Bila konkurensi dihapus, langkah I\* di cek pemicu *ladder* (butir 5) juga
dapat dibuang.

### Minor

| # | Temuan | Bukti | Saran | Sebelum *ladder*? |
|---|---|---|---|---|
| m-1 | Dasar R10 (K = ⌈C × SLO⌉, "Hukum Little") tidak menopang akibatnya. Pada saturasi *goodput* P < C, jadi waktu tinggal K / P > SLO, dan permintaan yang diterima justru melanggar SLO. Kepekaannya ("sedang") diremehkan | §23.2 baris 99–102; `ladder.json`: p95 diterima 1.264–1.364 ms pada 60–105 req/s | label "DEC kontinuitas K1 (K1: 48)"; tulis akibatnya untuk RM3 dan δ; opsional: cek deskriptif K′ = ⌈P × SLO⌉ di putaran 2 (1 langkah × 3, ±10 menit) | opsional |
| m-2 | R51: peluang "searah" kebetulan dengan tanda acuan tetap = 0,125, bukan 0,25. Tanda acuan untuk perluasan B dan C tidak didefinisikan | §23.5.6 baris 380–384; Lampiran A | betulkan angka; acuan B dan C = dugaan [P] yang ditulis di 23.5.6 | tidak |
| m-3 | R21: kepekaan "nol untuk H3 (H2p tidak memakai *metrics-server*)" tidak berbasis. Dok GKE hanya menyebut "*improves the reaction time*" dan kapasitas objek HPA (1.000 / 5.000), tanpa menyebut metrik yang terpengaruh. Cara mengecek di dok adalah *event* `HpaProfilePerformance` di `kubectl describe hpa`, bukan *field* `hpaProfile` | dok GKE *Configuring horizontal Pod autoscaling* (dibaca 2026-10-26) | cek 17: catat juga irama pembaruan `status.currentMetrics` sebuah HPA metrik Pods, dan *event reason*-nya | ya (rencana cek) |
| m-4 | R16: kepekaan L\* hanya "sedang (H3)", padahal L\* menentukan H4a lewat rasio jenuh | §23.11 baris 685 vs baris 720 | tulis "tinggi untuk H4a"; lihat M-3 b | ya (teks) |
| m-5 | R32 melingkar: "3 = 10 − 7", sementara R31 memilih 10 karena "7 + 3 cadangan" | §23.11 baris 700–701 | dasar: laju gagal DQ dari kind/K1 dan aturan ulang sekali → P(pasangan hilang); label BB sampai itu dihitung | tidak |
| m-6 | R46 "meniru aturan inisialisasi CPU Resource" tidak tepat. Resource tetap memakai *pod* NotReady setelah 5 menit; H2p selalu membuangnya. Visibilitas *pod* baru: deret kedatangan muncul +4 … +31 s, tetapi nilai > 0 baru +20 … +46 s (Part 21 V32) | kode `groupPods`; Part 21 baris 413 | betulkan teks 23.5.4 dan R46 | tidak |
| m-7 | λp = 2,1 × C berada di tepi atas jendela *shedding* (K1: 105 req/s tidak runtuh, 140 runtuh). Tidak ada aturan margin. *Grid* putaran 2 melompat 2,1 → 3 × C₁. Satu transien B1-hidup tidak membuktikan "tidak runtuh" di 17 blok | `ladder.json`; §23.8 baris 575–576 | tambah 2,5 × C₁ (+2,5 menit); aturan "λ_runtuh_hidup ≥ 1,2 × λp, kalau tidak terapkan R04" | **ya** |
| m-8 | 23.5.4 menulis umur *pod* saat *onset* "menentukan" apakah CPU *pod* pertama dipakai. Yang melindungi *pod* pertama adalah R39 (6 × 15 s → NotReady ≥ ±75 s setelah *onset* → umur ≥ ±340 s), bukan R22. Dengan `STABILIZE_WAIT` 90 s (kind1: 231–245 s) margin tinggal ±6 s. Mekanisme yang benar-benar menentukan: *pod* baru CPU-mati selalu dalam periode inisialisasi selama jendela | kind `metadata.json` (§1); `replica_calculator.go` | pra-registrasi `STABILIZE_WAIT` ≥ 120 s dan nilai *probe* sebagai syarat; tulis mekanisme *pod* baru di lembar konstruk | ya (syarat tertulis) |
| m-9 | "Laju dilayani" = penyelesaian. Instrumentator mencatat di blok `finally` setelah aplikasi selesai, termasuk permintaan yang kliennya sudah *timeout* (5 s) dan respons 5xx *carrier* | kode pustaka `middleware.py` v6.1.0; `shipping_service.py` (`ShippingQuoteError` 503) | sebut "laju selesai" atau definisikan; penting untuk tafsir H4b | tidak |
| m-10 | Penghitung diterima berbasis *path* juga menghitung `/`, `/docs`, `/openapi.json`, dan penolakan 403 *gateway* (*middleware* terluar) | `app/main.py:55–69` | definisikan "semua *path* kecuali yang dikecualikan"; uji unit: k6 hanya `/shipping/quotes` | tidak |
| m-11 | CPU-mati dapat menskalakan berlebih: rasio ±1,75 per ronde, *pod* runtuh dihitung 500m setelah 5 menit, *scale-down* 300 s. `sut` n2d-standard-8 memuat ±28 *pod* pada 250m. Opsi n2d-standard-16 butuh kuota (catatan privat pemilik). DQ7 menghentikan sesi karena keluaran yang sah | §23.10 baris 659–661; `gke.env.example` | cek kuota sebelum *ladder*; tulis di muka apa yang terjadi bila CPU-mati mencapai kapasitas di pilot (batas eksplisit vs naik ukuran) | **ya** (kuota) |
| m-12 | T_cukup menghitung *pod* Ready. Tanpa *shedding*, *pod* runtuh dapat sempat Ready lagi, sehingga kapasitas dilebih-lebihkan | §23.5.5 baris 342 | definisi "Ready dan *goodput* per *pod* > ½ × P", atau laporkan keduanya | tidak |
| m-13 | Alasan satu sisi H4 memakai ketaksamaan penghitung kumulatif untuk `rate[1m]` | §23.4 baris 184–186 | ganti dengan "prediksi berarah yang dipra-registrasi" | tidak |
| m-14 | Label R03 dan R05 "B-konv" untuk rasio yang diwarisi dari pilihan *ad hoc* K1 (Part 08 §8.5 "*pick the best path*"). R08 "3 ulangan" = DEC K2 (`REPLICATES_NEAR_C = 3 [DEC v0.7]`) | Part 08 baris 156–159; `k2_analysis.py` | label "DEC kontinuitas K1 + syarat terukur"; dasar tetap diterima lewat syarat dan λp2 | tidak |
| m-15 | Blok H3 bercampur: 10 blok penuh (±2,5–2,8 jam) dan 7 blok dua konfigurasi (±37 menit); SD selisih dapat berbeda | §23.5.3 | pra-registrasi laporan HL per jenis blok sebagai cek kepekaan | tidak |
| m-16 | Cek pemicu (*ladder* butir 5) membaca lima sinyal. Beberapa objek HPA pada satu *Deployment* dapat ditolak *controller* sebagai selektor ganda [BD] | §23.8 baris 578 | satu HPA dengan beberapa entri `metrics` dan min = maks = 1, atau berurutan; cek di kind | ya (kind) |

## 4 Audit register (Part 23 §23.11)

### 4.1 Entri R01–R53

Putusan: **berbasis** (dasar ditemukan dan cocok); **kepekaan** = berbasis lewat kepekaan (dasar lemah tetapi
kepekaannya kecil atau dilaporkan); **label keliru** (label, dasar tertulis, atau kepekaan tidak cocok dengan yang
ditemukan); **BB** = BELUM BERBASIS.

| # | Nilai | Label diklaim | Dasar yang ditemukan | Putusan | Cara memperoleh dasar / perbaikan | Kepekaan (menurut tinjauan) |
|---|---|---|---|---|---|---|
| R01 | *shipping*, kode K1 + penghitung diterima | B | Part 08 §8.7 cocok; kode aplikasi sama, *runtime* tidak dikunci | berbasis | catat `pip freeze` (M-4) | generalisasi satu layanan; benar |
| R02 | *spike* 720 s | B-konv | `rateStages` K1, templat K2 | berbasis | — | klaim bersyarat *spike*; benar |
| R03 | λp = 2,1 × C + syarat | B-konv + B-rumus | rasio dari pilihan *ad hoc* K1 (`pilot-config.env`, Part 08 §8.5); syarat terukur benar; tanpa margin ke λ_runtuh_hidup | **label keliru** | label "DEC kontinuitas + syarat"; aturan margin (m-7) | tinggi; benar |
| R04 | turunkan λp 1,8 → 1,5 | BB | — | **BB** (setuju) | titik tengah jendela terukur | rendah–sedang; benar |
| R05 | λ0 = 0,2 × C | B-konv | alasan K1 (di bawah ambang CPU dan laju, Part 08 §8.5) + DQ3 | kepekaan | — | rendah; benar |
| R06 | SLO 1.000 ms | B-konv | NN/g (Nielsen 1993) | berbasis | — | tinggi untuk C_SLO, **dan** untuk K, fraksi lambat B1-hidup, serta arti δ |
| R07 | p95 ≤ SLO, *error* ≤ 1% | B-konv | aturan *ladder* K1 | berbasis | — | benar |
| R08 | 3 ulangan, sampel gabungan | B-konv | aturan gabungan masuk akal; "3" = DEC K2 | **label keliru** (sebagian) | label DEC + kepekaan | rendah; benar |
| R09 | ukur ulang C_SLO di hari pilot | B-rumus | diukur | berbasis | — | benar |
| R10 | K = ⌈C_SLO × SLO⌉ | B-rumus | Hukum Little dipakai pada C, padahal pada saturasi P < C → waktu tinggal > SLO (m-1) | **label keliru** | label DEC kontinuitas K1; cek K′ deskriptif | **sedang–tinggi** (B1-hidup, RM3, δ, I\*) |
| R11 | putaran K, kriteria terima | B-rumus / B-konv | keputusan pemilik Q1 = B (DEC) + tafsir K1 yang masuk akal | kepekaan | tulis bagian DEC | rendah; benar |
| R12 | `MAX_INFLIGHT_REQUESTS` = 0 | B | kode `admission_control.py:62` | berbasis | — | — |
| R13 | `CARRIER_DELAY_SCALE` 1,0 | B-konv | kontinuitas K1 | berbasis | — | tinggi; benar |
| R14 | pengecualian `/metrics`, `/health`, `/ready` | B | kode `admission_control.py:34` | berbasis | tulis bahwa dikecualikan dari *shedding* ≠ terlindung dari *threadpool* dan *event loop* (K-1) | tinggi; benar |
| R15 | penghitung diterima | B-rumus | definisi; bukti konstruk menunggu gerbang 1 b | berbasis (definisi) | uji unit + kind | tinggi; benar |
| R16 | L\* = 0,8 × C | B-konv | target CPU 80% bawaan API HPA, dipindah ke kapasitas (Part 19 §19.3.1) | kepekaan, **kepekaan keliru** | rasio jenuh untuk 0,7 / 0,8 / 0,9 (M-3 b) | **tinggi untuk H4a** |
| R17 | T_CPU, jalur CPU | B-rumus | dok HPA "*raw metric values are used directly*" | berbasis | — | benar |
| R18 | toleransi cek pemicu | B-rumus | derau terukur + batas 0,03 Part 19 | kepekaan | — | rendah; benar |
| R19 | *behavior* bawaan, min 1, maks 100 | B / B-konv | dok HPA (*default behavior*) | berbasis | — | yang mengikat lebih dulu adalah kapasitas `sut` (m-11) |
| R20 | `rate` 1 m, *scrape* 15 s, evaluasi 15 s, *relist* 15 s, *max-age* 1 m | B-konv / B-rumus | `prometheus-values.yaml`, `prometheus-adapter-values.yaml`, Part 21 F19/F23 | berbasis (**tidak lengkap**) | tambah `scrape_timeout` 10 s (K-1) | sedang; dan tinggi untuk H1b lewat *timeout* |
| R21 | profil HPA *performance* | B | dok GKE: otomatis di Standard ≥ 1.33 bila syarat terpenuhi; metrik yang terpengaruh tidak disebut | berbasis; **kepekaan "nol untuk H3" belum berbasis** | m-3 | sedang (H2); tidak diketahui (H3) |
| R22 | langkah per *run* | B-rumus / B | Part 19 §19.3.10; umur kind 261–275 s | berbasis | syarat `STABILIZE_WAIT` ≥ 120 s (m-8) | rendah, karena R39 |
| R23 | k6 0.46.0, VU 788, *timeout* 5 s | B / B-konv | Part 08 §8.7: ≤ 527 VU dipakai | berbasis | — | rendah; benar |
| R24 | 250m / 500m | B-konv | kontinuitas K1 | berbasis | — | tinggi; benar |
| R25 | GKE N2D | DEC + F | kendala pemilik (catatan privat) + dok *release channels* | berbasis (kendala pemilik) | — | sedang; benar |
| R26 | fraksi buruk [120, 540) | B-konv | Beyer dkk. 2016; `k2_raw.py` | berbasis | — | — |
| R27 | δ = δ_min(r) | DEC, kepekaan | aritmetika benar; **premis turunan tidak berlaku** (M-2) | **label keliru** (dasar) | relabel konvensi, atau δ dari f_B1 | **sedang–tinggi** (b_H3 17 vs ±10; arti "bermakna") |
| R28 | Wilcoxon eksak + HL | B-konv | kode `k2_stats.py` | berbasis | — | — |
| R29 | α dan keluarga | B-konv | Holm benar; **pernyataan galat RM1 keliru** (M-1) | berbasis, klaim keliru | Holm atas {H1, H2} | rendah–sedang |
| R30 | kesetaraan H1b | B-konv | TOST ↔ interval 1 − 2α | berbasis | cek sumber asli (sudah ditandai) | — |
| R31 | 10 blok penuh | B-rumus | n ≥ 7 aritmetika; 3 cadangan DEC; daya dihasilkan ulang | kepekaan | — | H2/H4b pada efek kecil; benar |
| R32 | 3 cadangan | B-rumus | **melingkar** dengan R31 | **BB** | laju gagal DQ (m-5) | rendah |
| R33 | pilot 2 blok + 2 | BB | — | **BB** (setuju) | — | nol terhadap uji |
| R34 | B1 di setiap blok | B | logika konstruk | berbasis | — | tinggi; benar |
| R35 | DQ | B | `k2_dq.py:181–205` | berbasis | — | tinggi; benar |
| R36 | T_cukup | B-rumus | kapasitas terukur | berbasis (definisi perlu ketat) | m-12 | sekunder |
| R37 | status sinyal tiga komponen | B | dok kondisi HPA | berbasis | — | tinggi; benar |
| R38 | kovariat g(N) | B-rumus | Part 19 §19.3.1 | berbasis | — | sedang; benar |
| R39 | *readiness* 5 / 15 / 10 / 6 | B-konv | templat `deployment-shipping-rate-service.yaml` | berbasis | — | tinggi untuk CPU-mati **dan** laju-mati; juga melindungi CPU *pod* pertama (m-8) |
| R40 | *liveness* 60 / 15 / 10 | B-konv | templat (*initialDelay* 10 s tidak ditulis) | berbasis | tulis *initialDelay* | rendah; benar |
| R41 | uvicorn 1 *worker*, *backlog* 2048 | B | dok FastAPI (kutipan cocok); *backlog* = bawaan uvicorn | berbasis (**tidak lengkap**) | tambah *threadpool* 40 dan *handler sync* (K-1) | tinggi; benar |
| R42 | *pool* httpx 80, *timeout* 10 s | B-konv | kode `max_connections=80`; templat `CARRIER_TIMEOUT_SECONDS` 10 | berbasis | — | sedang; benar |
| R43 | *cpu-initialization-period* 5 menit, *initial-readiness-delay* 30 s | B | dok + kode `groupPods` | berbasis | — | tinggi untuk H2; benar |
| R44 | *grace period* 30 s | B | bawaan | berbasis | — | rendah |
| R45 | runtuh = *goodput* < ½ × P | B-rumus | bimodal di `ladder.json` dan kampanye B1 | kepekaan | catat jendela 190–540 s | rendah; benar |
| R46 | penyaring Ready H2p 60 s | B-rumus | Part 21 F9; "meniru Resource" tidak tepat (m-6) | berbasis, **dasar tertulis keliru** sebagian | betulkan teks | sedang; benar |
| R47 | b_H3 = 17 | B-rumus | dihasilkan ulang | berbasis (proksi), terikat R27 | M-2 | sedang; benar |
| R48 | λp2 = 1,5 × C | B-konv + B-rumus | *ladder* K1 | kepekaan | — | nol terhadap uji |
| R49 | 3 blok deskriptif | BB | — | **BB** (setuju) | untuk laju-mati-T: 10 blok + uji (K-1) | nol terhadap uji, **tidak nol terhadap cakupan klaim H1** |
| R50 | `METRICS_PORT` 9464, `start_http_server` | B | dok client_python; **[BD] registri terjawab**: bawaan `registry=REGISTRY` (kode `exposition.py`), sama dengan Instrumentator | berbasis | kunci versi `prometheus_client` (M-4) | nol |
| R51 | aturan bacaan "searah" | BB | — | **BB** (setuju); angka 0,25 keliru (m-2) | — | nol |
| R52 | laju dilayani | B-konv | sinyal H3/K1; *walkthrough adapter* (`irate` 1 m atas `http_requests_total`, metrik Pods) | berbasis | definisi "selesai" (m-9) | tinggi untuk H4a; benar |
| R53 | konkurensi | B-konv + B-rumus | Knative: bawaan *concurrency*, jendela stabil 60 s; titik ukur berbeda (*queue-proxy*) | **label keliru** (sebagian) | — | nol |

### 4.2 Parameter yang belum tercatat

| Usulan # | Parameter | Nilai sekarang | Dasar yang tersedia | Putusan | Kepekaan |
|---|---|---|---|---|---|
| R54 | *threadpool* anyio; `/metrics`, `/health`, `/ready`, `get_shipping_service` *sync* | 40 token (bawaan) | dok anyio, dok FastAPI, kode | berbasis (bawaan pustaka), belum tercatat | **tinggi untuk H1b/H2** (K-1) |
| R55 | `scrape_timeout` Prometheus | 10 s | `prometheus-values.yaml:15`, kontinuitas K1 | berbasis, belum tercatat | **tinggi untuk H1b** |
| R56 | versi dependensi *image* dan *base image* | tidak dikunci | — | **BB** | sedang (titik runtuh) |
| R57 | *carrier-mock* (replika, *resource*, sebaran *delay*, `deps`) | 5 replika, n2d-standard-2 | kontinuitas K1, Part 19 | berbasis, belum tercatat | rendah–sedang (CPU-mati dengan banyak *pod*) |
| R58 | ukuran `sut`, kapasitas *pod*, aturan naik ukuran | n2d-standard-8 (±28 *pod*) | Part 19 §19.3.8, §19.3.2 | berbasis, belum tercatat di Part 23 | sedang (DQ7, CPU-mati) |
| R59 | jendela *goodput* untuk "runtuh" di transien | t 190–540 s | §23.8 butir 3 | berbasis (konvensi K2), belum tercatat | rendah |
| R60 | *sync period* HPA | 15 s | dok HPA | berbasis, hanya di S8 | rendah |
| — | mode *dataplane*/kube-proxy GKE | belum dicatat | — | [BD], catat di gerbang 1 | rendah (penyebaran koneksi baru) |
| — | *initialDelay liveness* | 10 s | templat | berbasis | rendah |

### 4.3 Rekap

- **BELUM BERBASIS: 5 dari 53 entri** (R04, R32, R33, R49, R51) **+ 1 parameter tak tercatat** (R56) = **6**. Klaim
  desain "4 dari 53" meleset satu (R32).
- **Label, dasar, atau kepekaan keliru: 9**:
  - label: R03, R08, R10, R27, R53;
  - kepekaan: R16, R21;
  - dasar atau klaim tertulis: R29, R46.
- **Entri tidak lengkap:** 2 (R20, R41).
- **Tidak tercatat:** 9 (7 bernomor usulan, 2 tanpa nomor). Dua di antaranya (R54, R55) berkepekaan tinggi untuk H1b.
- **Klaim [BD] desain yang kini terjawab:** R50 (registri bawaan). Klaim [BD] yang tetap terbuka: metrik yang terpengaruh
  profil Performance HPA (R21).

## 5 Skor

**Dimensi "Kecocokan dengan proposal" sengaja dikeluarkan dari skor**, keputusan pemilik 2026-10-26, karena skornya
sudah diketahui dan tetap. Skor 0–10; keseluruhan = rata-rata tanpa bobot.

| Dimensi | Skor | Alasan utama | Perkiraan setelah perbaikan [P] |
|---|---|---|---|
| Validitas konstruk | 6,0 | kontras di dalam kondisi *shedding* dan B1 per blok kuat; paket H2/H3 ditulis jujur; tetapi atribusi RM1 terancam (K-1) dan H4a bersifat aritmetika (M-3) | 7,5 |
| Ketepatan statistik | 6,5 | uji, HL, dan daya benar dan dapat diulang; putusan H1 dan galat RM1 keliru (M-1); dasar δ keliru (M-2); angka R51 (m-2) | 8,0 |
| Kesiapan menuju *ladder* | 5,0 | rencana *ladder* rinci dan biayanya terhitung; tetapi kode, kind, *release channel*, dan persetujuan pembimbing belum ada (23.12), dan enam butir tinjauan ini harus diputuskan sebelum *ladder* | 7,0 |
| Kelayakan S1 (beban, waktu, biaya) | 7,0 | ±52 jam klaster, ±US$39 pemakaian, ±2–3 minggu; beban analisis dan penulisan tinggi | 7,5 (lebih ringan bila M-3/M-5 diterapkan) |
| Dapat dijelaskan dan dibela | 5,5 | cerita inti jelas; kerumitan tinggi; tiga titik serang terbuka (K-1, M-2, M-3) | 7,5 |
| Kepatuhan register | 6,0 | 53 entri dengan dasar tertulis dan BB yang diakui; tetapi 1 BB baru, 9 label/dasar/kepekaan keliru, 9 parameter tak tercatat | 8,0 |
| **Keseluruhan** | **6,0** | | **±7,6** |

## 6 Pertanyaan penguji yang mungkin muncul

Yang belum ada di daftar §23.13:
1. "Kalau metrik dilayani dari *thread* atau port terpisah, apakah HPA laju tetap buta tanpa *shedding*? Jadi yang
   menentukan *shedding* atau arsitektur *endpoint* metrik?" (K-1)
2. "`/metrics` FastAPI Anda berjalan di *threadpool* 40 bersama dependensi setiap permintaan. Apakah kebutaan berasal dari
   situ?" (K-1)
3. "Anda menyebut δ satu siklus HPA. Di data K1 satu siklus bernilai 0,032. Dari mana 0,0187?" (M-2)
4. "Bila tanpa *shedding* laju ternyata membantu jelas, mengapa H1 masih 'didukung sebagian'?" (M-1)
5. "Berapa galat keluarga RM1 sebenarnya, bila kesetaraan H1b diuji di luar Holm?" (M-1)
6. "H4a dapat dihitung dari P / L\* sebelum eksperimen. Apa yang ditambahkan eksperimen?" (M-3)
7. "K1 sendiri menunjukkan HPA laju dilayani bekerja paling baik dengan *shedding*. Bagaimana kalimat 'harus dihitung
   sebelum titik *shedding*' bisa umum?" (M-3)
8. "Mengapa K = C × SLO, padahal dengan antrean penuh permintaan yang diterima melanggar SLO? Apa arti 'perlindungan'
   *shedding* di sini?" (m-1)
9. "Mengapa tingkat beban utama di tepi atas jendela, tepat sebelum titik runtuh dengan *shedding*?" (m-7)
10. "Dengan tiga blok, apa arti 'searah'? Berapa peluangnya terjadi kebetulan?" (m-2)
11. "Konkurensi Knative diukur di *queue-proxy*. Apakah *gauge* Anda setara?" (M-5)
12. "Apakah *runtime* (uvloop, httptools) *image* Anda sama dengan K1 dan dengan kind?" (M-4)
13. "Mengapa CPU tanpa *shedding* memakai jalur platform dan CPU dengan *shedding* memakai Prometheus? Bisakah efek
    *shedding* pada HPA CPU dibaca?" (jawaban desain: tidak ada uji lintas kondisi; tinjauan menyarankan bacaan deskriptif
    itu dihapus)
14. "Apakah hasil berlaku untuk layanan Go atau Java yang melayani metrik di *thread* terpisah?" (S1; bergantung K-1)

## 7 Yang dicek dan tidak bermasalah

1. Semua angka K1 di §23.2 cocok dengan *cache* mentah (pilot v1, kampanye, *ladder* v2), termasuk komposisi gagal/lambat
   dan *goodput*.
2. SD proksi (0,0238 berpasangan, 0,0312 tak berpasangan) dan S1a ≈ 0,79 dengan SD 0,037.
3. Semua tabel §23.7 dihasilkan ulang: b_perlu 17 / 22 / 36; tabel H3; daya H2; P(setara) dan P("membantu") H1b.
4. Aturan minimum n (7 / 6), interval 75% pada n = 3, aritmetika δ_min.
5. Hitungan jam dan biaya §23.8–§23.9: 287 menit; 6,2 / 41,3 / ±52 jam; 118 + 18 = 136 *run*; ±US$39 pada c = 0,7507.
6. Dokumentasi Kubernetes HPA:
   - `AverageValue` Resource memakai nilai mentah;
   - *pod* tanpa metrik dan belum siap = 0% saat *scale-up*;
   - *cpu-initialization-period* 5 menit dan *initial-readiness-delay* 30 s;
   - *behavior* bawaan; toleransi 10%; *sync* 15 s.
7. Kode `replica_calculator.go`: logika *readiness* berlaku untuk Resource `AverageValue` (nama *resource* diteruskan) dan
   tidak berlaku untuk metrik Pods. *Pod* NotReady yang pernah Ready dan lewat 5 menit tetap dipakai. Klaim R43 dan 23.5.4
   benar.
8. Dokumentasi platform:
   - *metrics-server* mengumpulkan dari kubelet setiap 15 s;
   - GKE: profil Performance otomatis di Standard ≥ 1.33 bila syarat terpenuhi;
   - klaster tanpa *release channel* "*only allowed for existing customers*" dan dihapus 14 Juni 2027;
   - cakupan pengecualian pemeliharaan sesuai.
9. Dokumentasi pustaka dan Knative:
   - *walkthrough prometheus-adapter* (laju per detik dari `http_requests_total`, metrik Pods);
   - Knative: *concurrency* bawaan dan jendela stabil 60 s;
   - `start_http_server` di *thread daemon*;
   - FastAPI: satu proses Uvicorn per kontainer di Kubernetes (kutipan R41 cocok).
10. Kode layanan:
    - *middleware* terluar;
    - pengecualian `/metrics`, `/health`, `/ready`;
    - *gauge in-flight* hanya bila K > 0;
    - `http_requests_total` dicatat setelah respons selesai, sehingga *shed* tidak terhitung;
    - nilai *probe* dan *pool* httpx sesuai register.
11. Rujukan baris `k2_dq.py:181–205` (DQ6) dan `k2_analysis.py:779–783` (definisi buta) benar. Aturan
    `k2:http_requests_served:rate1m` sudah ada di grup diagnostik dan tinggal dipindah ke grup sinyal.
12. Umur *pod* saat *onset* di kind (261–275 s dengan `STABILIZE_WAIT` 120 s) cocok dengan ±250–270 s.
13. Kegagalan setelah *onset* diperlakukan sebagai keluaran, bukan eksklusi. DQ6 dibatasi ke konfigurasi hidup. Keduanya
    benar dan mencegah bias ke nol.
14. Keputusan untuk tidak membandingkan mati dengan hidup secara langsung, dan B1 di setiap blok penuh.
15. Penghapusan KEDA, pola *gradual*, dan *auth* dari kampanye. Kontras K1 E ≈ 0 mendukungnya.
16. Rujukan Straesser dkk. 2022 akurat. Klaim "studi terkontrol tidak ditemukan" sesuai pencarian sendiri.
17. Risiko efek berurutan rendah, dan cek *lag*-1 eksploratori cukup.

## 8 Fase 2: pemetaan ke tinjauan lama, §23.16, dan Part 16

*(Ditulis setelah fase 1 selesai; teks §0–§7 tidak diubah.)* Bahan yang dibaca:
- [23-review-redteam-topik-a-v0.1.md](23-review-redteam-topik-a-v0.1.md) (tinjauan v0.1, 5,5/10);
- Part 23 §23.15 dan §23.16;
- Part 16 bagian "*Literature check of topics A and B (2026-10-26)*" dan ide #2.

Tinjauan K2 ([19-review-redteam-k2-v0.8.3-desain.md](19-review-redteam-k2-v0.8.3-desain.md)) tidak dibaca ulang, karena
tidak menilai topik A.

Status: **baru** (tidak ada di bahan lama); **mengulang** (sudah disebut, belum ditutup atau ditutup sebagian);
**berpindah bentuk** (masalah lama ditutup, tetapi penutupannya memunculkan versi baru); **sudah ditutup** (desain sudah
menanganinya; tinjauan ini hanya mengoreksi tafsir); **bertentangan** (putusan tinjauan ini berbeda dengan tinjauan lama).

### 8.1 Temuan tinjauan ini terhadap bahan lama

| Temuan ini | Status | Rujukan lama | Catatan |
|---|---|---|---|
| K-1 *endpoint* metrik, *threadpool* 40, `scrape_timeout`, laju-mati-T deskriptif | **berpindah bentuk** (+ bagian baru) | v0.1 K-2 → §23.16 K-2 "ditutup di teks" | v0.1 K-2 memisahkan "penghitung penyelesaian" dari "*shedding*", lalu v0.2 memakai penghitung diterima. Perancu tidak hilang: ia pindah ke cara *endpoint* metrik dilayani. *Threadpool*, `/metrics` *sync*, dan `scrape_timeout` tidak disebut di v0.1. Laju-mati-T ditambahkan di v0.3 sebagai deskriptif atas permintaan pemilik; bahwa penjelasan saingan utama hanya deskriptif adalah temuan baru |
| M-1 putusan H1 "didukung sebagian"; galat RM1 | **baru** (pemetaan putusan) + **berpindah bentuk** (galat) | v0.1 m-1 dan m-8 → §23.16 "ditutup" | struktur keluarga RM1 = {H1a, H2} berasal dari saran v0.1 m-1. H1b tertinggal di luar Holm, jadi pernyataan galat v0.2 (penutupan m-8) tidak tepat. Pemetaan "laju masih membantu → didukung sebagian" tidak disebut v0.1 |
| M-2 dasar δ "satu siklus HPA" tidak berlaku | **berpindah bentuk**; **bertentangan** dengan alasan v0.1 M-4 (b) | v0.1 M-4 → §23.16 "ditutup" | v0.1 M-4 (b) menyarankan "δ dari mekanisme, yaitu satu siklus HPA (0,019) seperti K2", dan v0.2 mengikutinya. v0.1 M-1 sudah mencatat B1-hidup 0,888 dan waktu tinggal 1,1 s (Little), tetapi tidak menghubungkannya ke δ. Tinjauan ini: satu siklus pada sistem ini 0,032–0,036 |
| M-3 H4a aritmetika ambang; H4b ≈ H1b | **baru** (RM4 baru di v0.4); bagian "dapat ditebak" **mengulang Part 16** | Part 16 tabel *Comparison*: "*with shedding, the served rate saturates by arithmetic*"; §23.16 paragraf akhir | Part 16 sudah menyebut prediktabilitasnya, tetapi v0.4 tetap menjadikannya uji konfirmatori. Klaim §23.16 bahwa RM4 "mengukur langsung perancu penghitung K-2 (H4b)" benar secara isi, tetapi dilayani-mati hampir pasti ≈ B1-mati, jadi H4b sebagian besar mengulang H1b |
| M-4 versi dependensi, *carrier-mock*, kapasitas `sut`, jendela *goodput* | **mengulang** kelas v0.1 M-5 (isi baru) | v0.1 M-5 (X1–X6) → R39–R44 | kelas masalah yang sama ("parameter mekanisme tak tercatat"). Butir yang disebut di sini tidak ada di X1–X6. Jendela 190–540 s muncul di v0.1 K-1 sebagai bagian syarat, belum sebagai entri register |
| M-5 beban konsep; konkurensi berinformasi rendah | **baru** | — | v0.1 menilai 2 × 3 "dapat diterangkan dalam satu slide". Pertambahan beban terjadi di v0.2–v0.4 |
| m-1 R10 K = ⌈C × SLO⌉ | **mengulang**, putusan berbeda | v0.1 audit R10: fakta sama (p95 diterima 1,3 s), putusan "berbasis (rumus)" | tinjauan ini lebih ketat: dasar Little tidak menopang akibatnya, jadi label keliru |
| m-2 angka R51 | **baru** | — | R51 baru di v0.3 |
| m-3 kepekaan R21 "nol untuk H3" | **berpindah bentuk** | v0.1 m-4 → ditutup di teks | setelah CPU-hidup = H2p (v0.2), R21 ditulis "nol untuk H3" tanpa dasar dok |
| m-4 kepekaan R16 untuk H4a | **baru** | — | muncul karena RM4 |
| m-5 R32 melingkar | **bertentangan** | v0.1 audit R32: "label terlalu keras: berbasis (aritmetika dari R31 dan n ≥ 7)" → v0.2 R32 "turunan" | alasan beda putusan: "10 − 7" sahih hanya bila 3 cadangan punya dasar sendiri. R31 justru memakai "3 cadangan" sebagai alasan memilih 10, jadi dasarnya melingkar. Tinjauan ini mempertahankan BB |
| m-6 R46 "meniru Resource" | **baru** | — | — |
| m-7 λp di tepi atas jendela | **mengulang** (disebut tanpa temuan) | v0.1 §1.3: "Sisi hidup (runtuh K1 antara 2,1 dan 2,8 × C) memang dekat λp" | v0.2 menutup K-1 v0.1 dengan kriteria plato, tetapi margin tidak pernah dijadikan aturan |
| m-8 umur *pod* saat *onset* | **sudah ditutup**, dengan koreksi tafsir | v0.1 M-5 (X5): "*Pod* pertama NotReady pada umur ±325–370 s, hanya ±25–70 s setelah batas 5 menit" → R43, kovariat | desain sudah mencatat kovariatnya. Tinjauan ini menambahkan bahwa R39 membuat NotReady tidak mungkin < ±75 s setelah *onset*, jadi *pod* pertama aman. Risiko sesungguhnya: *pod* baru dan `STABILIZE_WAIT` < 120 s |
| m-9 laju dilayani = penyelesaian, termasuk yang ditinggalkan klien | **berpindah bentuk** | v0.1 K-2 (penghitung penyelesaian) | kini menyangkut tafsir H4b, bukan H1b |
| m-10 penghitung diterima berbasis *path* | **baru** | — | — |
| m-11 CPU-mati berlebih, kuota | **mengulang** sebagian | v0.1 m-6 → §23.10 aturan kapasitas `sut` | aturan ada. Kuota opsi `sut` lebih besar dan penanganan bila CPU-mati mencapai kapasitas di pilot belum ada |
| m-12 T_cukup | **baru** | — | — |
| m-13 alasan satu sisi H4 | **baru** | — | — |
| m-14 label R03, R05, R08 | **mengulang**, putusan lebih ketat | v0.1 audit R03, R05 ("berbasis, kontinuitas"); v0.1 m-7 (asal *ad hoc*) → ditutup dengan menyebutnya | tinjauan ini: menyebut asal *ad hoc* tidak mengubah sifatnya (DEC kontinuitas). R08 "3 ulangan" DEC adalah sisa BB v0.1 R08 |
| m-15 blok H3 bercampur | **baru** | — | muncul dari b_H3 (v0.2) |
| m-16 beberapa HPA di cek pemicu | **baru** [BD] | — | — |

**Rekap 8.1:** 22 temuan.

| Status | Jumlah | Temuan |
|---|---|---|
| baru | 11 | M-1, M-3, M-5, m-2, m-4, m-6, m-10, m-12, m-13, m-15, m-16 |
| berpindah bentuk | 4 | K-1, M-2, m-3, m-9 |
| mengulang (seluruhnya atau sebagian) | 5 | M-4, m-1, m-7, m-11, m-14 |
| bertentangan dengan tinjauan v0.1 | 1 | m-5; ditambah alasan v0.1 M-4 (b) di M-2 |
| sudah ditutup (koreksi tafsir) | 1 | m-8 |

Pola: **empat dari enam temuan Kritis/Mayor lahir dari perubahan sesudah v0.1**:
- K-1 dan M-2 berpindah bentuk dari penutupan v0.2;
- M-3 dan M-5 berasal dari perluasan v0.3–v0.4.

### 8.2 Cek atas klaim §23.16 ("ditutup")

| Temuan v0.1 | Klaim §23.16 | Hasil cek tinjauan ini |
|---|---|---|
| K-1 (syarat R03, kriteria K) | ditutup di teks | **ditutup**. R45 berbasis bimodalitas yang terverifikasi di `ladder.json` dan kampanye B1. Margin λp masih terbuka (m-7) |
| K-2 (makna penghitung) | ditutup di teks | **ditutup untuk penghitung**. Perancu berpindah ke *endpoint* metrik (K-1) |
| M-1 (B1-hidup 0,888) | ditutup | **ditutup**. Angka §23.2 cocok |
| M-2 (hipotesis dapat ditebak) | ditutup | **sebagian**. H1b dan H2 memang terbuka, tetapi RM4 (v0.4) menambah dua uji yang sebagian besar dapat ditebak (M-3) |
| M-3 (H3 paket jalur) | ditutup di teks | **ditutup**. H2p untuk CPU-hidup; paket ditulis jujur |
| M-4 (δ = 0,05) | ditutup | **angka ditutup, dasar keliru** (M-2) |
| M-5 (parameter mekanisme) | ditutup di teks | **ditutup** untuk X1–X6. Kelas yang sama berlanjut (M-4, R54–R60) |
| M-6 (definisi buta) | ditutup di teks | **ditutup di teks**; kode belum ada (23.12 butir 3) |
| M-7 (pembimbing) | terbuka | **terbuka** (sesuai) |
| m-1 (keluarga Holm) | ditutup | **ditutup**, tetapi strukturnya memunculkan M-1 (galat RM1) |
| m-2, m-3, m-5, m-9, m-10 | ditutup | **ditutup** |
| m-4 (R21) | ditutup di teks | **ditutup**. Kepekaan baru "nol untuk H3" tidak berbasis (m-3) |
| m-6 (DQ7 CPU-mati) | ditutup | **sebagian** (m-11) |
| m-7 (asal 2,1 × C) | ditutup | **ditutup** (disebut); label tetap B-konv (m-14) |
| m-8 (pernyataan galat) | ditutup | **ditulis, tetapi isinya keliru untuk RM1** (M-1) |
| BB lain (R08, R09, R32) | R32 "turunan" | R08 dan R09 ditutup. **R32 tidak**: dasarnya melingkar (m-5) |
| L6 (`create-cluster.sh`) | terbuka | **terbuka**: `scripts/k2/gke/create-cluster.sh:24` masih `--release-channel None` |

Pertanyaan penguji v0.1 nomor 12 ("H1b setara: bukankah keduanya hanya sama-sama gagal total, efek lantai?") tetap
berlaku dan tidak dijawab di §23.13. Dengan B1-mati ≈ 0,996, ruang S1b ke arah negatif hanya ±0,004. Bila laju-mati juga
runtuh, "setara" adalah keluaran lantai. Itu sah, tetapi harus ditulis sebagai "keduanya runtuh", bukan "laju tidak
memberi manfaat" dalam arti yang lebih luas.

### 8.3 Terhadap Part 16 (*Literature check*, 2026-10-26)

- **Mengulang Part 16:** prediktabilitas RM4 ("*the served rate saturates by arithmetic*"; M-3).
  - Part 16 juga mencatat dua bukti bahwa prinsip "hitung sinyal sebelum titik penolakan" sudah dikenal praktik:
    - AWS Builders' Library: *shedding* yang salah konfigurasi dapat mematikan atau menunda sinyal *autoscaling*;
    - paten USPTO dan Knative KPA: sinyal dari penolakan ke *framework autoscaling*.
  - Ini menguatkan saran M-3 (a): klaim RM4 sebaiknya bersyarat ambang, bukan prinsip umum.
- **Selaras:** Straesser dkk. 2022 Challenge 4 dan 5. Tinjauan ini mengecek teks PDF secara terpisah dan mendapatkan
  kalimat yang sama (§2.8).
- **Baru terhadap Part 16:**
  - penjelasan saingan *endpoint* metrik (K-1); Part 16 tidak membahas cara metrik dilayani;
  - laporan isu Knative SRVKS-45 (§2.8).
- **Orisinalitas:** Part 16 ±7–7,5; desain ±6–7,5; tinjauan ini ±6. Selisihnya berasal dari bobot yang diberikan pada
  M-3: RM4 sudah dikenal di praktik dan dapat ditebak. Inti RM1/RM2, yaitu studi terkontrol *shedding* × sinyal HPA
  standar, tetap tidak ditemukan di ketiga penelusuran.

### 8.4 Akibat bagi putusan fase 1

Tidak ada. Pemetaan tidak mengubah temuan, skor, atau daftar "sebelum *ladder*" di §0. Satu catatan untuk pemilik: m-5
(R32) dan alasan M-2 bertentangan dengan tinjauan v0.1. Kedua putusan memakai fakta yang sama, jadi pilihan di antara
keduanya adalah soal ketegasan label, bukan soal data.

## Lampiran A — Skrip dan hasil simulasi (*scratchpad* sesi, bukan repositori)

Semua skrip memakai `scripts/k2/k2_stats.py` dan `k2_sim.py` tanpa perubahan, dan dijalankan dengan
`PYTHONUTF8=1 tools/python312/python.exe -I`.

| Skrip (jalur lengkap) | Isi | Hasil utama |
|---|---|---|
| `C:\Users\Ignke\AppData\Local\Temp\claude\C--Projects-e-commerce\b7f29def-7169-4365-8344-fb694d963ccc\scratchpad\pilotfb.py` | fraksi buruk pilot v1 per *run* (SLO 1.000 ms, [120, 540)) | *shipping* B1 0,9960 / 0,9960; H2 0,2496 / 0,3375; H3 0,9969 / 0,9960 |
| `C:\Users\Ignke\AppData\Local\Temp\claude\C--Projects-e-commerce\b7f29def-7169-4365-8344-fb694d963ccc\scratchpad\k1b1.py` | kampanye K1 *shipping spike*: gagal / lambat / *goodput* t 190–540 s | B1 gagal 0,580–0,601, lambat 0,284–0,348, *goodput* 41,54–43,74; H2 *error* median 10,64%; H3 5,19% |
| `C:\Users\Ignke\AppData\Local\Temp\claude\C--Projects-e-commerce\b7f29def-7169-4365-8344-fb694d963ccc\scratchpad\k1proxy.json` | keluaran `k2_sim.py k1-proxy` | SD berpasangan 0,0238; tak berpasangan 0,0312 |
| `C:\Users\Ignke\AppData\Local\Temp\claude\C--Projects-e-commerce\b7f29def-7169-4365-8344-fb694d963ccc\scratchpad\simR.py` | ulang tabel §23.7, 40.000 ulangan, *seed* 20261026 | lihat di bawah |
| `C:\Users\Ignke\AppData\Local\Temp\claude\C--Projects-e-commerce\b7f29def-7169-4365-8344-fb694d963ccc\scratchpad\podage.py` | umur *pod* saat *onset* di kind | 231–245 s (`STABILIZE_WAIT` 90 s), 261–275 s (120 s) |

`k2_sim.py power --r 2.1 1.8 1.5` (200.000 ulangan): b_perlu 17 / 22 / 36; daya pada b = 10: 0,57 / 0,45 / 0,28.

`simR.py`:
- **H3** (bermakna / kecil / CPU unggul / tersingkir / tidak dapat disimpulkan), b = 17, SD 0,024:
  - S = 0 → 0,00 / 0,02 / 0,02 / 0,80 / 0,15;
  - S = δ → 0,50 / 0,33 / 0,00 / 0,02 / 0,15;
  - kolom lain sama dengan §23.7 dalam ±0,01.
- **H2:** daya pada 0,025 dengan SD 0,15 = 0,15 / 0,45 / 0,94 / 1,00 / 1,00. Bila diuji pertama pada 0,0125: 0,08 / 0,29 /
  0,83 / 1,00 / 1,00.
- **H1b, P(setara)** pada SD 0,001 / 0,005 / 0,014 / 0,03 = 1,00 / 1,00 / 0,906 / 0,079. Pada interval 97,5% dan SD 0,014:
  0,748.
- **H1b, P("membantu")** pada S = 0,05 / 0,10 / 0,30 = 0,286 / 0,784 / 1,00. Dari jumlah itu, P(batas bawah > δ) = 0,136 /
  0,609 / 0,999.
- **R51:** peluang tiga selisih nol bertanda sama dengan tanda tetap = 0,124; bertanda sama ke arah mana pun = 0,25.
- **δ satu siklus** dengan laju buruk terukur: 0,888 → 0,0317; 0,996 → 0,0356. b_perlu pada δ = 0,0317 dan SD 0,024: daya
  0,794 pada b = 7 dan 0,843 pada b = 8.
