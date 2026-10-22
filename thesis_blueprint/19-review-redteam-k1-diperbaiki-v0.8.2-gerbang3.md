# Tinjauan *red team* independen: Kampanye 2 (Part 19 v0.8.2) dan hasil gerbang 3 di kind

> **Status: tinjauan independen atas permintaan pemilik 2026-10-22, bukan gerbang 6.** Gerbang 6 tetap dijalankan atas
> rencana yang sudah dibekukan bersama data pilot (Part 19 §19.1; Part 21 §21.0). Ditulis 2026-10-22.
>
> **Bahan.** [Part 19 v0.8.2](19-k1-diperbaiki-v0.md), [Part 21](21-catatan-gerbang-k2.md), kode `scripts/k2/`,
> `infrastructure/k2/`, layanan `auth-service` dan `shipping-rate-service`, data kind `experiment-results-k2-kind/`
> (tidak dilacak git; indikatif, **bukan data tesis**), dan data K1 `experiment-results-openloop/` sebagai pembanding.
> Kode di *commit* `b4897b1`.
>
> **Cara kerja.** Protokol eksperimen (`~/.claude/CLAUDE.md`) dibaca lebih dulu. **Fase 1** (§1–§7) dikerjakan tanpa
> membaca tinjauan *red team* lama mana pun, termasuk §19.11 dan §19.12.1 Part 19 yang meringkasnya. **Fase 2** (§8)
> memetakan temuan ke tinjauan lama. Tidak ada perintah *cloud*, tidak ada biaya, dan tidak ada klaster kind yang dibuat.
> Uji, analisis ulang, dan simulasi dijalankan lokal; simulasi sendiri ditulis di *scratchpad* sesi, bukan di repositori
> (Lampiran A). Part 19, Part 21, kode, dan data tidak diubah.
>
> **Label** sama dengan Part 19: **[F]** fakta (berkas, data, dokumentasi bertanggal), **[H]** hitungan, **[P]** pendapat,
> **[BD]** belum diverifikasi; B, B-konv, B-rumus, DEC, BB seperti di Part 19. **Tingkat temuan:** **Kritis** = bila tidak
> diperbaiki sebelum pembekuan, satu klaim konfirmatori atau satu putusan hipotesis tidak dapat dibela atau tidak dapat
> disimpulkan; **Mayor** = merusak satu kontras atau parameter inti, atau membuat satu tahap tidak dapat dijalankan atau
> diputuskan; **Minor** = kontradiksi teks, label, atau kekurangan prosedur yang murah diperbaiki. Item privat (anggaran,
> akun) tidak ditulis; anggaran disebut "anggaran tetap (angka di catatan privat pemilik)".

## 1. Ringkasan

**Skor: 6 / 10** — "lanjut, dengan perbaikan rencana *ladder* lebih dulu". Perkakas gerbang 3 rapi dan teruji: 24 uji
lolos, statistik beku diimplementasikan persis seperti §19.4.8, laporan BAB 4 dapat direproduksi, dan DQ1–DQ7 bekerja.
Nilai paling berharga dari gerbang 3 justru datanya: 21 *run* kind memperlihatkan dua mekanisme yang tidak ada di model
statis desain, yaitu keruntuhan metastabil *auth* lewat antrean yang tidak terlihat oleh K, dan kontras S yang di kind
ditentukan oleh H2p yang menskalakan berlebih, bukan oleh kejenuhan CPU yang dihipotesiskan.

| Dimensi | Skor | Alasan singkat |
|---|---|---|
| Validitas konstruk | 5 | S belum "hanya jenis sinyal": jendela `rate` 1 menit membuat keputusan pertama sama, penyaring Ready memberi H2p visibilitas *pod* baru ±40 s lebih lambat, dan CPU per permintaan naik dengan N *pod* (K-2, M-1, M-2). *Auth spike* dapat runtuh metastabil (K-1). |
| Validitas internal | 7 | Blok, urutan acak, tunda acak, isolasi *pool*, DQ biner, ekspor lengkap: baik. Sisa: *control plane* GKE tetap di-*upgrade* (M-6), tabel sesi *auth-db* tumbuh di dalam sesi (m-1), aturan pergeseran B2 (M-5). |
| Validitas kesimpulan statistik | 6 | Uji, HL, uji tanda, dan tingkat putusan benar dan teruji silang dengan scipy. Sisa: bacaan Hipotesis 2 bertanda, bukan besaran (M-3), daya bacaan Hipotesis 2 rendah pada δ_min, keluaran primer buta biaya (K-2). |
| Dasar parameter | 6 | Label umumnya jujur. Sisa: aturan "3 ulangan" C_SLO tanpa aturan gabung (BB tanpa label), λ_runtuh tersensor tanpa aturan, K tidak dikaitkan dengan *pool* DB (M-4, m-2, m-6). |
| Pengukuran dan keterulangan | 8 | Data mentah per permintaan, *digest*, versi server per *run*, `lscpu`, aturan perekaman di ekspor; laporan dapat direproduksi. Sisa: keterulangan CPU per permintaan antar-sesi tidak dicek (K-2 c). |
| Kesiapan operasional GKE | 6 | Skrip GKE hanya diuji kering. *Bootstrap* VM akan gagal diam-diam, *pre-pull* hilang setelah *scale up*, *control plane* tanpa jendela pemeliharaan (m-3, m-4, M-6). |

**Putusan.** **Lanjut ke gerbang 1–2: ya.** **Ladder GKE: ya, setelah rencana *ladder* ditambah tiga hal yang semuanya
dapat dikerjakan tanpa biaya *cloud*:** langkah transien λ0 → λp untuk satu *pod* dan untuk B2 (K-1 a), aturan "K final"
dan "3 ulangan" yang tertulis dan ditegakkan di kode (M-4), serta jendela dan pengecualian pemeliharaan GKE di skrip
pembuatan klaster (M-6). Tanpa ketiganya, *ladder* hampir pasti harus diulang (biaya dan kalender). K-2, M-1, M-2, M-3, dan
M-5 harus ditutup sebelum pembekuan (gerbang 5); semuanya perubahan teks atau kode tanpa *run* tambahan, kecuali data
yang sudah dihasilkan *ladder*. Pilot tidak dijalankan selama K-1 terbuka.

**Tiga temuan terpenting.**

1. **K-1.** Di kind, *auth* runtuh metastabil walau beban per *pod* di bawah C_SLO: B2 *auth spike* (76 req/s per *pod*,
   C_SLO 80, K = 80) memberi 46.688 *timeout* dan 15.632 respons sukses, dan baru pulih sendiri ±6 menit kemudian,
   sementara *in-flight* tidak pernah lewat 30 dan tidak ada satu pun permintaan yang di-*shed*. Antreannya berada di *backlog* TCP (uvicorn 2048), di luar jangkauan K;
   setelah klien menyerah, server tetap memproses permintaan basi. λ_runtuh (definisi "buta") dan kriteria terima K tidak
   menangkapnya.
2. **K-2.** Di kind, S = H2p − H3 negatif pada kedua pola (−0,0136 *spike*, −0,024 *gradual*) karena H2p naik ke 6 *pod*
   (2.005 replika-detik vs 1.130 untuk H3), didorong CPU per permintaan yang 1,25–1,9 × kurva *ladder* saat banyak *pod*.
   Keluaran primer tidak melihat biaya, jadi putusan "berlawanan" akan terbaca "CPU mengungguli laju" tanpa aturan yang
   memisahkan mutu dari jumlah replika.
3. **M-1.** Syarat informativitas dan argumen "laju langsung meminta ⌈r/f⌉" mengabaikan jendela `rate` 1 menit yang
   dipakai kedua sinyal: setelah *onset*, keputusan pertama HPA jatuh saat rasio baru melewati 1,1, jadi kedua sinyal
   meminta 2 *pod* lebih dulu. Di kind syaratnya "lolos" (3 vs 2) padahal H2p mencapai 3 *pod* lebih dulu daripada H3.

## 2. Temuan Kritis

### K-1. Keruntuhan metastabil *auth* lewat antrean tersembunyi di *backlog* TCP; K, λ_runtuh, dan kriteria terima K tidak melihatnya

- **Masalah.** Desain mengandaikan bahwa batas *in-flight* K membuat *pod* tetap melayani pada kapasitas dan menolak
  kelebihan seketika (`admission_control.py` docstring; §19.3.3 semantik K; §19.3.4 "penghitung … buta bila *pod* runtuh,
  jadi λp harus di bawah batas runtuh"). Untuk layanan yang dibatasi CPU, hal itu tidak berlaku. k6 membuka koneksi TCP
  baru untuk setiap permintaan (`noConnectionReuse`), dan koneksi itu harus di-*accept* oleh *event loop* yang sama yang
  kehabisan CPU. Kelebihannya menunggu di antrean *accept* kernel, yang tidak dilihat K: uvicorn `--backlog` bawaan 2048,
  "Maximum number of connections to hold in the TCP accept queue" [F, dokumentasi uvicorn, dicek 2026-10-22];
  `auth-service/Dockerfile:22` tidak mengubahnya. Setelah *timeout* klien 5 s, k6 menyerah, tetapi server tetap
  meng-*accept* dan memproses permintaan basi. Kapasitas habis untuk kerja sia-sia, jadi *goodput* tidak pulih walau beban
  turun di bawah kapasitas, sampai antrean basi habis (di kind ±6 menit). Pola ini adalah keruntuhan metastabil [P;
  Bronson dkk., "Metastable Failures in Distributed Systems", HotOS 2021].
- **Bukti [F, data kind; skrip di Lampiran A].**
  - B2 *auth spike* (`kind1-b02-p3-auth-b2-spike`; 2 *pod*, 76 req/s per *pod* < C_SLO 80, K = 80): di k6 t 130–540 s
    terdapat 46.688 status 0 (*timeout*) dan 15.632 status 200. *In-flight* per *pod* (`prom_inflight.json`) 19–30,
    tidak pernah mendekati K = 80. *Shed* 0. Angka 30 sama dengan *pool* DB `pool_size` 10 + `max_overflow` 20
    (`auth-service/app/main.py:64`). Penurunan dimulai di t 130–140 s; sejak t 140 s tidak ada respons ≤ 1 s, sejak
    t 150 s sebagian besar *timeout*, dan baru pulih sendiri di t ±480–510 s, yaitu ±6 menit pada beban yang sama
    (per jendela 30 s: 0 respons baik di t 150–480 s, 2.147 di t 510–540 s).
  - B1 *auth spike* (1 *pod*, 152 req/s): 61.696 status 0 vs 624 status 200. Server mencatat 152 req/s "dilayani"
    (`/auth/me` 2xx 106/s, *login* 2xx 11,4/s, *login* 4xx 34,5/s; *shed* 0; CPU 499m). Jadi *pod* bekerja penuh atas
    permintaan yang kliennya sudah pergi.
  - H3 *auth spike*: 52.611 sukses vs 9.708 *timeout*. Konfigurasi yang menambah *pod* lolos dari keruntuhan; yang tidak
    menambah tidak lolos.
  - *Ladder auth* dengan K = 22: pada 150 req/s *goodput* 1,08 req/s (99,3% gagal) tanpa tanda "buta"; "buta" baru di
    200 req/s (`ladders.md`; Part 21 F13). Aturan λ_runtuh = "buta" memberi 200, sehingga r = 1,9 dan λp = 152 berada di
    atas titik runtuh *goodput* 150.
  - *Shipping* tidak terkena: CPU 115m pada C ≪ *limit*, *in-flight* mencapai K (47 pada K = 48), dan *shedding* bekerja.
- **Akibat.**
  1. Strata *auth spike* dapat degeneratif di GKE (kind: B1 0,99; B2 0,95; K1 0,996; H2p 0,198; H3 0,189). Keluaran
     lalu ditentukan oleh kapan sistem lolos dari keadaan runtuh dan oleh perlombaan antara keputusan pertama HPA dan
     kebutaan *scrape* (F20), bukan oleh jenis sinyal atau mekanisme.
  2. Bacaan S *auth* (Hipotesis 1) dan E *auth* (Hipotesis 2) menjadi rapuh. Di kind E *auth* = 0,81 (sebelum
     `ignoreNullValues: "false"`). Satu bacaan "mekanisme > sinyal" di *auth* sudah membuat Hipotesis 2 "berlawanan"
     (§19.4.2; `k2_stats.h2_verdict`), jadi putusan dapat dibalik oleh artefak keruntuhan.
  3. B2 *auth* bimodal (0,0x atau 0,9x), sehingga aturan pergeseran B2 memicu henti sesi (M-5).
  4. Ekor berat menambah varians dan menggeser bentuk sebaran dari proksi K1 yang dipakai cek ukuran uji (cek 13).
  5. Kriteria terima K ("*goodput* bertahan ≥ C_SLO pada langkah di atas C_SLO", §19.3.3) diuji pada langkah *ladder* yang
     dimulai dari jeda, bukan pada transien *spike* dari λ0 dengan riwayat beban, dan tidak menyebut sampai laju berapa.
  - Apakah ini terulang di GKE [P]: mekanismenya berlaku bila *auth* dibatasi CPU, yaitu justru prasyarat Hipotesis 1
    (cek c). Besarnya bergantung pada C_SLO GKE (F12 masih terbuka) dan pada K terhadap *pool* DB 30 (m-2).
- **Saran** (keputusan pemilik; nomor a–e dapat dipilih sebagian):
  - (a) **Langkah transien di *ladder* GKE** [B-rumus; ambang DEC]: satu *pod* λ0 → λp dengan bentuk *spike* (naik 10 s,
    tahan 5 menit), dan B2 N *pod* λ0 → λp. Lolos bila, setelah 60 s, *goodput* satu *pod* ≥ C_SLO dan fraksi buruk B2
    ≤ lantai + δ_min. Catat `node_netstat_TcpExt_ListenOverflows` dan `ListenDrops` (*collector* netstat node-exporter)
    sebagai bukti antrean tersembunyi. Biaya ±30–40 menit klaster per sesi *ladder* [H], ±US$1 per sesi pada ukuran
    dasar [H, harga §19.3.8]. Data yang sama dipakai M-1.
  - (b) **λ_runtuh = min(laju buta, laju runtuh *goodput*, termasuk transien a).** Ini membuka ulang keputusan F13
    (2026-10-22) dengan bukti mekanisme baru. Akibatnya r turun, δ_min turun, dan b_perlu naik (r = 1,9 → b_perlu 19 [H,
    `k2_sim.py power --r 1.9`]).
  - (c) Alternatif konstruk: batasi antrean tersembunyi (uvicorn `--backlog` kecil, mis. = K, atau `--limit-concurrency`,
    yang menolak dengan 503 sebelum aplikasi). Konsekuensinya, koneksi yang ditolak kernel tidak terhitung oleh penghitung
    kedatangan di dalam proses, jadi sinyal laju sebagian "jenuh" lagi (premis P3). Pilihan ini mengubah konstruk, jadi
    perlu diuji di kind lebih dulu (±½ hari laptop) dan dicatat sebagai keputusan bertanggal.
  - (d) **Aturan B2:** N ditambah syarat transien (pilot): bila fraksi buruk B2 *spike* > lantai + δ_min, N + 1 sebelum
    pembekuan. PM8 ("N + 1") sekarang tidak punya pemicu tertulis.
  - (e) Pra-registrasi syarat informatif untuk bacaan *auth*: bacaan S dan E *auth spike* hanya dibaca bila B2 dan H3
    tidak runtuh di pilot (fraksi buruk < 0,5); bila runtuh, *auth gradual* menjadi pola bacaan *auth*.
- **Bisa diperbaiki sebelum *ladder*:** a, b, d, e (teks dan rencana) ya; c memerlukan uji kind.

### K-2. Uji konfirmatori membaca S hanya dari mutu; di kind S ditentukan H2p yang menskalakan berlebih

- **Masalah.** Keluaran primer adalah fraksi permintaan buruk (P7) tanpa komponen biaya, sedangkan Hipotesis 1
  dirumuskan "laju mengungguli CPU" (§19.4.1). Konfigurasi yang menambah lebih banyak *pod* otomatis tampak lebih baik.
  Bila kesetaraan pemicu gagal pada N ≥ 2, §19.3.1 menetapkan bahwa g(N) "dilaporkan sebagai bagian paket jenis sinyal".
  Jadi S dapat negatif karena H2p kelebihan *pod*, bukan karena makna sinyal yang dihipotesiskan (CPU jenuh saat lonjakan).
- **Bukti [F, data kind; indikatif].**
  - *Shipping spike*: H2p naik ke 6 *pod* (replika-detik 2.005) vs H3 3 (1.130) dan K1 3 (1.150); fraksi buruk 0,076,
    0,090, 0,077, sehingga S = −0,0136 (Tabel 4.2, 4.3, 4.8).
  - *Shipping gradual*: H2p 4 *pod* (900 replika-detik) vs H3 3 (760); S = −0,024.
  - CPU per permintaan di k6 t 400–540 s: *ladder* satu *pod* ±4,6 ms (115m pada 25 req/s); *run* dengan 3 *pod* 5,7 ms
    (K1) dan 7,6 ms (H3); dengan 6 *pod* 8,9 ms (H2p). Jadi 1,25–1,9 × kurva *ladder*. Bacaan H2p di objek HPA 156m pada
    3 *pod* di t 251 s (1,75 × T_CPU 89m) memicu 3 → 4 → 6 *pod*.
  - Variasi antar-*run* juga besar: 3 *pod* memberi 5,7 ms pada satu *run* dan 7,6 ms pada *run* lain di blok yang sama.
  - Penyebab di kind kemungkinan sifat laptop (inti P/E, DVFS; WSL menyembunyikan pembagian inti, Part 21 §21.1) [P],
    jadi arah S kind tidak boleh dibaca sebagai prediksi. Tetapi desain tidak punya aturan bila pola yang sama muncul di
    GKE.
- **Akibat.** Putusan "berlawanan" atau "tidak terbukti" bisa terjadi karena H2p kelebihan *pod*, lalu ditulis sebagai
  "CPU mengungguli laju" (atau sebaliknya). Pertanyaan penguji yang pasti muncul: "CPU lebih baik, atau hanya lebih
  boros?" Desain tidak punya jawaban yang dipra-registrasi.
- **Saran** (teks dan kode; tanpa *run* tambahan):
  - (a) Pra-registrasi pasangan S dengan **S_R** = selisih replika-detik H2p − H3 di jendela beban (HL, interval 95%),
    yang selalu dibaca bersama putusan, dengan aturan kalimat: bila S < 0 dan interval S_R di atas 0, tulis "CPU lebih
    baik pada mutu dengan replika lebih banyak", bukan "mengungguli". Kebalikannya untuk S > 0 dan S_R < 0. Biaya: ±2 jam
    (teks + `k2_analysis.py`).
  - (b) Bila g(N) di *ladder* tetap di luar 1,10 ± 0,03 setelah aturan ukuran `sut`, klaim S ditulis "jenis sinyal
    termasuk efek g(N)", dan g(N) masuk ringkasan hasil, bukan hanya catatan.
  - (c) Tambahkan keterulangan CPU per permintaan ke dua sesi *ladder* (CPU(1,1 × L\*) antar-sesi dalam ±3%, toleransi
    yang sama dengan pemicu) dan kovariat per *run* "CPU per permintaan saat pemanasan (λ0)". Data ini sudah diekspor
    (`prom_k2_cpu_all`, `prom_k2_arrived`); yang kurang hanya aturan dan kolom analisis.
- **Bisa diperbaiki sebelum *ladder*:** c harus masuk rencana *ladder*; a dan b sebelum pembekuan.

## 3. Temuan Mayor

### M-1. Syarat informativitas dan argumen mekanisme mengabaikan jendela `rate` 1 menit

- **Masalah.** §19.3.4 (baris 451–453) menulis bahwa dengan penghitung kedatangan "pada 4 C satu *pod* langsung meminta
  5 *pod*", dan syarat informativitas §19.3.3 (baris 296–307) membandingkan min(⌈r/f⌉, 4) dengan min(⌈CPU₁(λp)/T_CPU⌉, 4)
  seolah keputusan pertama melihat nilai puncak. Kedua sinyal adalah `rate(...[1m])`. Setelah *onset*, nilainya naik
  hampir linear selama ±60 s. HPA bertindak pada evaluasi pertama setelah rasio > 1,1, saat rasio baru sedikit di atas
  ambang. Untuk H3 rasio pada evaluasi itu berada di (1,1; 1,1 + (r − 0,2)/f × 15/60] = (1,1; 1,63] pada r = 1,9, sehingga
  ⌈·⌉ = 2; batas atas itu ≤ 2 untuk setiap r ≤ 3,08 [H]. CPU berperilaku sama bila CPU naik sebanding beban. Perbedaan kedua sinyal baru muncul di keputusan kedua dan seterusnya, dan bergantung
  pada laju naik kedua sinyal, visibilitas *pod* baru (M-2), dan g(N) (K-2), bukan pada ⌈r/f⌉.
- **Bukti [F, `hpa-timeline.jsonl` kind].** *Shipping spike*: `desired` pertama > 1 pada k6 t 161 s (H2p), 173 s (H3),
  162 s (K1); ketiganya 1 → 2 → 3. Syarat informativitas kind "3 vs 2 → informatif" (`calibration.json`), tetapi H2p
  mencapai 3 *pod* lebih dulu daripada H3. Masukan CPU₁(λp) berasal dari langkah *ladder* terdekat (40 req/s, K = 48):
  141m = 1,58 × T_CPU. Di *run* (K = 25) *pod* tunggal H2p mencapai 249m = 2,8 × T_CPU, jadi ⌈·⌉ = 3, sama dengan laju.
- **Akibat.** Syarat dapat lolos padahal kontras tidak membedakan keputusan HPA; arah S > 0 tidak lagi diturunkan dari
  model yang benar; dan b_perlu dihitung untuk efek δ_min yang mungkin tidak tercapai.
- **Saran.**
  - (a) Ganti atau lengkapi syarat dengan emulasi HPA offline (*replay*): deret `rate` dan CPU satu *pod* dari langkah
    transien K-1 (a) dimasukkan ke algoritma HPA (toleransi 0,1, batas *scale-up*, *pod* siap ±18 s, penyaring Ready).
    Lintasan replika kedua sinyal 0–120 s setelah *onset* dibandingkan; "informatif" bila berbeda ≥ 1 *pod* selama ≥ 15 s
    [DEC]. Biaya: skrip ±1 hari lokal; data dari K-1 (a).
  - (b) CPU₁(λp) diinterpolasi pada K final (M-4), bukan diambil dari langkah terdekat.
  - (c) Kalimat §19.3.4 dikoreksi ("rasio per ronde tidak dibatasi, tetapi naik dalam jendela 1 menit seperti CPU").
- **Bisa diperbaiki sebelum *ladder*:** a (rencana dan skrip) dan c ya; b di kode.

### M-2. Penyaring Ready membuat H2p melihat *pod* baru ±40 s lebih lambat daripada H3

- **Masalah.** §19.4.6 (baris 1178) menilai perlakuan *pod* baru H2p dan H3 "serupa dalam arti fungsi [P; dicek di
  kind]". Penghitung `http_requests_shed_total` tanpa label sudah ada sejak *pod* hidup, jadi deret kedatangan *pod* baru
  muncul tidak lama setelah *pod* Ready. Deret H2p disaring "Ready ≥ 60 s" (`prometheus-values.yaml:164-170`). Dalam
  selang di antaranya, H2p menganggap *pod* baru "tanpa metrik" (0 saat *scale-up*, sebesar target saat *scale-down*),
  sedangkan H3 sudah membaca laju parsialnya.
- **Bukti [F, data kind].** *Pod* baru masuk deret kedatangan +4 … +31 s setelah Ready (nilai > 0 pada +20 … +46 s) dan
  masuk deret H2p +64 … +78 s setelah Ready, di semua *run* H2p, H3, dan K1 kedua layanan.
- **Akibat.** S memuat selisih visibilitas ±40 s di setiap langkah *scale-up*, sebuah komponen yang bukan "makna sinyal".
  Penyaring itu sendiri berdasar (meniru HPA CPU standar; §19.3.1), tetapi paketnya belum ditulis.
- **Saran.** Tulis sebagai baris tersendiri di §19.4.6 dan BAB 3; tambahkan kovariat per *run* "waktu masuk deret per *pod*
  per konfigurasi" (dari ekspor yang sudah ada; tanpa biaya). Penyaring yang sama untuk H3 tidak disarankan, karena K1
  menjumlahkan deret yang sama sehingga laju *pod* baru akan hilang dari total dan E ikut berubah.
- **Bisa diperbaiki sebelum *ladder*:** ya (teks dan analisis).

### M-3. Bacaan Hipotesis 2 bertanda, bukan besaran; dayanya rendah pada δ_min

- **Masalah.** §19.4.2 (baris 1117–1120) dan `k2_stats.py:149-161`: "sinyal > mekanisme" menuntut batas bawah S
  > max(|E|), jadi S harus positif, sedangkan "mekanisme > sinyal" memakai |S|. Rumusan proposal ("kontribusi yang lebih
  besar") menyangkut besaran. Bila S sangat negatif (arah yang terlihat di kind) dan E ≈ 0, putusan tetap "tidak tegas".
- **Bukti [H, simulasi; Lampiran A.3].** Dengan E = 0, SD S 0,024, SD E 0,018 (proksi K1), dan korelasi lewat H3 yang sama:
  - S = −0,024: P("sinyal > mekanisme") = 0 pada definisi sekarang, vs 0,15 (b = 10) dan 0,63 (b = 22) pada versi besaran.
  - S = δ_min = 0,017: 0,04 (b = 10), 0,14 (b = 18), 0,20 (b = 22).
  - S = 0,034 (2 δ_min): 0,50 / 0,91 / 0,96.
- **Akibat.** Hipotesis 2 hampir pasti "tidak tegas" kecuali |S| ≳ 2 δ_min, dan arah negatif tidak pernah terbaca sebagai
  "sinyal > mekanisme" walau besarnya jauh melampaui E.
- **Saran.** Definisi besaran: interval S tidak memuat 0 dan min|S| di interval > max|E| di interval; arah S dilaporkan
  terpisah. Tulis di muka bahwa bacaan ini hanya informatif bila |S| ≳ 2 δ_min. Biaya ±1 jam (teks + kode + uji).
- **Bisa diperbaiki sebelum *ladder*:** ya; wajib sebelum pembekuan.

### M-4. Akar semua angka (C_SLO, λ_runtuh, CPU₁(λp)) belum punya aturan yang dapat dijalankan dan ditegakkan

- **Masalah.**
  - §19.3.3 (baris 408) menetapkan "3 ulangan per langkah" di sekitar C_SLO, tetapi tidak menulis cara tiga ulangan itu
    memutuskan "memenuhi SLO" (ketiganya lolos? median? p95 gabungan?). Ini BB tanpa label, yang protokol larang masuk
    register.
  - `k2_analysis.py calibrate` (baris 775–788) menggabungkan *ladder* dengan mengambil *ladder* terakhir untuk laju yang
    diukur dua kali, tanpa menggabungkan ulangan. `derive` (baris 691–692) mengambil C_SLO = laju lolos tertinggi walau
    langkah di bawahnya gagal.
  - Tidak ada penjaga bahwa λ_runtuh, c_tolak, dan CPU₁(λp) diukur pada K final. Kind: `calibration.json` menurunkan
    K = 25 / 80, tetapi angkanya berasal dari *ladder* dengan K = 48 / 22. Akibatnya *auth* sudah buta di λp = 152 pada
    K = 80, padahal λ_runtuh pada K = 22 adalah 200 (F21).
- **Akibat.** C_SLO menentukan L\*, T_CPU, λ0, λp, K, r, δ_min, dan b. Aturan yang ambigu berarti keputusan diambil setelah
  melihat angka, yaitu kesalahan K1 "aturan diputuskan setelah data".
- **Saran.** Tulis aturan sebelum *ladder*, misalnya "satu langkah lolos bila ketiga ulangan lolos; C_SLO = laju lolos
  tertinggi yang semua langkah di bawahnya juga lolos" [DEC, alasan: konservatif seperti aturan "nilai lebih rendah" dua
  sesi]. Implementasikan di `calibrate`, dengan penjaga yang menolak menghitung λ_runtuh, c_tolak, atau CPU₁(λp) dari
  *ladder* yang K-nya ≠ K final. Biaya ±1 hari lokal.
- **Bisa diperbaiki sebelum *ladder*:** ya; justru harus.

### M-5. Aturan pergeseran B2 akan sering menghentikan sesi; blok yang terputus tidak punya aturan

- **Masalah.**
  - §19.3.11 butir (3) dan `k2_dq.py:284-301`: σ_B2 = SD B2 K1 sampai ada ≥ 3 nilai. B2 K1 berisi 5 *pod* (jauh di atas
    kebutuhan), sedangkan B2 K2 berisi N minimal, dekat lutut kapasitas, sehingga sebarannya hampir pasti lebih lebar.
    Part 19 sendiri menyebut SD K1 "hanya batas bawah".
  - *Runner* menghentikan sesi di tengah blok (`k2_runner.py:711-715`) dan melanjutkan blok yang sama di sesi berikutnya,
    jadi satu blok dapat terbelah antar-hari. §19.3.11 butir (2) menulis "sebelum blok berikutnya", tetapi kode berhenti
    seketika, dan tidak ada aturan untuk blok yang terputus.
- **Bukti [H, simulasi; Lampiran A.4].** Tanpa pergeseran nyata, P(≥ 1 henti palsu per strata):
  - σ sebenarnya = σ_K1: 0,09 (b = 10) dan 0,12 (b = 22). Untuk empat strata ±0,31 per kampanye.
  - σ = 2 × σ_K1: 0,69 / 0,77; σ = 3 × σ_K1: 0,91 / 0,94.
  - Setiap henti berarti *ladder* ringkas dan mulai ulang manual. K-1 menambah kemungkinan B2 *auth* bimodal.
- **Saran.**
  - σ_B2 dari ulangan B2 pada N final di *ladder* (atau B2 dua kali di pilot), dengan faktor batas atas yang ditulis.
  - Pergeseran menjadi penanda, dan sesi baru berhenti bila `lscpu` atau *ladder* ringkas mengonfirmasi perubahan
    kapasitas.
  - Blok yang terputus diulang utuh di sesi berikutnya. Kode disamakan dengan "sebelum blok berikutnya".
  - Biaya: teks + ±½ hari kode.
- **Bisa diperbaiki sebelum *ladder*:** teks ya; σ dari *ladder* bila B2 N diukur berulang.

### M-6. *Control plane* GKE tetap di-*upgrade*; skrip tidak memasang jendela atau pengecualian pemeliharaan

- **Masalah.** §19.3.8 (baris 857–862) menulis "versi Kubernetes statis tanpa *release channel* dan tanpa *auto-upgrade
  node*". Dokumentasi GKE: "Cluster control planes are always upgraded on a regular basis", dan menurut halaman yang sama
  pembaruan otomatis *control plane* tidak dapat dimatikan [F, *cluster upgrades*, dicek 2026-10-22]. Untuk klaster tanpa *release channel* hanya ada
  pengecualian lingkup "No upgrades", maksimum 90 hari (disarankan < 30) [F, *maintenance windows and exclusions*, dicek
  2026-10-22]. `create-cluster.sh` tidak memasang keduanya.
- **Akibat.** *Controller* HPA berada di *control plane*. *Upgrade patch* di tengah kampanye (±1–1,5 bulan) mengubah versi
  perlakuan; bila jatuh di tengah *run*, *run* itu tercemar tanpa DQ yang menangkapnya. `versions.json` mencatat versi
  server per *run* [F, `k2_runner.py` `versions()`], dan aturan "versi berubah → sesi baru" sudah ada, jadi yang kurang
  adalah pencegahan dan deteksi di dalam *run*.
- **Saran.** Pasang jendela pemeliharaan di luar jam sesi dan pengecualian "No upgrades" yang mencakup *ladder* sampai
  kampanye (dibagi bila > 90 hari). Tambahkan cek per *run*: versi server sama di awal dan akhir *run* (gagal = ulang).
  Teks §19.3.8 diganti "versi *node* statis; *control plane* dijaga dengan pengecualian pemeliharaan". Biaya: nol uang,
  ±1 jam.
- **Bisa diperbaiki sebelum *ladder*:** ya (skrip pembuatan klaster).

## 4. Temuan Minor

| # | Temuan | Bukti | Akibat | Saran (biaya) | Sebelum *ladder*? |
|---|---|---|---|---|---|
| m-1 | *Login* menulis ke *auth-db*, bertentangan dengan §19.3.10 ("*Login* dan `/me` *auth* hanya membaca *auth-db* … tidak ada beban tulis") | `auth_service.py:93-100`: setiap *login* menyisipkan baris `sessions` + *commit* [F]; ±30% permintaan *auth* adalah *login* | tabel tumbuh di dalam sesi (puluhan ribu baris per *run auth spike* pada laju kind [H]); *autovacuum* dan *checkpoint* acak; tabel kembali kosong bila *pod* `emptyDir` mulai ulang (beda antar-sesi) | `TRUNCATE sessions` di langkah *reset* atau catat jumlah baris per *run*; koreksi kalimat (±1 jam) | ya |
| m-2 | Konkurensi *auth* bergantung pada ukuran *node* dan *pool* DB | `asyncio.to_thread` memakai *executor* bawaan `min(32, os.cpu_count() + 4)` [F, dokumentasi Python 3.11, dicek 2026-10-22]; `os.cpu_count()` di kontainer = vCPU *node*: 12 (n2d-standard-8), 20 (-16), 28 (kind); *pool* DB 30 (`main.py:64`) | aturan naik ukuran `sut` diam-diam mengubah konkurensi bcrypt *auth*; K > 30 (bila C_SLO > 30) menambah antrean *pool* di dalam *pod* (K-1) | jumlah *thread* dikunci lewat env atau dicatat; tulis hubungan K vs *pool* di §19.3.3 (±2 jam) | ya |
| m-3 | *Bootstrap* VM *runner* akan gagal diam-diam | `runner-vm.sh:22-23`: `apt-get install … gke-gcloud-auth-plugin kubectl` tanpa repositori apt Google, ditutup `\|\| true`; apakah *snap* menyediakan keduanya [BD]; `kubectl` tidak dikunci versinya; e2-micro belum pernah diuji kering (§19.3.8 menyebut "uji kering gerbang 3") | *runner* berhenti di panggilan `kubectl` pertama; *watcher* 3–4 panggilan `kubectl` tiap 5 s pada 0,25 vCPU berkelanjutan dapat tertinggal | uji di hari pertama gerbang 4 (±1 jam, biaya *free tier*); `kubectl` 1.35.x dikunci; ukur jeda *watcher* | ya (kode); uji di *cloud* |
| m-4 | *Pre-pull* hilang setelah *pool* dinaikkan dari 0 | `scale-pools.sh up` membuat VM baru (disk *boot* baru); `run-campaign-vm.sh` dan §21.4 tidak memuat `prepull.sh`; cek "*event* `Pulling` per *run*" (§19.3.10) tidak diimplementasikan (*event* hanya diekspor) | *pod scale-up* menarik *image* dari *registry*, waktu siap berubah antar-sesi | urutan baku *up* → `prepull.sh` → *run*; DQ atau cek `Pulling` (±2 jam) | ya |
| m-5 | Profil HPA dan periode hitung ulang GKE tidak dikunci | dokumentasi GKE: profil Performance aktif bawaan "on all clusters that meet the requirements", isinya tidak dijelaskan; periode hitung ulang "might become longer than the standard 15 seconds" bila latensi metrik > ±50 ms [F, dicek 2026-10-22]; `create-cluster.sh` tidak memasang `--hpa-profile` | latensi *adapter* vs KEDA dapat mengubah periode HPA H3 vs K1 (komponen E yang belum tertulis) | pasang profil eksplisit dan catat; ukur periode HPA per konfigurasi dari *watcher* (±1 jam) | ya |
| m-6 | λ_runtuh yang tidak tercapai diganti puncak *ladder* tanpa aturan tertulis | `k2_analysis.py:800`; kind: *shipping* puncak 60 req/s (2,4 × C) → r = 1,9 → b_perlu 19 [H] | r ditentukan oleh batas *ladder* yang kebetulan | sensor hanya boleh setelah *grid* mencapai 6 × C (§19.3.5 d); tulis aturannya (±30 menit) | ya |
| m-7 | Jenis akun GCP (rincian di catatan privat pemilik) | resmi: pada jenis akun uji coba GCP tidak dapat "Request a quota increase", dan kredit tetap berlaku setelah *upgrade* tetapi "must be consumed within the original 90 days" [F, dicek 2026-10-22]; batas 8 vCPU hanya dari laporan komunitas [BD] | desain 16 vCPU (+2 VM) kemungkinan besar butuh *upgrade* akun; anggaran GCP hanya memberi peringatan, tidak menghentikan biaya | rencanakan *upgrade* sebagai langkah, bukan cadangan; tanggal kedaluwarsa kredit masuk b_kalender; batas biaya dijaga manual | ya |
| m-8 | Acuan model CPU dibuat dari *run* kampanye pertama, bukan *ladder* | `k2_dq.py:270-276` vs §19.3.11 butir (2) | perubahan perangkat keras antara *ladder* dan kampanye tidak terdeteksi | salin `cpu-info.json` *ladder* sebagai acuan (±30 menit) | ya |
| m-9 | Urutan putusan Hipotesis 1 ambigu | §19.4.1: *shipping* "tidak dapat disimpulkan" + *auth* "tidak kompetitif" cocok dengan dua putusan; kode memilih "tidak dapat disimpulkan" (`k2_stats.py:164-175`) | putusan bergantung pada urutan kode, bukan teks | tulis urutannya di §19.4.1 (±15 menit) | ya |
| m-10 | Pilot 1 blok tidak dapat "mengonfirmasi kasar bentuk sebaran" | §19.3.6 (baris 597), §19.4.8: 4 nilai S dari 1 *run* per sel; margin ukuran uji ≈ 0 (0,0297–0,0300 vs 0,03; galat Monte Carlo ±0,0004 pada 200.000 ulangan [H]) | janji yang tidak dapat ditepati di naskah | hapus klaim atau tulis pemicu pergantian uji yang dapat diamati; uji tanda dilaporkan sebagai sensitivitas (±30 menit) | ya |
| m-11 | Artefak analisis kind tertinggal dari kode | `ladders.md` menulis p95 "—", kode sekarang "∞" (setelah F22); laporan lain identik saat diulang (Lampiran A.2) | kosmetik; arah S kind juga tidak boleh dikutip (K-2) | jalankan ulang bila dipakai | — |
| m-12 | Peluang putusan Hipotesis 1 "didukung" kecil dan belum ditulis | pada S *shipping* = δ_min dan S *auth* = 0 (SD 0,033): P ≈ 0,49 × 0,29 ≈ 0,14 (b = 10), ≈ 0,86 × 0,59 ≈ 0,51 (b = 22) [H, Lampiran A.3] | hasil "didukung sebagian" paling mungkin; perlu disampaikan di muka | tulis peluang ini di §19.3.7 (±15 menit) | ya |

## 5. Ringkasan per temuan

| # | Tingkat | Inti | Sebelum *ladder*? | Biaya perbaikan [H] | Gerbang |
|---|---|---|---|---|---|
| K-1 | Kritis | keruntuhan metastabil *auth* tak terlihat oleh K | a, b, d, e ya; c butuh kind | teks ±½ hari; *ladder* +30–40 menit klaster per sesi (±US$1); c ±½ hari kind | 1, 2, 4 |
| K-2 | Kritis | S dibaca tanpa biaya; H2p berlebih *pod* | c ya; a, b sebelum pembekuan | ±½ hari teks + kode | 1, 5 |
| M-1 | Mayor | syarat informativitas statis | ya | ±1 hari skrip | 1, 2 |
| M-2 | Mayor | visibilitas *pod* baru H2p vs H3 | ya | ±2 jam | 1 |
| M-3 | Mayor | bacaan Hipotesis 2 bertanda | ya | ±1 jam | 5 |
| M-4 | Mayor | aturan C_SLO 3 ulangan; K final | ya | ±1 hari | 2 |
| M-5 | Mayor | henti palsu B2; blok terputus | teks ya | ±½ hari | 5, 7 |
| M-6 | Mayor | *upgrade control plane* GKE | ya | ±1 jam | 1, 7 |
| m-1 – m-12 | Minor | lihat §4 | hampir semua ya | total ±1–1,5 hari | 1, 2, 5, 7 |

## 6. Yang sudah dicek dan tidak bermasalah

- **Statistik beku = §19.4.8.** `k2_stats.py` dibaca utuh: Wilcoxon *signed-rank* eksak (nol dibuang, *midrank*,
  distribusi eksak dengan pemrograman dinamis), aturan p minimum (n ≥ 6), HL dengan interval eksak, uji tanda dengan
  interval statistik urutan, lima tingkat putusan pada δ_min, ½ × dan 2 × δ_min, bacaan *auth*, putusan Hipotesis 1–2.
  `run_tests.py`: **24/24 lolos** (2026-10-22), termasuk uji silang dengan scipy.
- **Laporan dapat direproduksi.** `k2_analysis.py ladder|calibrate|report` dijalankan ulang pada salinan data kind di
  *scratchpad*: `calibration.json` identik; `tables.md` identik kecuali bagian *ladder* yang ikut perbaikan F22 (m-11).
- **Aturan b.** `k2_sim.py power --r 1.9`: δ_min 0,017, daya pada b = 10 0,49, b_perlu 19. Konsisten dengan tabel §19.3.7.
- **DQ1–DQ7 dan henti sesi.** Kode sama dengan §19.3.11. "Dua kali berturut-turut" benar karena status *run* dicatat
  sebelum aturan dicek (`k2_runner.py:700-701`). DQ4 menerima *pod mirror* (F24).
- **Deret sinyal.** Kedatangan = dilayani + ditolak lewat `or` (label berbeda, jadi keduanya tetap ada). Penghitung tolak
  tanpa label ada sejak *pod* mulai. `/metrics`, `/ready`, dan `/health` tidak dihitung dan tidak di-*shed*. Deret H2p
  hanya memuat kontainer layanan (tanpa *pause* dan *cgroup pod*). KEDA menjumlahkan deret yang sama dengan
  `AverageValue`. `ignoreNullValues: "false"` dan `useCachedMetrics: false` ada di templat.
- **Randomisasi.** Urutan blok dan konfigurasi diacak dengan *seed* tercatat; tunda U(0, 15) s per *run* tercatat;
  *run* ulang di akhir blok dengan posisi tercatat.
- **Pengukuran CPU K1** (untuk F12): kueri K1 per kontainer `container="auth-service"`, satu deret, tanpa hitung ganda
  (`prom_cpu_usage.json`); `ENVIRONMENT=production` di K1 dan K2, jadi `echo` SQL bukan penyebab. F12 tetap [BD].
- **Versi per *run*.** `versions()` mencatat versi server (`kubectl version`), *node*, *image* dan *digest*, *build*
  Prometheus, serta grup aturan dan intervalnya.
- **Hitungan biaya dan kuota.** SSD 4 × 100 + 10 = 410 GB, `N2D_CPUS` 16 / 28, dan jam *node* per b (20 *run* × ±18,5
  menit ≈ 6,2 jam + *overhead*) konsisten. Teks *free tier* GKE ("One free Autopilot or zonal Standard cluster per
  month", hanya biaya klaster) dan e2-micro di us-central1 cocok dengan halaman resmi [F, dicek 2026-10-22]. Harga per jam
  tidak dicek ulang.
- **δ_min.** (1 − 1/r) × 15 / 420 pada r = 1,9 = 0,0169, sama dengan `calibration.json`.
- **Tanpa perintah `az`** di `scripts/k2` dan `infrastructure/k2` (`grep`).

## 7. Yang hanya dapat diuji di *cloud* dan belum punya cek terjadwal

| Hal | Kenapa penting | Usulan cek (tempat) |
|---|---|---|
| Antrean *accept* kernel saat transien (K-1) | menentukan apakah *auth spike* informatif | langkah transien + `ListenOverflows` (*ladder*) |
| Versi *control plane* stabil selama sesi (M-6) | versi perlakuan | versi server awal = akhir per *run* (otomatis) |
| Periode hitung ulang HPA terkelola GKE dan toleransi 0,1 (*flag controller* tidak terlihat) | δ_min memakai 15 s; pemicu memakai 1,1 | jeda antar-perubahan `currentMetrics` per konfigurasi; rasio saat *scale-up* pertama (*ladder*) |
| Profil HPA GKE (m-5) | latensi metrik H3 vs K1 | catat profil; ukur latensi kueri *adapter* dan KEDA (*ladder*) |
| `os.cpu_count()` di *pod* GKE (m-2) | konkurensi *auth* | satu `kubectl exec` (gerbang 1) |
| Kapasitas VM e2-micro (m-3) | *watcher* dan ekspor | jeda *watcher* dan memori pada *run* pertama (gerbang 4) |
| *Pre-pull* setelah *scale up* (m-4) | waktu siap *pod* | *event* `Pulling` per *run* |
| Pertumbuhan tabel `sessions` dan CPU `deps` (m-1) | beban *auth-db* | jumlah baris per *run*; cek 19 diperluas |
| Keterulangan CPU per permintaan antar-sesi (K-2 c) | kesetaraan pemicu H2p | CPU(1,1 × L\*) di kedua sesi *ladder* |

## 8. Pemetaan ke tinjauan lama (fase 2)

Dibaca setelah §1–§7 selesai: `19-review-redteam-k1-diperbaiki-v0.5.md`, `19-review-redteam-k1-diperbaiki-v0.6.1.md`,
`17-review-redteam-ringan-v0.md`, ringkasan pemetaannya di Part 19 §19.8, §19.11, §19.12.1, dan catatan serah-terima
tinjauan K2-ringan. Fase 2 tidak menambah temuan baru; tidak ada temuan fase 1 yang ternyata sudah ditutup desain.

| Temuan ini | Hubungan dengan tinjauan lama | Status |
|---|---|---|
| K-1 | Part 17 K-1 (biaya menolak) dan v0.6.1 C-1 ("keruntuhan metastabil" hanya sebagai bentuk sebaran) menyentuh topiknya; Part 21 F13 dan F21 mencatat gejalanya, dan F13 diputuskan "aturan tetap" | **baru (mekanisme)**: antrean *backlog* di luar K dan kerja sia-sia tidak pernah disebut; membuka ulang F13 dengan bukti |
| K-2 | v0.5 K-1 (kesetaraan pemicu pada N *pod*) melahirkan aturan g(N); v0.5 m-5 (klaim efisiensi "selama jendela beban") | **baru**: S buta biaya, dan bukti kind bahwa g(N) membalik arah S |
| M-1 | v0.6.1 M-3 melahirkan syarat informativitas ⌈r/f⌉ vs ⌈CPU/T⌉; v0.6.1 §3 baris 18 (jendela `rate` 1 menit hanya catatan sensitivitas) | **baru (memperluas)**: model statis M-3 tidak memuat ramp jendela 1 menit; data kind membantahnya |
| M-2 | v0.5 M-2 (H2 → H2p berbeda perlakuan *pod* baru) → perbaikan penyaring Ready | **baru (akibat perbaikan lama)**: setelah H2 dihapus, asimetri pindah ke H2p → H3 |
| M-3 | v0.5 M-4 dan v0.6.1 C-1 (aturan Hipotesis 2) → bacaan interval | **baru**: arah vs besaran tidak pernah diangkat |
| M-4 | v0.6.1 m-2 ("≥ 2–3 ulangan" tanpa angka) → "3 ulangan"; v0.6.1 M-6 dan M-7 (konvergensi K, dua sesi); Part 21 F21 | **mengulang sebagian**: jumlah ulangan diputuskan, aturan gabungnya tidak; K final tidak ditegakkan di kode |
| M-5 | v0.5 M-6 (aturan pergeseran B2) dan v0.6.1 §3 baris 17 (σ dari 5 *run* K1, B2 5 *pod*; "perbarui dengan σ pilot") | **mengulang**, kini dengan peluang henti palsu terhitung; blok terputus **baru** |
| M-6 | Part 17 m-1 ("kunci *patch*" di AKS) | **baru untuk GKE** |
| m-1, m-2, m-3, m-4, m-5, m-8, m-12 | — | baru |
| m-6 | v0.6.1 M-7 (λ_runtuh *shipping* tidak pasti) | memperluas (sensor) |
| m-7 | catatan privat pemilik (jenis akun) dan cek 20 | sudah ditangani sebagian; fakta resmi ditambah |
| m-9, m-10 | v0.6.1 C-1 (cek ukuran uji) | memperluas |

**Yang saya pertimbangkan tetapi sudah ditutup desain:** toleransi per HPA (cek 6), fase siklus HPA (tunda acak, v0.5
N-1), penyaring *handler* (v0.6.1 M-1), deret aturan yang sama untuk H2p/H3/K1 (v0.6.1 M-2), *steal* sebagai kovariat
(v0.6.1 m-3), `ScalingLimited` hanya `TooManyReplicas` (v0.5 M-5), isolasi `deps` (v0.5 M-10).

## 9. Pertanyaan penguji yang kemungkinan muncul

1. "Pada *auth spike*, apakah Anda mengukur *autoscaler* atau mengukur keruntuhan metastabil?" (K-1)
2. "S negatif: CPU lebih baik, atau CPU memakai *pod* lebih banyak?" (K-2)
3. "Kenapa keputusan pertama kedua sinyal sama, padahal argumen Anda kedatangan langsung meminta ⌈r/f⌉?" (M-1)
4. "Bagaimana Hipotesis 2 dapat didukung bila S negatif tetapi jauh lebih besar dari E?" (M-3)
5. "Apakah versi *controller* HPA sama di semua *run*?" (M-6)

## Lampiran A. Hitungan, perintah, dan keluaran

**A.1 Uji.** `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py` → `24/24 passed` (2026-10-22).

**A.2 Analisis ulang.** Data kind disalin ke *scratchpad* (cache dihapus), lalu `k2_analysis.py ladder`, `calibrate`, dan
`report` dijalankan. `calibration.json` sama; `tables.md` sama kecuali tabel *ladder* (p95 "—" → "∞").

**A.3 Simulasi bacaan** (skrip `sim_review.py` di *scratchpad* sesi, memakai `k2_stats.py` apa adanya; 4.000 ulangan per
sel; selisih normal; S dan E berkorelasi lewat H3 yang sama: SD H3 0,012, SD S 0,024, SD E 0,018 = proksi K1 *shipping
spike* dari `k2_sim.py k1-proxy`).

| b | S | P("sinyal > mekanisme"), definisi sekarang | versi besaran |
|---|---|---|---|
| 10 | 0,017 / 0,024 / 0,034 / 0,050 | 0,04 / 0,15 / 0,50 / 0,94 | sama |
| 18 | 0,017 / 0,024 / 0,034 | 0,14 / 0,48 / 0,91 | sama |
| 22 | 0,017 / 0,024 / 0,034 | 0,20 / 0,63 / 0,96 | sama |
| 10 / 22 | −0,024 | 0 / 0 | 0,15 / 0,63 |

Bacaan *auth* pada S *auth* = 0 (SD 0,033, proksi K1 *spike*): P("kompetitif") 0,29 / 0,51 / 0,59 pada b = 10 / 18 / 22
dengan δ_min 0,0169; 0,52 / 0,81 / 0,89 dengan δ_min 0,024. Untuk *gradual* (SD 0,012) ≥ 0,97. Tingkat putusan *shipping*
(SD 0,024, δ_min 0,0169): pada S = δ_min "didukung" 0,49 (b = 10), 0,78 (b = 18), 0,86 (b = 22); pada S = 0 "tidak
terbukti" 0,46 / 0,75 / 0,83 dan "berlawanan" ≤ 0,03.

**A.4 Simulasi aturan pergeseran B2** (20.000 ulangan; 1 blok pilot; aturan persis `k2_dq.b2_drift`: median nilai
sebelumnya, σ = max(σ_K1, SD sebelumnya) bila ≥ 3 nilai, ambang 3σ; tanpa pergeseran nyata). Hasil sama untuk ketiga σ_K1
(0,00357; 0,00152; 0,00076) karena aturannya invarian skala.

| σ sebenarnya | P(≥ 1 henti), b = 10 | rata-rata henti, b = 10 | P(≥ 1 henti), b = 22 |
|---|---|---|---|
| 1 × σ_K1 | 0,09 | 0,09 | 0,12 |
| 2 × σ_K1 | 0,69 | 0,81 | 0,77 |
| 3 × σ_K1 | 0,91 | 1,26 | 0,94 |
| 5 × σ_K1 | 0,99 | 1,69 | 0,99 |

**A.5 Ekstraksi data kind** (skrip `newpod.py`, `tl.py` di *scratchpad*; membaca `hpa-timeline.jsonl`,
`pod-timeline.jsonl`, `prom_*.json`, dan k6 mentah lewat `k2_raw`).

- Lintasan HPA *shipping spike* (k6 t, `desired`): H2p 161 s → 2, 176 s → 3, 251 s → 4, 266 s → 6; H3 173 s → 2,
  203 s → 3; K1 162 s → 2, 192 s → 3.
- Masuk deret setelah Ready: kedatangan +4 … +31 s (nilai > 0 +20 … +46 s); H2p +64 … +78 s.
- CPU per permintaan k6 t 400–540 s: K1 *shipping spike* 272m / 47,5 req/s = 5,73 ms; H3 361m → 7,61 ms; H2p (6 *pod*)
  421m → 8,89 ms; *ladder* satu *pod* 115m / 25 req/s = 4,6 ms.
- *Auth spike*, k6 t 130–540 s, hitungan status: B1 {0: 61.696; 200: 624}; B2 {0: 46.688; 200: 15.632}; H3 {200: 52.611;
  0: 9.708}. Laju server B1 per *handler* (t 200–540 s): `/auth/me` 2xx 106,1; `/auth/login` 2xx 11,4 dan 4xx 34,5 req/s.
- b_perlu pada r = 1,9: `k2_sim.py power --r 1.9` → 19 (daya 0,81).
- Galat Monte Carlo ukuran uji pada 200.000 ulangan: √(0,03 × 0,97 / 200.000) ≈ 0,0004.

## Lampiran B. Dokumentasi yang dicek (2026-10-22)

| Sumber | Yang dikutip |
|---|---|
| Google Cloud, *Free cloud features* (`docs.cloud.google.com/free/docs/free-cloud-features`) | pembatasan akun uji coba (tidak dapat "Request a quota increase"); kredit setelah *upgrade* "must be consumed within the original 90 days"; *free tier* GKE dan e2-micro. Halaman tidak menyebut batas 8 vCPU; batas itu hanya dari laporan komunitas (`discuss.google.dev`, "Unable to Increase Compute Engine API CPUs Quota Above 8…") [BD] |
| GKE, *Cluster upgrades* | "Cluster control planes are always upgraded on a regular basis"; tidak dapat dimatikan |
| GKE, *Maintenance windows and exclusions* | klaster tanpa *release channel* hanya punya lingkup "No upgrades"; maksimum 90 hari (disarankan < 30) |
| GKE, *Horizontal Pod autoscaling* (konsep) | profil Performance aktif bawaan; periode hitung ulang dapat > 15 s bila latensi metrik > ±50 ms |
| uvicorn, *Settings* (`uvicorn.dev/settings`) | `--backlog` bawaan 2048 ("TCP accept queue"); `--limit-concurrency` menolak dengan 503 |
| Python 3.11, `concurrent.futures` | *max_workers* bawaan `min(32, os.cpu_count() + 4)` |

Tidak dicek ulang: harga per jam N2D, perilaku `ignoreNullValues` dan `--metrics-max-age` (Part 21 sudah mengutip
dokumentasi dan kode), dan kode `replica_calculator.go` (dicek di tinjauan v0.5).

## Lampiran C. Berkas yang dibaca

Fase 1: `~/.claude/CLAUDE.md`; Part 19 seluruhnya kecuali §19.11 dan §19.12.1; Part 21; `scripts/k2/k2_stats.py`,
`k2_dq.py`, `k2_raw.py`, `k2_runner.py` (bagian *run*, rencana, *watcher*, versi), `k2_analysis.py` (inferensi, *ladder*,
*calibrate*), `k2_sim.py` (kepala dan K1); `scripts/k2/gke/*.sh`, `install-stack.sh`; `infrastructure/k2/helm/*.yaml`,
`templates/*.yaml`, `versions.env`, `k2-config.gke.example.json`; `bulkhead.py`, `shipping_handler.py`,
`admission_control.py` (*shipping*), `auth-service/app/main.py`, `auth_service.py`, `password.py`, kedua `Dockerfile`;
data kind (`analysis/`, `runs/*`); manifest K1 *auth*; catatan serah-terima gerbang 3 di folder catatan bersama. Fase 2:
berkas tinjauan di §8.
