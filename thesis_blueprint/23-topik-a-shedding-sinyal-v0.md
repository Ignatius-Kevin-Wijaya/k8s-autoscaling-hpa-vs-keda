# Thesis Blueprint — Part 23: Usulan desain topik A — *load shedding* × sinyal penskalaan (v0.7, DIBEKUKAN)

> Ditulis 2026-10-26 atas permintaan pemilik, sebagai tindak lanjut tinjauan independen desain K2
> ([19-review-redteam-k2-v0.8.3-desain.md](19-review-redteam-k2-v0.8.3-desain.md)) dan penelusuran literatur topik A dan B
> ([16-riset-ide-topik.md](16-riset-ide-topik.md), bagian 2026-10-26).
> - **v0.1 (2026-10-26)** menerapkan tujuh penyempurnaan atas v0; pemilik memutuskan "terapkan semua rekomendasi".
> - **v0.2 (2026-10-26)** menindaklanjuti semua temuan tinjauan independen atas v0.1
>   ([23-review-redteam-topik-a-v0.1.md](23-review-redteam-topik-a-v0.1.md), skor 5,5/10), dengan opsi yang
>   direkomendasikan tinjauan (23.16).
> - **v0.3 (2026-10-26)** menambah syarat berlaku klaim dan perluasan deskriptif atas permintaan pemilik.
> - **v0.4 (2026-10-26)** menambah laju dilayani (RM4) dan konkurensi atas permintaan pemilik.
> - **v0.5 (2026-10-27)** menindaklanjuti semua temuan tinjauan independen atas v0.4
>   ([23-review-redteam-topik-a-v0.4.md](23-review-redteam-topik-a-v0.4.md), skor 6,0/10 tanpa dimensi kecocokan
>   proposal). Pemilik: "Perbaiki semua temuan … dengan opsi yang direkomendasikan tinjauan (termasuk hapus konkurensi dan
>   persempit RM4)". Pemetaan per temuan ada di 23.17.
> - **v0.5.1 (2026-10-27)** mencatat keputusan pemilik: lingkup dibekukan, tidak ada tinjauan *red team* lagi sebelum
>   gerbang 6, syarat mulai *ladder* yang dapat dicentang, dan definisi *must-fix* gerbang 6 (23.1.1). Isi desain tidak
>   berubah.
> - **v0.5.2 (2026-10-28)** mencatat keputusan pemilik atas celah yang ditemukan saat S-L1/S-L2 ([Part 24](24-catatan-gerbang-topik-a.md)
>   §24.9): kalimat 23.6 yang hilang (RM4 rasio < 1 "berlawanan" dan "tidak dapat diputuskan"; "tidak dapat diputuskan"
>   untuk RM1, H2, RM2), DQ5 memuat jalur metrik CPU-mati (23.10), R03 "`up` = 1" dibaca harfiah, dan konfirmasi tafsiran
>   implementasi. Konfigurasi, hipotesis, sinyal, dan uji tidak berubah. S-L1 dan S-L2 tercentang (23.1.1).
> - **v0.5.3 (2026-10-29)** mencatat deviasi bertanggal atas keputusan pemilik: **platform *cloud* pindah dari GKE ke
>   Amazon EKS** (23.1.2). Yang berubah hanya lapisan platform: R21 (jalur metrik Resource menggantikan profil HPA GKE),
>   R25, R57, R58, S9, baris jalur metrik 23.5.4, langkah 0 dan 4 *ladder*, biaya 23.9, 23.12 butir 1–3, S-L3, dan S-L4.
>   Rumusan masalah, hipotesis, konfigurasi, sinyal, uji, aturan δ dan b, DQ, dan *image* tidak berubah; S-L1 dan S-L2
>   tetap tercentang ([Part 24](24-catatan-gerbang-topik-a.md) §24.13).
> - **v0.5.4 (2026-10-30)** mencatat keputusan pemilik atas pilihan implementasi EKS I-13…I-18 (Part 24 §24.13.7):
>   **satu klaster untuk semua tahap (P2)**, dengan *node group* = 0 di antara tahap, bukan klaster per tahap. Biaya 23.9
>   dan risiko 23.1.2/23.13 disesuaikan. Cek [BD] yang butuh klaster pindah ke langkah 0 *ladder* (S-L4, 23.8).
>   Perbaikan implementasi sebelum *ladder*: lembar perintah EKS, *ladder* di VM *runner*, perkakas cek 17 dan cek 6
>   (23.8 langkah 2b, 4, 6), cek langkah 0 (Part 24 §24.13.11–24.13.12). Isi desain tidak berubah.
> - **v0.5.5 (2026-10-31)** menerapkan keempat *must-fix* tinjauan independen pasca-*ladder*
>   ([23-review-redteam-topik-a-pasca-ladder.md](23-review-redteam-topik-a-pasca-ladder.md) §6). Pemilik: "Terapkan 4
>   must fix dulu". Perubahannya:
>   - **MF-1:** T_CPU dikalibrasi di setiap *node* `sut` lewat cek pemicu; batas rasio CPU masuk paket H3; kalimat RM2
>     bersyarat; HL H3 per sesi.
>   - **MF-2:** H1c "didukung (kecil)" mendapat kalimat sendiri; catatan lantai mencakup laju-mati-T.
>   - **MF-3:** rasio jenuh yang memilih baris RM4 diukur dari B1-hidup kampanye per blok penuh, dengan baris "kedua
>     sisi 1".
>   - **MF-4:** gerbang 1 (c) dan (d) dapat ditutup sebelum pilot dengan bukti yang ada.
>
>   Ini perubahan aturan sebelum gerbang 5, dicatat sebagai deviasi bertanggal (23.1.1 butir 1). Hipotesis,
>   konfigurasi, sinyal, dan uji tidak berubah. Saran lain tinjauan itu, termasuk usulan pengganti hipotesis (§10),
>   belum diputuskan. Pemetaannya di 23.18.
>
> - **v0.6 (2026-10-31)** mengganti satu hipotesis atas keputusan pemilik ("Terapkan ke Part 23"), sebagai **deviasi
>   lingkup bertanggal** (23.1.1 butir 1; 23.19):
>   - **RM2: H3 berarah → H3′ kesetaraan.** CPU dan laju setara dalam m = satu siklus HPA (fraksi buruk B1-hidup × 15 /
>     420; R61), dibaca pada interval HL 95% (TOST).
>   - **Klaim gabungan:** "urutan sinyal berbalik" menjadi satu cabang dari klaim gabungan H2 + H3′ yang semua cabangnya
>     ditulis di muka, termasuk "*shedding* menyamakan sinyal".
>   - **Aturan blok H3′:** b′_perlu = 13 pada r = 1,5 (sebelumnya 36).
>
>   Alasannya ditulis terbuka: *ladder* 2026-10-31 menurunkan λp ke 1,5 × C (N_perlu = 2), sehingga selisih berarah
>   laju vs CPU paling banyak satu siklus HPA (tinjauan pasca-*ladder* §2, §10). Konfigurasi, sinyal, keluaran primer, uji
>   RM1 dan RM4, dan aturan δ tidak berubah. H4a′ tinjauan §10.3 **tidak** diambil.
>
> - **v0.6.1 (2026-11-01)** mengganti nama H1c menjadi **H5** (hipotesis tersendiri, kontras S5) dan membetulkan
>   rujukan "H3" berarah yang tersisa menjadi H3′. Isi uji tidak berubah (23.20).
> - **v0.6.2 (2026-11-01, sesudah pilot P1)** mencatat keputusan pemilik atas hasil pilot (Part 24 §24.21–§24.22):
>   - *job* cAdvisor dengan `honor_timestamps: false` (F-P1, R20);
>   - b_H3′ = 19 dari batas atas 80% SD pilot (R47);
>   - m = 0,0290 dari pilot (R61);
>   - cek R09 dan margin SR-1 di awal setiap sesi, dengan aturan henti (R09).

>   Ini perubahan aturan sebelum gerbang 5, dicatat bertanggal (23.1.1 butir 1). Hipotesis, konfigurasi, sinyal, dan uji
>   tidak berubah.
> - **v0.7 (2026-11-01) — PEMBEKUAN GERBANG 5.** Saran tinjauan yang dijadwalkan diterapkan (23.21). 23.4–23.7, 23.11, dan
>   23.21 dibekukan, dengan *tag* `topik-a-prereg-v0.7`. Gerbang 6 dan S-L5 dilewati sebagai deviasi bertanggal (Part 24 D16,
>   D17).
>
> **Status: v0.7 DIBEKUKAN (gerbang 5 lolos 2026-11-01; gerbang 6 dan S-L5 dilewati, Part 24 §24.23).** Sebelumnya: USULAN v0.6.2, lingkup dibekukan (23.1.1) dengan dua deviasi bertanggal (platform 23.1.2; H3′ 23.19).
> Gerbang 1, 2, dan 3 lolos 2026-11-01 (23.1; Part 24 §24.19, §24.22.6; gerbang 3 lolos lagi sesudah perbaikan F-P1).
> Pilot P1 dijalankan 2026-11-01 (Part 24 §24.21). S-L5 dilewati untuk pilot sebagai deviasi bertanggal.** **2026-10-30:** *ladder* EKS dijalankan sampai langkah 2b, lalu dihentikan pemilik setelah kredit akun ternyata
> gugur. Klaster dihapus, dan P2 beralih ke P1 sebagai deviasi bertanggal (Part 24 §24.14). **2026-10-31:** langkah 2–6
> dijalankan di klaster baru pada akun baru; angkanya di 23.11.1 (Part 24 §24.16). Ini alternatif atas Part
> 19, bukan penggantinya. Keputusan memakai desain ini, mengganti judul, dan mengganti hipotesis ada pada pemilik dan
> pembimbing. Protokol eksperimen (`~/.claude/CLAUDE.md`) berlaku penuh; catatan gerbang di 23.1.
>
> **Label** sama dengan Part 19:
> - **B** berbasis (sumber disebut); **B-konv** konvensi bernama; **B-rumus** aturan berbasis yang angkanya dari
>   pengukuran; **DEC** keputusan atau usulan pemilik; **BB** = BELUM BERBASIS (cara memperolehnya ditulis).
> - **[F]** fakta dari berkas, data, atau dokumentasi; **[H]** hitungan; **[P]** pendapat; **[BD]** belum diverifikasi.
> - Menurut protokol, DEC bukan dasar: setiap DEC tanpa cek kepekaan dicatat BB. Persetujuan pemilik atas v0.5 juga bukan
>   dasar; label tiap butir tetap mengikuti dasar yang ditemukan.
>
> **Item privat.** Jenis akun, kredit, angka anggaran, dan nama pembimbing tidak ditulis; rujukannya "catatan privat
> pemilik". Biaya ditulis sebagai jam klaster dan US$ dengan harga resmi yang sudah ada di Part 22 §22.8; sejak v0.5.3
> (EKS) dengan harga resmi AWS yang dicatat di Part 24 §24.13.

## 23.0 Ringkasan

| Butir | Isi |
|---|---|
| Pertanyaan | Apakah *load shedding*, atau letak *endpoint* metrik, menentukan sinyal penskalaan mana yang andal saat beban melampaui kapasitas satu *pod*? |
| Rancangan | {tanpa *autoscaler* (B1), HPA CPU, HPA laju diterima} × *shedding* {mati, hidup}, ditambah dua konfigurasi pembanding di setiap blok penuh: **laju-mati-T** (laju diterima tanpa *shedding*, metrik dilayani di *thread* terpisah) dan **dilayani-hidup** (laju selesai, `http_requests_total`, dengan *shedding*). Satu layanan (*shipping-rate-service*, perilaku K1), satu pola (*spike*), satu tingkat beban utama, satu mesin (HPA). CPU-mati memakai metrik Resource; CPU-hidup memakai H2p K2 |
| Hipotesis | **RM1:** H1 (H1a: dengan *shedding*, HPA laju lebih baik daripada tanpa *autoscaler*; H1b: tanpa *shedding*, HPA laju setara praktis dengan tanpa *autoscaler*); H5: tanpa *shedding*, *endpoint* metrik terpisah membuat HPA laju lebih baik; H2: tanpa *shedding*, HPA CPU lebih baik daripada HPA laju. **RM2 (v0.6):** H3′, dengan *shedding*, laju dan CPU setara dalam satu siklus HPA (m) pada titik pemicu dan jalur ukur yang sama. **RM4:** H4a, bersyarat rasio jenuh: dengan *shedding*, laju diterima lebih baik daripada laju selesai (23.4) |
| Klaim utama | (1) "*Shedding* adalah prasyarat sinyal laju yang dihitung aplikasi", dengan cakupan yang ditentukan H5; (2) (v0.6) klaim gabungan H2 + H3′ dengan cabang yang ditulis di muka: "*shedding* menyamakan sinyal" bila H3′ setara, "urutan sinyal berbalik" bila laju unggul lebih dari m; (3) "pada ambang di atas plato satu *pod*, penghitung sesudah titik *shedding* tidak dapat memicu HPA" = H4a (23.6) |
| Kontras konfirmatori | semuanya membandingkan dua konfigurasi **di dalam kondisi *shedding* yang sama**, jadi efek perlindungan langsung *shedding* tidak masuk ke uji mana pun |
| Keluaran primer | fraksi permintaan buruk di jendela k6 t [120, 540) s, sama dengan K2. Keluaran mekanisme: T_cukup dan status sinyal tiga komponen (23.5.5) |
| Uji | Wilcoxon *signed-rank* eksak di dalam blok, satu sisi α = 0,025. **Tiga keluarga per rumusan masalah:** RM1 = Holm atas {H1, H5, H2}, dengan p_H1 = maks(p_H1a, p_TOST H1b); RM2 = H3′ (v0.6: kesetaraan, interval HL 95% di dalam ±m, m = satu siklus HPA, R61); RM4 = H4a. **δ = δ_min(r) = (1 − 1/r) × 15 / 420** (konvensi K2, DEC; 0,0187 pada r = 2,1, ±setengah siklus HPA pada sistem ini) untuk uji berarah dan margin H1b |
| Perluasan deskriptif | A: tingkat beban kedua λp2 = 1,5 × C (3 blok × 6 konfigurasi). B: dilayani-mati di 3 blok penuh (bacaan H4b). Tanpa uji (23.5.6). Syarat berlaku klaim di 23.13.1 |
| Ukuran | pilot 2 blok × 8 + 1 dilayani-mati (17 *run*). Kampanye: 10 blok penuh × 8 + (b_H3 − 10) blok H3 × 2 + 3 blok λp2 × 6 + 3 dilayani-mati; b_H3 = 17 pada r = 2,1 → **115 *run*** (94 konfirmatori + 21 deskriptif) (23.7, 23.5.6). **v0.6:** pada r = 1,5 (*ladder* 10-31), b_H3′ = 13 dan λp2 gugur → ±89 *run* kampanye (23.9) |
| Jam klaster | *ladder* ±5,2 jam; pilot ±5,9 jam; kampanye ±40,3 jam; **total ±51 jam** (sampai ±57 jam dengan kontinjensi) [H, 23.9]. **Sesudah *ladder* (v0.5.5–v0.6):** *ladder* terpakai ±3,2 + ±3,9 jam (dua klaster); pilot ±6,2 jam (dengan cek pemicu MF-1); kampanye ±33 jam (89 *run*) [H, 23.9] |
| Platform (v0.5.3) | Amazon EKS 1.35, **ap-south-1 (Mumbai)**, empat *managed node group* m6a (AMD EPYC Milan) di satu AZ, *node* Ubuntu 24.04, *metrics-server* dipasang sendiri (23.1.2) |
| Biaya (v0.5.3) | pemakaian ±US$26 (sampai ±US$29) pada c ≈ US$0,504 per jam klaster; biaya tetap (*control plane* EKS US$0,10 per jam tanpa *free tier*, VM *runner*, disk) ±US$8–10 bila klaster dibuat per tahap, atau ±US$53 bila klaster hidup ±3 minggu (23.9) [H]. **(v0.5.4) Dipilih: satu klaster hidup ±3 minggu (P2), total ±US$79–82** (Part 24 I-13, pemilik 2026-10-30) |
| Bandingan | K1: 180 *run*, ±62 jam AKS. K2 (Part 19): 200–720 *run* kampanye, ±100–290 jam klaster |
| BELUM BERBASIS | 4 dari 60 entri, semuanya diterima dengan cek kepekaan: R04, R33, R49, R51 (23.11). R49 dan R51 hanya menyangkut perluasan deskriptif. **2026-11-01 (SR-10):** ditambah SD proksi R47 untuk r = 1,5, ditutup di gerbang 4 dengan varians pilot |

## 23.1 Catatan gerbang

| Gerbang | Status | Yang dibutuhkan untuk desain ini |
|---|---|---|
| 1 Lembar konstruk | **LOLOS 2026-11-01** (pemilik: "Setelah semuanya sudah layak dan oke dari kamu, baru setuju dan ditutup", sesudah pemeriksaan ganda butir (a)–(g) terhadap berkas bukti; Part 24 §24.19.2) | (a) definisi status sinyal tiga komponen (23.5.5) dan buktinya di transien B1; (b) bukti bahwa saklar `MAX_INFLIGHT_REQUESTS` hanya mengubah penerimaan: penghitung diterima naik sama dengan K = 0 dan K > 0 di bawah K (uji unit + kind); (c) bukti bahwa HPA CPU Resource tetap memakai CPU *pod* yang NotReady setelah periode inisialisasi 5 menit (*pod* pertama, dilindungi R39), dan menyisihkan *pod* baru yang runtuh di dalam periode itu (dokumentasi Kubernetes + kode `replica_calculator.go` + transien B1-mati + kind; **v0.5.5, MF-4:** ditutup sebelum pilot dengan bukti ini, termasuk *run* CPU-mati kind `kinda-b02f-p6` yang menskalakan ke 5 *pod*; pilot memperhalus angka, bukan syarat gerbang); (d) besar efek perlindungan langsung *shedding* (K1: 0,996 → 0,888 fraksi buruk; transien dan pilot; **v0.5.5, MF-4:** sebelum pilot cukup transien EKS 0,991 → 0,947, kind 0,989 → 0,889, dan K1; pilot memperhalus angka, bukan syarat gerbang); (e) rumusan "mati" = tanpa *admission control* di dalam *pod*; perlindungan *readiness*/Endpoints tetap ada; (f) bukti bahwa laju selesai tidak memuat permintaan yang ditolak (*middleware* terluar; Part 08 §8.10), memuat permintaan yang kliennya sudah *timeout* dan respons 5xx, dan sama dengan laju diterima di bawah C; (g) **(v0.5)** mekanisme *endpoint* metrik: `/metrics`, `/health`, `/ready`, dan dependensi `get_shipping_service` *sync* di *threadpool* anyio (40 token) dan *event loop* yang sama, `scrape_timeout` 10 s; bukti dari kind dan *ladder* putaran 1 apakah *scrape* laju-mati-T bertahan saat *pod* runtuh |
| 2 Register parameter | **LOLOS 2026-11-01** sesudah pemeriksaan ganda dan pengisian angka *ladder* (23.11.1), dengan keputusan pemilik b_max ≥ 13 dan "Terapkan rekomendasi" (Part 24 §24.19.3–24.19.4). BB yang diterima: R04, R33, R49, R51, dan SD proksi R47 untuk r = 1,5 (ditutup di gerbang 4; kampanye tidak mulai sebelum itu) | 23.11; entri BB ditutup atau diterima dengan cek kepekaannya |
| 3 Pengembangan lokal (kind) | **LOLOS LAGI 2026-11-01** (pemilik: "Ya, tutup") sesudah cek ulang kind dengan *values* Prometheus baru (F-P1, R20): H2p / Resource 1,00 di cek pemicu, *run* CPU-hidup lolos DQ (Part 24 §24.22.6). Sebelumnya dibuka lagi karena perubahan *values*; pertama kali **LOLOS 2026-11-01** (pemilik: "Tutup sekarang"), atas cek tanpa klaster kode v0.6.1: *runner*, templat, dan *values* tidak berubah sejak kind; *pipeline* analisis baru jalan ujung ke ujung pada data kind dan EKS; uji 79/79 (Part 24 §24.19.1). Perubahan *runner*, templat, atau *values* berikutnya membuka gerbang ini lagi | perkakas K2 memenuhi C1–C8 di kind (Part 21 §21.0.1); unsur baru desain ini (penghitung diterima, laju selesai, laju-mati-T, cek pemicu multi-metrik) diuji di kind dengan *image* yang sama dengan *cloud* (23.12 butir 5; GKE sampai v0.5.2, EKS sejak v0.5.3) |
| 4 Pilot *cloud* + uji coba analisis | **LOLOS 2026-11-01** (pilot P1, uji coba analisis, cek definisi keluaran, simulasi b, m; Part 24 §24.21–§24.23.1) | pilot 2 blok penuh + 1 *run* dilayani-mati, draf tabel dan gambar BAB 4 (termasuk tabel deskriptif 23.5.6), ukur ulang singkat C_SLO (R09), cek sebaran (23.9) |
| 5 Pembekuan pra-registrasi | **LOLOS 2026-11-01** (v0.7, *tag* `topik-a-prereg-v0.7`; Part 24 §24.23.2) | 23.4–23.7 dibekukan, di-*commit*, dan di-*tag* |
| 6 Tinjauan *red team* | **DILEWATI 2026-11-01** (deviasi D16, pemilik: "Skip gerbang 6") | atas rencana beku bersama data pilot, termasuk pembimbing |
| 7 Daftar periksa peluncuran | TERBUKA | versi (termasuk `pip freeze` *image*), isolasi *pool*, urutan acak, biaya dan batas disetujui pemilik |

**Prasyarat sebelum *ladder* (bukan gerbang, 2026-10-26):** persetujuan prinsip pembimbing atas judul, rumusan masalah,
dan hipotesis (23.3.4, 23.12 butir 7). Alasannya: biaya *ladder* kecil, tetapi kalender tidak; desain yang ditolak setelah
*ladder* membuang waktu penulisan ulang.

Deviasi yang sudah diketahui sebelum gerbang 4: **jumlah blok dipilih dari proksi K1, bukan dari varians pilot**, sama
dengan deviasi K2 (Part 19 §19.1), karena pilot 2 blok tidak memberi varians yang andal. Alasan dan kepekaannya di 23.7.

### 23.1.1 Keputusan pemilik 2026-10-27: pembekuan lingkup dan aturan tinjauan

Latar: tiga tinjauan independen berturut-turut (desain K2 v0.8.3, topik A v0.1, topik A v0.4) memberi skor 5–6/10 setelah
setiap revisi. Penyebabnya:
- tidak ada garis lolos;
- desainnya terus bergerak (sebagian besar temuan v0.4 lahir dari perubahan sesudah v0.1);
- sisa ketidakpastian hanya dapat dijawab lewat implementasi dan pengukuran.

Keputusan pemilik 2026-10-27:

**Deviasi lingkup tercatat:** 2026-10-29 platform GKE → EKS (23.1.2); 2026-10-31 H3 → H3′ dan klaim gabungan (23.19).

**1. Lingkup dibekukan pada v0.5.** Sebelum pilot tidak ada konfigurasi, hipotesis, rumusan masalah, sinyal, atau
perluasan baru. Yang masih boleh tanpa membuka ulang desain (mengikuti aturan Part 19 §19.3.6):
- perbaikan implementasi (kode, kueri, ekspor, DQ);
- pengisian angka dari aturan yang sudah tertulis (C_SLO, K, P, L\*, T_CPU, λp, r, δ, b_perlu, rasio jenuh);
- koreksi fakta yang terbukti salah dari data, kode, atau dokumentasi.

Perubahan lain adalah deviasi bertanggal dan memerlukan keputusan pemilik.

**2. Tidak ada tinjauan *red team* lagi sebelum gerbang 6.** Gerbang 6 dijalankan sekali, atas rencana yang sudah dibekukan
(gerbang 5) dan data pilot, dengan peninjau independen dan pembimbing, sesuai protokol.

**3. Syarat mulai *ladder*** (dicentang dengan tanggal; semuanya harus terpenuhi):

| # | Syarat | Bukti | Status |
|---|---|---|---|
| S-L1 | Perubahan kode §23.12 butir 4 selesai, termasuk *image* terkunci; uji unit dan uji negatif lolos | keluaran `run_tests.py`; *digest image* | **tercentang 2026-10-28** ([Part 24](24-catatan-gerbang-topik-a.md) §24.0–24.3: `run_tests.py` 55/55, uji layanan di *image* 17/17, regresi K2 identik; *image* `sha256:59e3d5a9…`) |
| S-L2 | Cek ulang kind §23.12 butir 5 lolos dengan *image* yang sama dengan GKE (bagian gerbang 3) | catatan bertanggal di catatan gerbang | **tercentang 2026-10-28** (Part 24 §24.5–24.7; tafsiran dan celah untuk konfirmasi pemilik di §24.9) |
| S-L3 | **(v0.5.3, EKS)** Perkakas EKS `scripts/k2/aws/` untuk §23.12 butir 1–2 (versi 1.35, *metrics-server* yang dipasang sendiri), uji kering skrip; versi `eksctl` dan AWS CLI dikunci. Sampai v0.5.2: perbaikan *release channel* dan prasyarat profil HPA GKE | keluaran uji kering `scripts/k2/aws/*.sh`; versi alat | **tercentang 2026-10-30** (perkakas dan uji kering lokal 2026-10-29, Part 24 §24.13; `eksctl` 0.231.0 dan AWS CLI 2.38.1 terpasang, terverifikasi, dan dikunci di `aws.env.example` 2026-10-30, Part 24 §24.13.6 BD-7; uji 68/68) |
| S-L4 | **(v0.5.3, EKS)** Akun, *billing*, AWS CLI dan `eksctl` siap; alarm anggaran; cek kuota vCPU On-Demand Standard (termasuk opsi `sut` m6a.4xlarge, §23.12 butir 3); cek singkat [BD] Part 24 §24.13.6 (bukan data tesis). **v0.5.4:** [BD] yang butuh klaster (BD-1–BD-5, BD-8, BD-9) dijalankan di langkah 0 *ladder* dengan titik henti, bukan di S-L4 (keputusan pemilik 2026-10-30). Sampai v0.5.2: `gcloud` dan kuota *project* GCP | halaman Service Quotas dan hasil cek singkat (rincian akun di catatan privat pemilik) | **tercentang 2026-10-30** (kuota vCPU 32 di ap-south-1 disetujui 2026-10-29, Part 24 §24.13.6 BD-6; alarm anggaran dipasang pemilik 2026-10-29; versi alat BD-7 dikunci 2026-10-30; BD-11 kredit berlaku untuk EKS dan EC2, pemilik 2026-10-30; [BD] yang butuh klaster di langkah 0 *ladder*; kredensial AWS di WSL dipasang pemilik sebelum langkah 0, dan tanpa kredensial *preflight* `create-cluster.sh` gagal sebelum ada biaya) |
| S-L5 | Persetujuan prinsip pembimbing atas judul, rumusan masalah, dan hipotesis (§23.12 butir 7) | catatan bertanggal | terbuka; **dilewati sebagai deviasi bertanggal 2026-10-30** (butir 5): pemilik memilih "Belum, mulai saja", dan dengan itu menerima risiko bahwa desain ditolak setelah *ladder* (waktu kalender, biaya *ladder* ±US$3,1–7,3, dan biaya menganggur P2). Angka *ladder* tetap bukti gerbang 1–2, bukan data tesis; deviasi hanya untuk tahap *ladder* (Part 24 §24.13.10). **Dilewati lagi untuk tahap pilot sebagai deviasi bertanggal 2026-11-01** (pemilik: "Lewati lagi, deviasi"; Part 24 §24.19.4 D15): risiko bahwa pembimbing menolak rumusan yang kini memuat H3′ dan H5 setelah pilot diterima pemilik; data pilot tetap tidak dipakai untuk uji (R33) |
| S-L6 | Persetujuan bertanggal pemilik atas langkah, jam, dan biaya *ladder* (23.8) | catatan bertanggal | **tercentang 2026-10-30** (pemilik: "Setuju S-L6"; langkah 0–6 23.8, ±5,2 jam, batas lunak 8 jam dan batas keras 12 jam klaster, ±US$3,1 sampai paling banyak ±US$7,3 di ap-south-1, ditambah ±US$2,4 per hari selama klaster P2 menganggur; kriteria henti Part 22 §22.9 A1–A6, A8; Part 24 §24.13.10) |

Skor tinjauan bukan syarat mulai.

**4. Definisi *must-fix* di gerbang 6** (ditetapkan sekarang, sebelum gerbang 6). Sebuah temuan *must-fix* hanya bila
memenuhi salah satu:
- (a) membuat salah satu uji konfirmatori (H1, H5, H2, H3′, H4a) tidak sah, yaitu:
  - uji atau keluarga galat yang salah;
  - keluaran yang tidak mengukur konstruk;
  - perancu yang dapat membalik tafsir dan tidak tertulis di paket kontras (23.5.4);
- (b) membuat data tidak terpakai, yaitu:
  - aturan DQ yang mengeksklusi fenomena;
  - ekspor yang hilang;
  - versi yang tidak tercatat sehingga *run* tidak sebanding;
- (c) melanggar batas biaya, protokol, atau privasi.

**Temuan lain** diperbaiki bila murah, yaitu ≤ ½ hari kerja dan tanpa membuka ulang aturan beku. Bila tidak, ia ditulis
sebagai batasan di BAB 5.

**Cara menutup gerbang 6:**
- hasilnya berupa daftar *must-fix* beserta penyelesaiannya, **bukan skor**, dan tidak ada putaran tinjauan ulang;
- penyelesaian *must-fix* boleh membuka ulang gerbang 5 hanya untuk aturan yang terkena, sebagai deviasi bertanggal;
- gerbang 6 lolos bila semua *must-fix* tertutup.

**5. Melewati gerbang** tetap mungkin menurut protokol, hanya bila pemilik menerima risikonya secara eksplisit untuk tahap
itu. Hal itu dicatat sebagai deviasi bertanggal.

### 23.1.2 Deviasi bertanggal 2026-10-29: platform GKE → Amazon EKS

**Keputusan pemilik 2026-10-29:** "Ya, pindah ke AWS", setelah pemetaan perubahan desain bila topik A dipindah ke EKS.
Pada hari yang sama region diganti dari us-east-1 ke ap-south-1 (Mumbai): "Ya, ganti ke Mumbai". Dasarnya harga m6a
termurah dari 18 region yang dibandingkan, dengan CPU yang sama (Part 24 §24.13.5).
Alasannya menyangkut akun dan *billing*, jadi ada di catatan privat pemilik. Ini perubahan di luar izin 23.1.1 butir 1
(platform adalah bagian R25), karena itu dicatat sebagai deviasi bertanggal. Bukti, fakta yang diverifikasi, biaya, dan
perkakas ada di [Part 24](24-catatan-gerbang-topik-a.md) §24.13.

**Yang tidak berubah:**
- rumusan masalah, hipotesis, sembilan konfigurasi, sinyal, uji, keluarga Holm, aturan δ dan b (23.4–23.7);
- bentuk beban, parameter layanan, langkah per *run*, DQ1–DQ9 (23.5.2, 23.10);
- *image* terkunci (R56; didorong ke ECR, bukan Artifact Registry) dan hasil S-L1/S-L2.

S-L1 dan S-L2 tidak dibuka ulang. Gerbang 3 menguji perkakas, ekspor, dan analisis, yang tidak bergantung platform.
Minor Kubernetes tetap 1.35 (kind *node* v1.35.8; EKS 1.35 sekarang 1.35.8). *metrics-server* di EKS adalah *chart* yang
sama dengan kind. *Image* x86_64 cocok dengan m6a. Pemeriksaan ulang setelah perkakas EKS: uji unit, regresi K2, dan
*smoke* kind singkat (Part 24 §24.13.2).

| Butir | Sampai v0.5.2 (GKE) | Sejak v0.5.3 (EKS) | Dasar |
|---|---|---|---|
| R25 platform | GKE Standard zonal us-central1, N2D Milan, empat *pool*, *release channel* | EKS 1.35 (dukungan standar sampai 2027-03-27), **ap-south-1 (Mumbai)**, empat *managed node group* di **satu AZ** (EBS bersifat zonal), label dan *taint* `k2-pool` yang sama, *node* Ubuntu 24.04, tanpa NAT *gateway* (*node* di *subnet* publik) | DEC pemilik 2026-10-29 (EKS; region Mumbai karena m6a termurah) + [F] dok EKS dan eksctl, daftar harga resmi (Part 24 §24.13.3, §24.13.5) |
| Mesin (R57, R58) | `infra` n2d-standard-4, `sut` n2d-standard-8 (cadangan -16), `load`/`deps` n2d-standard-2 | m6a.xlarge, m6a.2xlarge (cadangan m6a.4xlarge), m6a.large: vCPU dan memori sama; AMD EPYC 7R13 (Milan), 2 *thread* per *core* seperti N2D | [F] dok tipe instans EC2 |
| R21 jalur CPU Resource | profil Performance HPA GKE (`gke-metrics-agent`; efek pada metrik Pods tidak terdokumentasi) | *metrics-server* v0.9.0 (*chart* 3.14.0, sama dengan kind), `--metric-resolution=15s`, dipasang `install-stack.sh` di `infra`; *add-on* bawaan eksctl dimatikan | B-konv (kontinuitas kind) + [F] dok AWS: EKS tidak memasang *metrics-server* sendiri |
| S9 | "GKE dengan profil Performance HPA" | "EKS dengan *metrics-server* 15 s yang dipasang sendiri" | mengikuti R21 |
| 23.5.4 jalur metrik CPU-mati | kubelet → *metrics-server* atau `gke-metrics-agent` [BD] | kubelet → *metrics-server* 15 s (tanpa [BD] jalur) | R21 |
| 23.8 langkah 0 dan 4 | *event* `HpaProfilePerformance`, *request* `gke-metrics-agent` | versi EKS, *platform version*, AMI, versi *add-on*; cek 17 tanpa *event* profil | R21 |
| 23.12 butir 1–2 | *release channel* GKE, profil HPA | versi EKS eksplisit; *platform version* tidak dapat dikunci → dicatat per *run* (DQ8) dan tiap 10 menit; cek *metrics-server* | [F] dok EKS *platform versions* |
| 23.12 butir 3, R58 | kuota N2D *project* | kuota vCPU On-Demand Standard akun (L-1216C47A) ≥ 18, ≥ 26 dengan m6a.4xlarge | [H] |
| 23.9 biaya | c ≈ US$0,7507; biaya tetap *free tier* GKE | c ≈ US$0,504 (ap-south-1); *control plane* EKS US$0,10 per jam tanpa *free tier*; satu klaster untuk semua tahap dengan *node group* = 0 di antara tahap (P2, dipilih pemilik 2026-10-30, Part 24 I-13) | [F] harga resmi AWS; [H] |
| DQ4, DQ5 | DaemonSet GKE; `gke-metrics-agent` | DaemonSet EKS (`aws-node`, `kube-proxy`, `ebs-csi-node`, *node-exporter*) [BD, gerbang 1]; DQ5 tetap memeriksa *metrics-server* (G-3) | Part 24 §24.13 |
| S-L3, S-L4 | `gcloud`, *release channel*, kuota GCP | perkakas `scripts/k2/aws/`, `eksctl`/AWS CLI, kuota vCPU, alarm anggaran | 23.1.1 |

**Cara membaca bagian lain Part 23.** Kata "GKE" yang berarti platform *cloud* dibaca "EKS", misalnya "*ladder* GKE",
"cek pemicu GKE", dan "*image* yang sama dengan GKE". Butir khusus GKE yang tidak berlaku lagi tercantum di tabel di atas.
Teks lama yang khusus GKE dibiarkan sebagai riwayat bila tidak disebut di tabel. Part 19, 21, dan 22 tidak diubah;
perintah *cloud* Part 22 yang khusus GKE padanannya ada di `scripts/k2/aws/` (Part 24 §24.13.4).

**Risiko baru:**
- EKS memperbarui *platform version* sendiri, dan ini tidak dapat dicegah. DQ8 mengulang *run* yang versi servernya berubah
  di tengah *run*; perubahan di antara *run* terlihat di log versi tiap 10 menit (Part 24 §24.13.7, I-14).
- *Control plane* EKS ditagih per jam selama klaster ada, juga saat *node group* = 0. Dengan P2 (v0.5.4, Part 24 I-13)
  biayanya ±US$2,4 per hari selama klaster hidup; bila jeda antartahap jauh melewati 3 minggu, klaster dihapus dan
  pekerjaan berlanjut sebagai P1 (dicatat bertanggal).
- Beberapa perilaku platform baru dapat dicek dengan akun, dan dicek singkat di S-L4: sertifikat kubelet untuk
  *metrics-server*, DaemonSet `sut`, dan ukuran disk bawaan [BD]. Aturan cadangan ditulis di muka (Part 24 §24.13.6).

## 23.2 Dari K1 ke pertanyaan ini

Data K1 sendiri sudah memperlihatkan bahwa urutan sinyal bergantung pada *shedding*. Fraksi buruk dihitung ulang pada SLO
1.000 ms di jendela [120, 540) s (`k2_sim.py k1-proxy`, *cache* K1; tinjauan v0.1 Lampiran A.1, diulang tinjauan v0.4) [H]:

| Kondisi K1 (AKS, *shipping*, *spike* 105 req/s = 2,1 × C) | Tanpa *autoscaler* (B1) | HPA CPU (H2 K1: target 50%) | HPA laju (H3 K1: laju selesai, ambang 0,3 × C) | Sumber |
|---|---|---|---|---|
| Pilot v1, **tanpa** *shedding*, 2 *rep* | fraksi buruk 0,996 / 0,996 (*error* 99,14%) | 0,250 / 0,338 (*error* 28,33%; 240 s di atas SLO; *scale-up* pertama +64 / +49 s) | 0,997 / 0,996 (*error* 99,18%; **tidak pernah menskalakan**, `FailedGetPodsMetric` sejak +52 s) | Part 08 §8.7 [F]; [H] |
| *Ladder* v2, **dengan** *shedding* (K = 48, terluar), 1 *pod* | *goodput* 44,4 / 43,3 / 42,4 req/s pada 60 / 80 / 105 req/s; 59,66% ditolak pada 105; 0 *timeout* | — | — | Part 08 §8.11; `ladder.json` [F] |
| Kampanye, **dengan** *shedding* (K = 48), 5 *rep* | fraksi buruk **0,888** (0,864–0,949): gagal 0,58–0,60 + lambat 0,28–0,35; *goodput* k6 t 190–540 s 41,5–43,7 req/s | 0,159 (*error* median 10,64%) | 0,096 (*error* median 5,19%) | Part 13 §13.6.3 [F]; [H] |

Part 08 §8.7 sudah menulis "Rankings change … CPU (H2) beats request-rate, because H3/K1 never scale". Mekanismenya:
- Tanpa *shedding*, satu *pod* layanan satu-*worker* menerima semua permintaan dan kewalahan. Pada K1, penghitung laju
  adalah `http_requests_total`, yang naik **saat respons selesai**. *Pod* yang runtuh hampir tidak menyelesaikan apa pun,
  jadi deretnya turun (10,1 → 11,5 → 7,7 req/s per *pod*) **sebelum** *scrape* gagal. `/metrics` berjalan di *event loop*
  yang sama dan akhirnya tidak menjawab (`FailedGetPodsMetric` sejak +52 s).
- Jadi kebutaan K1 punya tiga kemungkinan sebab:
  - penghitung yang menghitung penyelesaian (dipisahkan sejak v0.2 dengan penghitung **diterima**, 23.5.1);
  - *scrape* yang gagal karena `/metrics` adalah fungsi *sync* yang antre di *threadpool* anyio (40 token) dan *event loop*
    yang sama dengan permintaan beban, dengan `scrape_timeout` 10 s;
  - kerja basi di *backlog* kernel.
- Sejak v0.5, sebab kedua diuji langsung dengan laju-mati-T, yang melayani metrik di *thread* terpisah (H5). Pertanyaan H1b
  menjadi: apakah *scrape* bertahan cukup lama sampai HPA memutuskan, dan apakah itu bergantung pada letak *endpoint*
  metrik.
- CPU dibaca kubelet, bukan oleh aplikasi. Metrics Server "collects resource metrics from Kubelets" lewat
  `/metrics/resource` [F, README metrics-server, dibaca 2026-10-26]. Karena itu CPU tetap tersedia. Apakah HPA tetap
  memakainya bergantung pada aturan *readiness* HPA (23.5.4).
- *Shedding* (penerimaan dibatasi K, kelebihannya langsung 503, `/metrics` dikecualikan dari penolakan) membuat *pod* dan
  metriknya tetap hidup (Part 08 §8.9 butir 1). Dikecualikan dari penolakan tidak sama dengan terlindung dari
  *threadpool* dan *event loop*.

**Efek perlindungan langsung.** Baris B1 menunjukkan bahwa pada keluaran primer, *shedding* tanpa penskalaan hanya
memperbaiki sedikit: 0,996 → 0,888 (±0,11). Satu *pod* dengan *shedding* memang tetap melayani ±42–44 req/s tanpa
*timeout*, tetapi 58–60% permintaan ditolak, dan permintaan yang diterima pun lambat: p95 ±1,3 s > SLO, karena pada antrean
penuh waktu tinggal rata-rata ≈ K / *goodput* = 48 / 43 ≈ 1,1 s (Hukum Little). Karena itu uji tidak membandingkan kondisi
mati dengan hidup secara langsung. Semua uji dilakukan di dalam satu kondisi *shedding*, dan B1 dipakai sebagai kontrol
(23.4).

Pilot itu n = 2, tidak direncanakan untuk pertanyaan ini, dan berjalan di AKS dengan konfigurasi CPU K1. Desain ini
menjadikannya kontras terkontrol yang dipra-registrasi.

**Jendela beban di K1** (*ladder* satu *pod*, Part 08 §8.5 dan §8.11) [F]:
- **tanpa *shedding*:** 50 req/s sehat (p95 930 ms); 60 req/s (1,2 × C) gagal 100%;
- **dengan *shedding*** (K = 48, terluar): 60–105 req/s melayani 42–44 req/s (±0,85 × C, plato) tanpa *timeout* dan tanpa
  gagal *scrape*; runtuh antara 105 dan 140 req/s (2,8 × C), dengan *goodput* 0. λp = 2,1 × C berada di tepi atas jendela
  ini, jadi v0.5 menambah aturan margin (R03).

## 23.3 Perubahan dari tema sekarang

### 23.3.1 Judul

| Pilihan | Judul | Catatan |
|---|---|---|
| **1 (usulan)** | Analisis Pengaruh Jenis Metrik Penskalaan dan *Load Shedding* terhadap Responsivitas *Autoscaling* Aplikasi *Microservices* pada Kubernetes | struktur sama dengan judul sekarang; faktor "mekanisme *autoscaler* (HPA vs KEDA)" diganti *load shedding*; rancangannya tetap dua faktor |
| 2 | Analisis Pengaruh *Load Shedding* terhadap Keandalan Sinyal Penskalaan *Horizontal Pod Autoscaler* pada Aplikasi *Microservices* di Kubernetes | lebih spesifik; menjauh dari judul sekarang |
| 3 (v0.2) | Analisis Pengaruh Jenis Metrik Penskalaan dan *Load Shedding* terhadap Responsivitas dan Efisiensi *Resource* *Autoscaling* Aplikasi *Microservices* pada Kubernetes | mempertahankan "Efisiensi *Resource*" dari judul yang disetujui; efisiensi diukur lewat replika-detik dan CPU-detik di jendela beban (keluaran sekunder, 23.5.5) |
| 4 (v0.4) | Analisis Pengaruh *Load Shedding* terhadap Responsivitas *Autoscaling* Berbasis Berbagai Sinyal Penskalaan pada Aplikasi *Microservices* di Kubernetes | sesuai fokus "*shedding* × berbagai sinyal" (CPU, laju diterima, laju selesai, letak *endpoint* metrik); menjauh dari judul sekarang |

### 23.3.2 Naskah, kode, dan data

| Bagian | Tetap | Berubah | Perkiraan |
|---|---|---|---|
| BAB 1 | latar belakang *autoscaling*, masalah *over*/*under-provisioning* | rumusan masalah, hipotesis, tujuan, ruang lingkup | ±60% ditulis ulang |
| BAB 2 | HPA, jenis metrik, Prometheus, *prometheus-adapter*, KEDA (diringkas), statistik | tambah: *load shedding* dan *admission control*, Hukum Little, kegagalan metastabil, penelitian terdahulu (Straesser dkk. 2022, TopFull 2024, DAGOR) | ±25% baru |
| BAB 3 | arsitektur aplikasi dan klaster, k6 *open-loop*, *middleware shedding* (sudah ditulis untuk K1) | rancangan, register, analisis | ±50% baru |
| BAB 4–5 | K1 menjadi studi pendahuluan (ringkas): temuan "laju unggul saat lonjakan" dan pilot "tanpa *shedding* urutan berbalik" | hasil eksperimen utama | baru, lebih pendek dari bab K1 |
| Kode layanan | `MAX_INFLIGHT_REQUESTS` (0 = mati), `BULKHEAD_SLOTS` (0 = perilaku K1), `CARRIER_DELAY_SCALE` (1,0 = K1), `http_requests_total` (laju selesai) sudah ada | penghitung `http_requests_received_total` di *middleware* terluar (23.5.1); `METRICS_PORT` (0 = mati) untuk server metrik di *thread* terpisah, untuk laju-mati-T; dependensi dikunci (R56); lihat 23.12 | ±40 baris + uji |
| Perkakas K2 | *runner*, *ladder* (termasuk `--max-inflight 0`), transien, aturan perekaman, *adapter*, templat H2p, DQ1–DQ9, statistik beku, laporan | 23.12 butir 4 | ±20–30% |
| Data | 180 *run* K1 tetap dipakai sebagai studi pendahuluan | — | — |

Perkiraan keseluruhan [P]: ±40% naskah berubah.

### 23.3.3 Yang dibuang dari desain K2

*Bulkhead* dan rancangan ulang *shipping*; penyetelan `CARRIER_DELAY_SCALE`; r yang sama untuk dua layanan (sumber
temuan K-2 tinjauan K2); emulasi HPA untuk informativitas; langkah *ladder* N *pod*; dua sesi *ladder* penuh; S_R dan aturan
kalimatnya; σ_B2 dan aturan henti berbasis B2; KEDA; pola *gradual*; layanan *auth* di kampanye. Yang **diambil** dari K2
sejak v0.2: konfigurasi H2p (untuk CPU-hidup) dan rumus δ_min (untuk δ, sebagai konvensi).

### 23.3.4 Pemetaan proposal → K1 → topik A (bahan persetujuan pembimbing)

| Unsur proposal (Part 13 §13.3) | Dijawab K1 (Thesis-2.3) | Dijawab topik A | Catatan untuk naskah |
|---|---|---|---|
| RM1: responsivitas HPA berbasis CPU vs KEDA berbasis laju, lewat waktu p95 di atas SLO, *error rate*, *goodput*, dan *time-to-scale* | ya, apa adanya (180 *run*) | sebagian: HPA CPU vs HPA laju, dengan dan tanpa *shedding*; O1, *error rate*, *goodput*, dan T_cukup dilaporkan bernama | KEDA tidak diuji ulang; K1 menunjukkan E ≈ 0 (Part 13 §13.6.4) |
| Hipotesis 1 (CPU kompetitif di *auth*; laju unggul di *shipping*) | "tidak dapat diuji" (kedua layanan dibatasi CPU) | tidak diuji ulang; H3′ (v0.6) menjawab "laju vs CPU" pada satu layanan dengan *shedding*; laju selesai (dilayani-hidup) adalah sinyal H3/K1 di K1 | vonis K1 tetap dilaporkan apa adanya |
| Hipotesis 2 (jenis metrik > mesin) | dekomposisi H2 → H3 → K1 | tidak diuji ulang | K1 tetap jawabannya |
| Hipotesis 3 (Pareto) | sebagian | replika-detik dan CPU-detik dilaporkan deskriptif | — |
| Hipotesis baru | — | H1a, H1b, H5, H2, H3′, H4a (23.4), dirumuskan dari temuan K1 dan dibekukan sebelum data; H3′ menggantikan H3 setelah *ladder* dan sebelum pilot (23.19) | asal hipotesis ditulis terbuka di BAB 1 dan 3 |

## 23.4 Rumusan masalah dan hipotesis

**Rumusan masalah.**
1. **(RM1)** Apakah *load shedding*, atau letak *endpoint* metrik, menentukan apakah sinyal laju permintaan dan sinyal CPU
   dapat dipakai HPA ketika beban melampaui kapasitas satu *pod*? (H1, H5, H2)
2. **(RM2)** Dengan *load shedding*, apakah jenis metrik (CPU vs laju permintaan) masih memengaruhi responsivitas bila kedua
   sinyal dipicu pada beban yang sama dan dibaca lewat jalur yang sama? (H3′)
3. **(RM3, deskriptif)** Berapa harga *load shedding* (porsi permintaan yang ditolak) dibanding mutu yang
   dipertahankannya, dan berapa replika, replika-detik, serta waktu sampai kapasitas cukup yang dipakai tiap konfigurasi?
4. **(RM4)** Pada ambang laju di atas plato satu *pod*, apakah penghitung sesudah titik *shedding* (laju selesai) masih
   dapat memicu HPA, dibanding penghitung sebelum titik *shedding* (laju diterima)? (H4a)

**Hipotesis** (S = selisih fraksi permintaan buruk di dalam blok; positif = konfigurasi kedua lebih baik; "laju-*" =
laju diterima):
- **H1. *Load shedding* adalah prasyarat sinyal laju yang dihitung aplikasi.** Dua bagian:
  - **H1a.** Dengan *shedding*, HPA berbasis laju menghasilkan fraksi buruk lebih rendah daripada tanpa *autoscaler*:
    S1a = B1-hidup − laju-hidup > 0.
  - **H1b.** Tanpa *shedding*, HPA berbasis laju **tidak** memberi manfaat praktis dibanding tanpa *autoscaler*:
    S1b = B1-mati − laju-mati berada di dalam (−δ, δ).
- **H5 (v0.5; bernama H1c sampai 2026-11-01).** Hipotesis tersendiri, bukan bagian H1. H1 = H1a ∧ H1b adalah satu klaim
  ("*shedding* adalah prasyarat") yang butuh kedua sisinya. H5 menguji penjelasan saingan dan punya uji serta putusan
  sendiri di keluarga RM1. Nomor H2, H3′, dan H4a tidak diubah, karena sudah dirujuk di Part 24 dan tinjauan.
  - **Rumusan:** tanpa *shedding*, HPA laju yang metriknya dilayani di *thread* terpisah menghasilkan fraksi buruk lebih
    rendah daripada HPA laju yang metriknya dilayani di jalur permintaan: S5 = laju-mati − laju-mati-T > 0.
  - H5 menguji penjelasan saingan H1: kebutaan disebabkan letak *endpoint* metrik, bukan tidak adanya *shedding*.
- **H2.** Tanpa *shedding*, HPA berbasis CPU menghasilkan fraksi buruk lebih rendah daripada HPA berbasis laju:
  S2 = laju-mati − CPU-mati > 0. Dibaca sebagai besar efek (23.6), bukan arah saja.
- **H3′ (v0.6, menggantikan H3).** Dengan *shedding*, HPA berbasis laju dan HPA berbasis CPU menghasilkan fraksi buruk yang
  **setara secara praktis** pada titik pemicu dan jalur ukur yang sama: |S3| < m, dengan S3 = CPU-hidup − laju-hidup dan
  m = satu siklus HPA dalam satuan keluaran primer (R61).
  - H3′ juga dapat berakhir "laju unggul secara praktis" (S3 seluruhnya > m), "CPU unggul secara praktis" (S3
    seluruhnya < −m), atau "tidak dapat disimpulkan" (23.6).
  - **Asal rumusan, ditulis terbuka:** dirumuskan 2026-10-31 setelah *ladder* dan sebelum pilot, karena λp turun ke
    1,5 × C. Pada beban itu kedua sinyal hanya perlu satu keputusan penskalaan, jadi selisih berarah paling banyak satu
    siklus. RM2 sendiri ditulis netral sejak v0.5 ("apakah jenis metrik **masih** memengaruhi …"). Data *ladder* tidak
    memuat kontras CPU-hidup vs laju-hidup, jadi hasil uji belum terlihat.
  - Sampai v0.5.5: **H3** berarah, S3 > 0 (laju lebih baik), dengan tingkat bermakna pada δ (riwayat, 23.19).
- **H4a (bersyarat, v0.5).** **Bila rasio jenuh P / (1,1 × L\*) < 1** (ambang laju di atas plato satu *pod*), dengan
  *shedding* HPA laju diterima menghasilkan fraksi buruk lebih rendah daripada HPA laju selesai: S4a = dilayani-hidup −
  laju-hidup > 0. Syarat ini ditulis sebelum rasio diukur. **(v0.5.5, MF-3)** "Rasio terukur" adalah rasio kampanye:
  laju selesai per *pod* B1-hidup pada k6 t 190–540 s dibagi 1,1 × L\*, per blok penuh. Angka *ladder* hanya prediksi.
  Bila rasio terukur ≥ 1, H4a tetap diuji, dan prediksi serta
  kalimatnya sudah ditetapkan di 23.6.
- **Arah satu sisi H5 dan H4a:** prediksi berarah yang dipra-registrasi; ekor sebaliknya dilaporkan sebagai "berlawanan".
  (Ketaksamaan "penghitung diterima ≥ penghitung selesai" hanya berlaku untuk jumlah kumulatif, tidak untuk `rate[1m]`,
  jadi tidak dipakai sebagai alasan.)
- **H4b** (tanpa *shedding*, laju diterima vs laju selesai) diturunkan menjadi bacaan deskriptif sejak v0.5 (23.5.6 B),
  karena dilayani-mati hampir pasti ≈ B1-mati sehingga informasinya rangkap dengan H1b.

**Prediksi mekanisme sebelum data** [P]:
- **H1a** hampir pasti didukung (S1a ≈ 0,79 dengan proksi K1). Kontribusinya adalah formalisasi dan besar efek, bukan arah.
- **H1b dan H5 terbuka.**
  - `rate[1m]` laju diterima melewati 1,1 × L\* = 0,88 × C sekitar 20 s setelah *onset* (laju naik 0,2 → 2,1 × C) [H],
    ditambah jeda *scrape*, evaluasi aturan, dan *sync* HPA. Di pilot K1, *scrape* masih jalan sampai ±+50 s.
  - Laju-mati: `/metrics` antre di *threadpool* dan *event loop* bersama ribuan permintaan, jadi *scrape* kemungkinan gagal
    lebih dulu.
  - Laju-mati-T: penghitung naik di *middleware* sebelum perpindahan ke *threadpool*, dan server metrik di *thread* sendiri.
    Karena itu cukup masuk akal bahwa ia tetap ter-*scrape* dan HPA sempat menskalakan (tinjauan v0.4 K-1).
    **Prediksi bertanggal 2026-11-01 (SR-5, sebelum pembekuan):** *scrape* bertahan (*ladder* 1b, kind), tetapi penghitung
    hanya ±0,7 × ambang (antrean *accept*), jadi laju-mati-T diperkirakan tidak menskalakan; **prediksi H5: tidak terbukti**.
    Pilot P1: S5 = −0,0001 / 0,0005 (Part 24 §24.21.5).
  - Dugaan semula (v0.5): H1b "setara" (keduanya runtuh) dan H5 didukung. Bila begitu, klaim prasyarat hanya berlaku untuk metrik yang
    dilayani jalur permintaan (23.6). Pilot K1 tidak dapat meramalkan hasilnya.
- **H2** bergantung pada hasil H1b: bila laju-mati sempat menskalakan, S2 mengecil atau berbalik.
- **H3 (prediksi v0.5; v0.6 H3′, di bawah)** tidak pasti. Keunggulan laju di K1 sebagian berasal dari bacaan CPU AKS yang berganti tiap ±61 s dan dari ambang
  laju 0,3 × C. Jalur dan titik pemicu tunak disamakan, seperti K2. Pada transien, CPU mentok di *limit* (rasio ≤ ±1,75),
  sedangkan laju naik ke ±2,6 × L\*: `rate[1m]` CPU butuh ±35 s untuk melewati 1,1 × T_CPU, laju diterima ±22 s [H, tinjauan
  v0.4 §2.2]. Ini bagian sah dari "jenis sinyal", bukan "pemicu setara".
  - **Prediksi H3′ (v0.6, sebelum pilot):** pada r = 1,5 selisih waktu lintas ambang ≤ 1 evaluasi aturan (15 s). Di transien
    B1-hidup 10-31, laju diterima lewat ambang pada evaluasi +45,9 s, sedangkan CPU H2p pada saat yang sama 0,330 vs ambang
    0,334, lalu lewat 15 s kemudian (tinjauan pasca-*ladder* §2.2). Jadi diperkirakan "setara secara praktis". Bila efeknya
    sebesar K1 (0,063 ≈ 1,9 siklus), keluarannya "laju unggul secara praktis".
- **H4a** ditentukan terutama oleh rasio jenuh. Dari *ladder* K1 (P = 44,4 / 43,3 / 42,4 req/s pada 60 / 80 / 105 req/s)
  [H]:

  | L\* | Rasio jenuh P / (1,1 × L\*) | Arti |
  |---|---|---|
  | 0,3 × C (ambang K1) | 2,57–2,69 | laju selesai menskalakan; K1 kampanye: konfigurasi terbaik, fraksi buruk 0,096 |
  | 0,7 × C | 1,10–1,15 | menskalakan |
  | **0,8 × C (desain)** | **0,96–1,01** | di ambang: pada 2,1 × C (P = 42,4) tidak menskalakan; pada 1,2 × C (P = 44,4) sedikit di atas 1 |
  | 0,9 × C | 0,86–0,90 | tidak menskalakan |

  - Pada N = 1, rasio apa pun > 1,1 langsung memberi 2 *pod* (rumus ⌈N × rasio⌉), jadi bila rasio sedikit di atas ambang,
    hasil per *run* dapat bimodal: menskalakan atau tidak.
  - Karena itu H4a ditulis sebagai klaim bersyarat ambang (syarat S13, 23.13.1), bukan prinsip umum. K1 sendiri menunjukkan
    laju selesai bekerja baik dengan *shedding* pada ambang 0,3 × C.

**Hubungan dengan proposal lama.** Hipotesis 1–3 proposal tetap diputuskan pada K1, apa adanya, sebagai studi
pendahuluan (Thesis-2.3 5.1). Hipotesis di atas adalah hipotesis eksperimen utama yang baru, ditulis dan dibekukan
sebelum datanya ada. Pemetaannya di 23.3.4. Penggantian ini memerlukan persetujuan pembimbing, dan persetujuan prinsipnya
diminta sebelum *ladder* (23.1).

## 23.5 Rancangan

### 23.5.1 Konfigurasi

| Konfigurasi | *Autoscaler* | `MAX_INFLIGHT_REQUESTS` | Peran |
|---|---|---|---|
| **B1-mati** | tanpa (1 *pod* tetap) | 0 (*shedding* mati) | kontrol H1b; "sistem yang berjalan" |
| **CPU-mati** | HPA, metrik **Resource** `cpu`, `AverageValue` = T_CPU | 0 | H2 |
| **laju-mati** | HPA, metrik Pods `k2_http_requests_received_per_second` lewat *prometheus-adapter*, `AverageValue` = L\* | 0 | H1b, H5, H2 |
| **laju-mati-T** (v0.5: konfirmatori) | sama dengan laju-mati; satu-satunya beda: metrik dilayani server di *thread* terpisah (`METRICS_PORT`), dan Prometheus hanya men-*scrape* port itu | 0 | H5 |
| **B1-hidup** | tanpa (1 *pod* tetap) | K | kontrol H1a |
| **CPU-hidup** | HPA, metrik Pods `k2_cpu_usage_cores_ready` (**H2p K2**: CPU per *pod* lewat Prometheus dan *adapter*, *pod* Ready ≥ 60 s), `AverageValue` = T_CPU | K | H3′ |
| **laju-hidup** | sama dengan laju-mati | K | H1a, H3′, H4a |
| **dilayani-hidup** | HPA, metrik Pods `k2_http_requests_served_per_second` (laju selesai, `http_requests_total` *handler* beban) lewat *prometheus-adapter*, `AverageValue` = L\* | K | H4a |
| *dilayani-mati* (deskriptif sejak v0.5) | sama dengan dilayani-hidup | 0 | bacaan H4b (23.5.6 B); tidak masuk uji |

**Sinyal laju diterima.** Penghitung baru `http_requests_received_total` naik di *middleware* terluar **saat permintaan
masuk ke aplikasi**, sebelum cek K dan sebelum perpindahan ke *threadpool*. Ia berjalan juga ketika K = 0.
- **Cakupan (v0.5):** semua *path* kecuali yang dikecualikan (`/metrics`, `/health`, `/ready`), jadi ia juga menghitung `/`,
  `/docs`, `/openapi.json`, dan penolakan 403 *gateway*. k6 hanya memanggil `/shipping/quotes`, jadi pada *run* hal ini tidak
  mengubah nilai. Uji unit memeriksanya.
- **Definisi sinyal identik di kedua kondisi, dalam kode maupun arti.** Yang berubah hanya penerimaan (cek gerbang 1 b).
  Objek HPA laju-mati dan laju-hidup identik.
- Dengan *shedding*, nilainya sama dengan dilayani + ditolak (deret kedatangan K2), hanya dihitung saat masuk, bukan saat
  respons selesai.
- **Batasan:** permintaan yang masih menunggu di antrean *accept* kernel (*backlog*) belum terhitung. Penghitung ini
  mengukur "diterima aplikasi", bukan "tiba di *socket*". Antrean *accept* dibaca di transien (23.8 butir 3) sebagai bukti.

**Sinyal laju selesai ("dilayani").** `http_requests_total` dari Instrumentator dicatat di blok `finally` setelah aplikasi
selesai (Part 19 §19.3.4; kode pustaka v6.1.0) [F].
- **Definisi (v0.5): laju selesai.** Ia memuat permintaan yang kliennya sudah *timeout* (5 s) dan respons 5xx dari
  *carrier*. *Middleware shedding* terluar menjawab 503 sebelum instrumentasi, jadi permintaan yang ditolak tidak terhitung
  (Part 08 §8.10) [F].
- Ini sinyal laju yang dipakai K1 (H3/K1) dan bentuk contoh baku *prometheus-adapter* (*walkthrough*: `http_requests_total`
  → laju per detik, metrik Pods `averageValue`) [F, dibaca 2026-10-26].
- Aturan perekaman `k2:http_requests_served:rate1m` sudah ada di grup diagnostik K2. Ia dipindah ke grup sinyal
  `k2-autoscaling-signals`, supaya jendela, grup, dan intervalnya sama dengan laju diterima.
- Ambangnya L\* yang sama. Di bawah C tidak ada penolakan dan respons selesai < 1 s, jadi kedua laju sama pada titik pemicu
  1,1 × L\* (cek pemicu 23.8 butir 5).

**Letak *endpoint* metrik (v0.5).**
- **Laju-mati dan semua konfigurasi lain:** `/metrics` Instrumentator adalah fungsi *sync* yang dijalankan FastAPI di
  *threadpool* anyio (pembatas bawaan 40 token), di *event loop* yang sama dengan permintaan beban. Dependensi beban
  `get_shipping_service` juga *sync* (`shipping_handler.py:51`, `:58`), begitu pula `/health` dan `/ready` [F, dok FastAPI
  *Concurrency and async / await*, dok anyio *Working with threads*, kode; tinjauan v0.4 K-1]. Prometheus menandai
  *scrape* gagal setelah `scrape_timeout` 10 s (`prometheus-values.yaml:15`).
- **Laju-mati-T:** `prometheus_client.start_http_server` di *thread daemon* pada `METRICS_PORT`, di luar *event loop* dan
  pembatas anyio, dengan registri bawaan yang sama dengan Instrumentator [F, dok client_python; kode `exposition.py`,
  diverifikasi tinjauan v0.4].
  - Penghitung, *probe*, HPA, dan K = 0 sama dengan laju-mati.
  - Prometheus hanya men-*scrape* port terpisah pada *pod* varian (*relabel* menurut label *pod*), supaya deret tidak ganda.

**Sinyal CPU.** T_CPU sama untuk kedua kondisi, diukur pada 1,1 × L\* = 0,88 × C dari kurva CPU satu *pod*. Di bawah C,
*in-flight* rata-rata (±0,88 × C × T̄_svc, T̄_svc < 1 s) lebih kecil dari K = C × SLO, jadi tidak ada penolakan pada
titik itu dan CPU-nya sama untuk kedua kondisi [H]. Jalurnya berbeda per kondisi:
- **CPU-hidup = H2p**, jalur yang sama dengan laju (Prometheus, aturan perekaman 15 s, `rate` 1 menit, *adapter*, tipe
  Pods). Dengan begitu H3′ hanya berbeda pada jenis sinyal, seperti kontras S K2.
- **CPU-mati = Resource**, karena H2 justru menguji sinyal yang dibaca di luar *pod*. Penyaring Ready H2p akan membuang
  *pod* NotReady yang runtuh, padahal itulah yang diukur.
- Tidak ada uji yang membandingkan CPU-mati dengan CPU-hidup, dan **tidak ada bacaan deskriptif "efek *shedding* pada HPA
  CPU"** (dihapus v0.5), karena perbedaannya tidak dapat dipisahkan dari jalur dan aturan *readiness*.

### 23.5.2 Yang tetap di semua *run*

- **Layanan:** *shipping-rate-service* dengan kode K1 ditambah penghitung diterima (dan `METRICS_PORT` untuk laju-mati-T).
  `BULKHEAD_SLOTS` = 0, `CARRIER_DELAY_SCALE` = 1,0 (R13), uvicorn satu *worker* dengan *backlog* 2048 (R41), *threadpool*
  anyio 40 (R54), *pool* httpx 80 dan *timeout carrier* 10 s (R42), *request*/*limit* CPU 250m/500m, *probe* seperti K1
  (R39, R40).
- ***Image* (v0.5):** satu *build* untuk kind dan *cloud* (GKE sampai v0.5.2, EKS/ECR sejak v0.5.3) dengan *base image* dirujuk *digest* dan dependensi dikunci lewat
  berkas *constraints* dari `pip freeze` (termasuk `prometheus_client`, `anyio`, `uvloop`, `httptools`). Hasil `pip freeze`
  dicatat di catatan gerbang 1 (R56).
- **Dependensi:** *carrier-mock* 5 replika di `deps` (R57).
- **Beban:** *spike* bentuk K1: 120 s pada λ0, naik ke λp dalam 10 s, tahan 410 s, ekor 180 s. k6 *open-loop*,
  `noConnectionReuse`, *timeout* 5 s, hanya `/shipping/quotes`.
- **HPA:** *behavior* bawaan (*scale-up* 100% atau 4 *pod* per 15 s, *scale-down* 300 s), min 1, maks 100 (atau batas
  kapasitas `sut`, 23.10).
- **Langkah per *run* seperti K2:** *pod* baru setiap *run*, *image* dengan *digest* dan *pre-pull*, `RESET_WAIT` 120 s,
  `STABILIZE_WAIT` 120 s, penundaan acak U(0, 15) s, `EXPORT_WAIT` 30 s (Part 19 §19.3.10). `RESET_WAIT` 120 s juga
  menutup TIME_WAIT *conntrack* (120 s) dari ribuan *timeout* pada *run* tanpa *shedding*.
- **Syarat pra-registrasi (v0.5):** `STABILIZE_WAIT` ≥ 120 s dan nilai *probe readiness* R39 tidak boleh diubah selama
  kampanye. Keduanya menentukan apakah CPU *pod* pertama tetap dipakai HPA pada CPU-mati (23.5.4).
- **Platform (v0.5.3, 23.1.2):** Amazon EKS 1.35 di ap-south-1 (Mumbai). Empat *managed node group* m6a (AMD EPYC Milan) berada di
  satu AZ dengan ukuran, label, dan *taint* seperti *pool* Part 19 §19.3.8, dan *node*-nya Ubuntu 24.04. *metrics-server*
  dipasang sendiri (R21). Sampai v0.5.2: GKE Standard zonal, N2D AMD Milan, dengan perbaikan *release channel* dan profil
  HPA.

### 23.5.3 Blok dan urutan

- **Blok penuh** = delapan konfigurasi (B1-mati, CPU-mati, laju-mati, laju-mati-T, B1-hidup, CPU-hidup, laju-hidup,
  dilayani-hidup) dalam urutan acak ber-*seed* (paling jauh ±2,5 jam antar-*run*; 8 × 18,5 menit). Ada 10 blok penuh (R31).
- **Blok H3** = CPU-hidup dan laju-hidup saja, dalam urutan acak (±37 menit). Ada b_H3 − 10 blok H3 (R47).
- **Perluasan deskriptif (23.5.6):**
  - **Blok λp2:** enam konfigurasi dasar (B1, CPU, laju diterima × mati/hidup) pada λp2 = 1,5 × C, urutan acak. Ada
    3 blok (R48, R49).
  - **dilayani-mati** ditambahkan ke 3 dari 10 blok penuh, dipilih acak dengan *seed* sebelum kampanye. Blok itu berisi
    9 konfigurasi (±2,8 jam). Uji konfirmatori di blok itu tidak berubah.
- Urutan semua blok diacak di dalam sesi; sesi dicatat sebagai blok tingkat atas.
- Setiap uji memakai blok yang memuat kedua konfigurasinya: RM1 dan RM4 di 10 blok penuh, H3′ di semua b_H3 blok. Selisih
  tetap dihitung di dalam blok.
- **Kepekaan per sesi (v0.5.5, MF-1):** T_CPU dikalibrasi per *node* `sut` (23.8 butir 5), jadi estimasi HL H3′ per sesi
  juga dilaporkan sebagai kepekaan pra-registrasi. Putusan memakai semua blok.
- **Kepekaan jenis blok (v0.5):** H3 memakai dua jenis blok (10 blok penuh ±2,5–2,8 jam dan 7 blok H3 ±37 menit). Estimasi HL
  H3′ per jenis blok dilaporkan sebagai cek kepekaan pra-registrasi; putusan memakai semua blok.
- Pengacakan, *seed*, dan *run* ulang memakai `k2_runner.py make_plan` dan `run_plan`. `make_plan` diperluas untuk blok
  dengan himpunan konfigurasi berbeda (23.12).
- Efek berurutan (misalnya *run* tanpa *shedding* sebelum *run* lain) dicek dengan korelasi residu *lag*-1 dan
  "konfigurasi *run* sebelumnya" sebagai kovariat, seperti Part 19 §19.3.11 (eksploratori).

### 23.5.4 Yang tidak disamakan (isi paket tiap kontras)

**H1b dan H2 (konfigurasi tanpa *shedding*)**

| Mekanisme | CPU-mati | laju-mati | Akibat |
|---|---|---|---|
| Jalur metrik | **(v0.5.3)** kubelet → *metrics-server* v0.9.0 yang dipasang sendiri, resolusi 15 s (R21; sampai v0.5.2: *metrics-server* atau `gke-metrics-agent` GKE [BD]) | aplikasi `/metrics` → Prometheus → aturan perekaman → *adapter* | kesegaran berbeda; diukur sekali di *ladder* (cek 17) |
| ***Endpoint* metrik (v0.5)** | tidak bergantung aplikasi | `/metrics` *sync* di *threadpool* anyio 40 dan *event loop* bersama permintaan; *scrape* gagal setelah `scrape_timeout` 10 s; deret basi ditandai Prometheus | inilah penjelasan saingan yang diuji H5 |
| *Pod* NotReady | *pod* pertama: NotReady paling cepat ±75 s setelah *onset* (R39), jadi umurnya ≥ ±340 s, di atas periode inisialisasi 5 menit, sehingga CPU-nya tetap dipakai. *Pod* baru yang runtuh selalu berada di dalam periode inisialisasi selama jendela beban, jadi disisihkan dan dihitung 0 saat *scale-up* [F, dok HPA dan kode `groupPods`] | *pod* tanpa metrik = 0 saat *scale-up*; tanpa aturan *readiness* | mekanisme yang menentukan adalah perlakuan *pod* baru; syarat `STABILIZE_WAIT` ≥ 120 s dan R39 dipra-registrasi (23.5.2) |
| *Readiness* sebagai *shedding* kasar | *pod* NotReady keluar dari Endpoints, sehingga beban pindah ke *pod* lain | sama | bagian dari sistem "mati"; ditulis di lembar konstruk (gerbang 1 e) |
| Saat kewalahan | CPU mentok di *limit* 500m (rasio maks ±1,8 × T_CPU) | penghitung diterima terus naik selama aplikasi masih menerima, lalu hilang bila *scrape* gagal | inilah yang diuji |

**H5 (laju-mati vs laju-mati-T)**

| Mekanisme | laju-mati | laju-mati-T | Akibat |
|---|---|---|---|
| Penghitung, aturan perekaman, *adapter*, HPA, L\*, K = 0, *probe* | sama | sama | disamakan |
| Server `/metrics` | Instrumentator, *sync*, *threadpool* anyio + *event loop* bersama | `start_http_server`, *thread daemon* sendiri | inilah yang diuji H5 |
| Port yang di-*scrape* | port layanan | `METRICS_PORT` saja (*relabel*) | cacat implementasi bila deret ganda (DQ, 23.10) |
| GIL dan CPU *limit* | sama | *thread* metrik tetap berbagi GIL dan kuota CPU kontainer | *scrape* belum tentu bertahan; justru itu yang diukur |

**H3′ (laju-hidup vs CPU-hidup = H2p; sampai v0.5.5 H3)**

| Mekanisme | CPU-hidup (H2p) | laju-hidup | Akibat |
|---|---|---|---|
| Jalur, jendela, tipe metrik, deret aturan, titik pemicu **tunak** | sama | sama | disamakan |
| Titik pemicu pada transien (v0.5.5, MF-1) | CPU jenuh dibatasi *limit* (0,41–0,50 *core* pada kedua klaster *ladder*). **Batas rasio CPU = CPU jenuh / T_CPU** bergantung pada CPU per permintaan *host* lewat T_CPU: 1,43–1,53 di 10-31; ±2,0 bila CPU per permintaan seperti 10-30 dan T_CPU dikalibrasi ulang | **batas rasio laju = λp / L\* = 1,875** (tetap) | bagian paket jenis sinyal, bukan "pemicu setara". Pada N_perlu = 2 selisihnya tinggal evaluasi pemicu pertama (≤ 15 s), dan tandanya dapat berbeda antar-*host* (tinjauan pasca-*ladder* §2.2, §5.2). Kedua batas rasio dilaporkan per sesi (23.5.5). Sampai v0.5.4: "rasio ≤ ±1,75; ±35 s vs ±22 s" (r = 2,1) |
| Kalibrasi T_CPU (v0.5.5, MF-1) | T_CPU sesi = CPU H2p terukur pada 1,1 × L\* / 1,1 di *node* `sut` sesi itu (cek pemicu 23.8 butir 5, sebelum *run* pertama) | L\* tetap | menjaga "titik pemicu tunak yang sama" di setiap *host*; T_CPU yang berlaku tercatat per *run* |
| Visibilitas *pod* baru | H2p selalu membuang *pod* sampai Ready ≥ 60 s; masuk deret +64 … +78 s setelah Ready [F, kind Part 21 V32] | deret kedatangan muncul +4 … +31 s setelah Ready; nilai > 0 baru +20 … +46 s | bagian paket jenis sinyal (seperti K2 §19.4.6); kovariat per *run* |
| g(N): CPU per permintaan naik bila beberapa *pod* berbagi satu *node* | target dikalibrasi pada 1 *pod*, jadi pada keputusan kedua dan seterusnya CPU dapat memicu lebih awal | tidak terpengaruh | indikasi kind 1,25–1,9 × (Part 19 §19.3.1) [F, indikatif]; kovariat R38; arahnya membantu CPU |
| Saat kewalahan | CPU naik oleh biaya menolak, lalu mentok di *limit* | laju diterima terus naik | inilah makna sinyal yang diuji |

**H4a (laju-hidup vs dilayani-hidup)**

| Mekanisme | laju selesai | laju diterima | Akibat |
|---|---|---|---|
| Jalur, jendela, tipe metrik, grup aturan, L\* | sama | sama | disamakan |
| Saat menghitung | respons selesai (tertinggal sebesar latensi, < 1 s di bawah C) | saat masuk aplikasi | bagian dari "letak penghitung" |
| Permintaan yang ditolak | tidak terhitung | terhitung | inilah yang diuji H4a |
| Batas atas nilai per *pod* | plato P (rasio jenuh P / (1,1 × L\*)) | tidak terbatas | H4a hampir ditentukan rasio ini; karena itu klaimnya bersyarat (S13). **v0.5.5 (MF-3):** P dibaca dari B1-hidup di blok penuh yang sama, karena plato bergeser antarklaster (41,8 vs 43,9 req/s) sedangkan L\* tetap |

H3′ karena itu ditulis "jenis sinyal pada jalur dan titik pemicu tunak yang sama, termasuk dinamika transien, visibilitas
*pod* baru, dan g(N)", seperti S K2. H2 ditulis "CPU sebagaimana dibaca HPA dari platform vs laju yang dihitung aplikasi
dan dilayani jalur permintaan".

### 23.5.5 Keluaran sekunder dan mekanisme

- **T_cukup (v0.5: dua definisi, keduanya dilaporkan):**
  - **T_cukup-Ready:** detik dari *onset* (k6 t 120 s) sampai jumlah *pod* Ready ≥ N_perlu = ⌈λp / C_SLO⌉ untuk pertama kali;
  - **T_cukup-sehat:** sama, tetapi hanya menghitung *pod* Ready yang tidak runtuh (laju selesai per *pod* ≥ ½ × laju
    diterima per *pod*). Tanpa *shedding*, *pod* runtuh dapat sempat Ready lagi, sehingga definisi pertama melebih-lebihkan
    kapasitas.
  - Keduanya disensor 420 s bila tidak tercapai di jendela beban. Ini keluaran "*time-to-scale*" yang disebut RM1 proposal.
- **Status sinyal tiga komponen** per *run* (deret waktu setelah *onset*):
  1. **metrik tidak tersedia bagi HPA:** `ScalingActive=False` dengan alasan `FailedGetPodsMetric`/`FailedGetResourceMetric`,
     atau `up` = 0;
  2. **metrik tersedia tetapi kurang:** rasio nilai di `status.currentMetrics` terhadap laju k6 per *pod* Ready (untuk laju),
     dan saat rasio metrik/target pertama kali > 1,1;
  3. ***pod* NotReady.**

  "Buta bagi HPA" = (1), atau (2) dengan nilai terbaca < 1,1 × L\* saat laju k6 per *pod* > 1,1 × L\*. Ketiga komponen
  dilaporkan terpisah.
- **Komposisi permintaan buruk:** ditolak (503), *timeout*/gagal lain, dan lambat (> SLO); ditambah O1 (detik di atas SLO),
  *error rate*, dan *goodput* bernama, untuk RM1 proposal.
- **Replika-detik dan CPU-detik** di jendela beban; replika Ready maksimum.
- **Kovariat per *run*:** umur *pod* pertama saat *onset*; setiap transisi Ready; fase HPA; masuk deret setelah Ready;
  CPU per *pod* per N (R38).
- **Efek perlindungan langsung *shedding*:** B1-mati − B1-hidup (HL, interval 95%), deskriptif.
- **Kalibrasi dan plato (v0.5.5, MF-1, MF-3):**
  - T_CPU yang berlaku per *run*;
  - per sesi: batas rasio CPU (median CPU H2p per *pod* B1-hidup pada k6 t 190–540 s dibagi T_CPU) dan batas rasio laju
    (λp / L\*);
  - per blok penuh: rasio jenuh (median laju selesai per *pod* B1-hidup pada k6 t 190–540 s dibagi 1,1 × L\*);
  - dihitung `k2_topik_a.b1_hidup_plateaus` dari ekspor yang sudah ada.

### 23.5.6 Perluasan deskriptif

Tujuan: menunjukkan seberapa jauh klaim bergantung pada tingkat beban, dan membaca H4b, tanpa menambah uji atau aturan
putusan. Kedua perluasan **tidak** dipakai untuk menguji hipotesis dan dilaporkan dengan label "deskriptif" di BAB 4.
Hasilnya **tidak** menentukan cakupan klaim konfirmatori (cakupan klaim H1 ditentukan H5, yang konfirmatori sejak v0.5).

**Aturan bacaan bersama (R51).** Tanpa interval 95%, karena dengan n = 3 interval eksak terlebar (selisih Walsh terkecil
sampai terbesar) hanya berkeyakinan 1 − 2/8 = 75% [H].
- **searah** bila ketiga selisih blok bertanda sama dengan tanda acuan; **campuran** bila tidak.
- Peluang "searah" secara kebetulan tanpa efek, dengan tanda acuan yang tetap = (1/2)³ = **0,125** [H].
- Jadi "searah" hanya berarti konsisten, bukan bukti efek.

**A. Tingkat beban kedua λp2 = 1,5 × C_SLO (3 blok × 6 konfigurasi).**
- **Bentuk *run*:** *spike* yang sama (λ0 = 0,2 × C, naik 10 s, tahan 410 s, ekor 180 s), hanya puncaknya λp2.
- **Syarat** (dari langkah *ladder* tunak yang sudah ada di putaran 1 dan 2; tanpa transien tambahan):
  - λp2 ≥ λ_buta_mati + 0,1 × C (tanpa *shedding* masih runtuh);
  - B1-hidup tidak runtuh pada λp2 (R45);
  - λp ≥ 1,8 × C.
  - Bila salah satu tidak terpenuhi, perluasan A dibatalkan dan dicatat bertanggal sebelum pilot (R48).
- **Yang dilaporkan:**
  - fraksi buruk per konfigurasi;
  - selisih S1a, S1b, S2, S3 per blok dan mediannya;
  - status sinyal tiga komponen;
  - δ(r2) = δ_min(1,5) = 0,0119 sebagai garis acuan.
- **Tanda acuan:** tanda estimasi HL tingkat utama.
- **Pertanyaan yang dijawab:** apakah pola tingkat utama (prasyarat *shedding*, urutan sinyal) tetap terlihat pada
  kelebihan beban yang lebih ringan, di dekat titik runtuh tanpa *shedding*.

**B. Laju selesai tanpa *shedding* (dilayani-mati, 3 *run* di 3 blok penuh + 1 *run* pilot; bacaan H4b).**
- **Kontras:** S4b = dilayani-mati − laju-mati, ditambah dilayani-mati − B1-mati di blok yang sama.
- **Tanda acuan:** S4b > 0 (laju diterima lebih baik), prediksi [P].
- **Dugaan sebelum data** [P]: laju selesai per *pod* di pilot K1 hanya 7,7–11,5 req/s, jauh di bawah 1,1 × L\* ≈ 44, jadi
  dilayani-mati ≈ B1-mati. Karena itu S4b ≈ S1b, dan informasinya rangkap dengan H1b. Inilah alasan H4b diturunkan dari uji
  ke bacaan deskriptif.
- **Yang dilaporkan:** fraksi buruk per *run*, selisih per blok, status sinyal tiga komponen.

## 23.6 Aturan keputusan (dibekukan di gerbang 5)

- **Uji:** Wilcoxon *signed-rank* eksak pada selisih di dalam blok; selisih nol dibuang; estimasi Hodges–Lehmann dengan
  interval eksak 95% (`k2_stats.py`, sudah diuji silang dengan `scipy`, Part 21 §21.9.1).
- **Multiplisitas: tiga keluarga, satu per rumusan masalah konfirmatori.**
  - **RM1 = {H1, H5, H2}** (v0.5), Holm pada α satu sisi 0,025: p terkecil dibandingkan dengan 0,0083, berikutnya 0,0125,
    lalu 0,025.
    - **p_H1 = maks(p_H1a, p_TOST,H1b)**. p_TOST,H1b = maks dari dua uji satu sisi eksak atas S1b + δ > 0 dan δ − S1b > 0
      (Schuirmann 1987). Putusan H1 adalah konjungsi, jadi galat tipe I-nya ≤ α langkah Holm-nya (*intersection–union*,
      Berger 1982).
    - Alasan satu keluarga: ketiganya digabung menjadi satu kesimpulan RM1, dan koreksi diperlukan bila beberapa uji
      digabung menjadi satu kesimpulan (Bender & Lange 2001, dikutip Part 19 §19.4.8).
    - **Galat keluarga RM1 ≤ 0,025.** Di v0.4, H1b diuji di luar Holm, sehingga galatnya ≤ 0,05 (tinjauan v0.4 M-1).
    - Harga: bila p_H1 jatuh pada langkah Holm yang lebih ketat, kesetaraan H1b diuji dengan interval 97,5% atau 98,3%
      (23.7).
  - **RM2 = {H3′}** (v0.6), satu uji kesetaraan: interval HL eksak 95% (α 0,025 per sisi, TOST, Schuirmann 1987) dibaca
    terhadap ±m. Kesimpulan RM2 berdiri sendiri, jadi tidak perlu koreksi. Kehilangan pasangan B1 karena DQ tidak dapat
    memblokir H3′. Sampai v0.5.5: RM2 = {H3} berarah pada 0,025.
  - **RM4 = {H4a}** (v0.5), satu uji pada 0,025, bersyarat rasio jenuh (23.4).
- **Pernyataan galat:** setiap klaim konfirmatori (arah atau kesetaraan) dibuat pada tingkat ≤ 0,025 per arah, dan galat
  keluarga dikendalikan per rumusan masalah pada 0,025. Bila dua keluarga dibaca bersama (mis. "urutan berbalik" = RM1 +
  RM2), batas galat gabungannya ≤ 0,05; bila ketiganya dibaca bersama, ≤ 0,075 (Bonferroni atas keluarga). Ini ditulis di
  BAB 3.
- **Jumlah pasangan minimum:** p eksak terkecil dengan n pasangan adalah 1/2ⁿ.
  - RM1: langkah pertama Holm (0,0083) perlu **n ≥ 7** (1/128 = 0,0078; 1/64 = 0,0156).
  - H3′ dan H4a: perlu **n ≥ 6** (1/64 ≤ 0,025; interval HL eksak 95% juga baru ada mulai n = 6).
  - Dengan n di bawah batas setelah *run* hilang karena DQ, uji yang bersangkutan dilaporkan "tidak dapat diputuskan".
- **δ = δ_min(r) = (1 − 1/r) × 15 / 420**, dengan r = λp / C_SLO (0,0187 pada r = 2,1). **Label: DEC, konvensi K2 (P15,
  Part 19 §19.3.7).**
  - Turunan K2 mengandaikan *pod* yang kurang kapasitas tetap melayani C permintaan baik. Pada sistem ini itu tidak
    terjadi: laju buruk B1 0,888 (hidup) dan 0,996 (mati). Jadi satu siklus HPA 15 s bernilai 0,888 × 15 / 420 = 0,032
    sampai 0,996 × 15 / 420 = 0,036 fraksi buruk [H, tinjauan v0.4 M-2].
  - **δ = 0,0187 berarti ±setengah siklus HPA pada sistem ini** pada r = 2,1, dan kolom 2 × δ (0,037) ≈ satu siklus. **Pada
    r = 1,5 (berlaku sejak *ladder* 10-31, SR-17): δ = 0,0119 ≈ ⅓ siklus (m = 0,0290), dan 2 × δ ≈ 0,8 siklus.** Konvensi K2
    dipertahankan supaya konsisten dengan Part 19, dan karena δ yang lebih kecil konservatif untuk kesetaraan H1b.
  - Nilai yang sama dipakai untuk tingkat "bermakna" dan sebagai margin kesetaraan H1b. Tabel putusan memuat tingkat pada
    ½ × δ dan 2 × δ (≈ satu siklus) berdampingan, **sebagai bagian dari putusan**.

**Tingkat putusan uji arah H1a, H5, H2, dan H4a (v0.6: H3′ memakai kesetaraan, di bawah)** (fungsi `decision_level` K2 dengan α langkah Holm atau keluarga):
- **didukung (bermakna):** uji lolos dan estimasi HL ≥ δ;
- **didukung (kecil):** uji lolos dan HL < δ;
- **berlawanan:** ekor sebaliknya lolos pada tingkat yang sama;
- **tidak terbukti:** tidak lolos dan batas atas interval < δ (efek sebesar δ tersingkir);
- **tidak dapat disimpulkan:** selain itu.

**Margin kesetaraan H3′ (v0.6, R61): m = satu siklus HPA dalam satuan keluaran primer.**
- Rumus: m = median fraksi buruk B1-hidup × 15 s / 420 s. Nilai sementara 0,947 × 15 / 420 = **0,0338** dari transien
  10-31 (n = 1); K1 0,888 → 0,0317.
- Nilai m dibekukan dari median B1-hidup pilot sebelum gerbang 5 dan ditulis ke `k2-config.json` (`h3_margin`).
- Dasar: HPA hanya bertindak tiap 15 s (dok HPA). Batas kesetaraan diambil dari efek terkecil yang penting dan ditetapkan
  di muka (Lakens 2017).
- **δ dan m dipakai untuk hal berbeda.** δ = δ_min(r) (R27) tetap untuk uji berarah H1a, H5, H2, dan H4a serta margin
  H1b. m hanya untuk margin kesetaraan H3′. Alasannya: H3′ menanyakan apakah jenis sinyal mengubah hasil lebih dari yang
  dapat dibedakan HPA (satu siklus), bukan apakah ada selisih sekecil konvensi K2. Keduanya dijelaskan di BAB 3.

**Tingkat putusan H3′** (interval HL eksak 95% atas S3 di semua blok yang memuat pasangannya):
- **setara secara praktis:** interval di dalam (−m, m);
- **laju unggul secara praktis:** batas bawah > m;
- **CPU unggul secara praktis:** batas atas < −m;
- **tidak dapat disimpulkan:** selain itu;
- **tidak dapat diputuskan:** n < 6 setelah DQ.

Tabel putusan juga memuat tingkat pada ½ × m dan 2 × m, dan uji berarah Wilcoxon S3 > 0 dilaporkan deskriptif. Sampai
v0.5.5, H3 dibaca dengan lima tingkat berarah pada δ (laju unggul bermakna/kecil, CPU unggul, keunggulan laju ≥ δ
tersingkir, tidak dapat disimpulkan).

**Bacaan H1b (v0.5)**, memakai interval HL pada tingkat 1 − 2α, dengan α = langkah Holm tempat p_H1 diputuskan:
- **setara secara praktis:** interval di dalam (−δ, δ);
- **terbantah:** batas bawah > δ (laju jelas membantu tanpa *shedding*);
- **membantu kecil:** 0 < batas bawah ≤ δ dan interval tidak di dalam (−δ, δ);
- **tidak dapat disimpulkan:** selain itu.

**Putusan H1:**
- **didukung:** H1a didukung dan H1b setara secara praktis, serta p_H1 lolos Holm;
- **didukung sebagian:** H1a didukung dan H1b "membantu kecil";
- **tidak didukung:** H1b "terbantah", atau H1a tidak terbukti atau berlawanan;
- **tidak dapat disimpulkan:** selain itu, termasuk H1b "tidak dapat disimpulkan".

**Catatan lantai.** Bila H1b "setara" sementara B1-mati dan laju-mati sama-sama ≥ 0,95 fraksi buruk, kalimatnya ditulis
"keduanya runtuh", bukan "laju tidak memberi manfaat" dalam arti umum. **(v0.5.5, MF-2)** Bila laju-mati-T juga
≥ 0,95, kalimatnya "ketiganya runtuh (B1-mati, laju-mati, laju-mati-T)": letak *endpoint* tidak memulihkan penskalaan.

**Kalimat untuk naskah, ditetapkan di muka.**

RM1, bagian H1 dan H5:

| H1 | H5 | Kalimat simpulan |
|---|---|---|
| didukung | tidak terbukti | Tanpa *shedding*, HPA laju yang dihitung aplikasi tidak memberi manfaat praktis (keduanya runtuh), juga bila metrik dilayani di *thread* terpisah. *Shedding* adalah prasyarat sinyal laju yang dihitung aplikasi pada layanan ini, pada ambang di atas laju penerimaan aplikasi saat kewalahan (S14; SR-3, 2026-11-01). |
| didukung | didukung (bermakna) | Tanpa *shedding*, HPA laju buta karena *endpoint* metrik berbagi jalur permintaan: dengan *endpoint* terpisah, laju lebih baik. *Shedding* adalah prasyarat hanya untuk metrik yang dilayani jalur permintaan. *(sampai v0.5.4 baris ini juga untuk "kecil")* |
| didukung | didukung (kecil) | Dengan *endpoint* metrik terpisah, fraksi buruk lebih rendah secara statistik, tetapi selisihnya < δ: letak *endpoint* tidak terbukti memulihkan penskalaan. *Shedding* tetap prasyarat sinyal laju yang dihitung aplikasi pada ambang ini. *(ditambahkan 2026-10-31, keputusan pemilik; MF-2)* |
| didukung | tidak dapat disimpulkan / berlawanan | *Shedding* tampak sebagai prasyarat, tetapi peran letak *endpoint* metrik tidak dapat disimpulkan; klaim dibatasi pada metrik yang dilayani jalur permintaan (S1). |
| didukung sebagian | apa pun | Tanpa *shedding*, laju sedikit membantu (< δ); prasyarat tidak mutlak. H5 dibaca menurut tingkatnya. |
| tidak didukung | apa pun | *Shedding* bukan prasyarat sinyal laju pada rancangan ini (laju jelas membantu tanpa *shedding*, atau tidak membantu dengan *shedding*). |
| tidak dapat disimpulkan | apa pun | Peran *shedding* sebagai prasyarat tidak dapat disimpulkan; efek terkecil yang terdeteksi dilaporkan. |
| tidak dapat disimpulkan karena H1a atau TOST H1b tidak dapat diputuskan (pasangan kurang) | apa pun | Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6), jadi uji ini tidak memberi kesimpulan. *(ditambahkan 2026-10-28, keputusan pemilik; Part 24 G-2)* |

RM1, bagian H2:

| H2 | Kalimat simpulan |
|---|---|
| didukung (bermakna) | Tanpa *shedding*, HPA CPU lebih andal daripada HPA laju, dengan selisih ≥ δ (±⅓ siklus HPA pada r = 1,5). |
| didukung (kecil) | Tanpa *shedding*, HPA CPU lebih baik secara statistik, tetapi selisihnya < δ. |
| tidak terbukti / berlawanan | Tanpa *shedding*, HPA CPU tidak lebih andal (keduanya gagal, atau CPU lebih buruk). |
| tidak dapat disimpulkan | Tidak dapat disimpulkan; efek terkecil yang terdeteksi dilaporkan. |
| tidak dapat diputuskan | Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6), jadi uji ini tidak memberi kesimpulan. *(ditambahkan 2026-10-28, keputusan pemilik; Part 24 G-2)* |

RM2:

| H3′ (v0.6) | Kalimat simpulan |
|---|---|
| setara secara praktis | Dengan *shedding*, pada beban satu langkah penskalaan, jenis sinyal (CPU vs laju) tidak mengubah fraksi buruk lebih dari satu siklus HPA, pada jalur dan titik pemicu tunak yang sama. |
| laju unggul secara praktis | Dengan *shedding*, laju mengungguli CPU lebih dari satu siklus HPA pada jalur dan titik pemicu tunak yang sama. |
| CPU unggul secara praktis | Dengan *shedding*, CPU mengungguli laju lebih dari satu siklus HPA pada jalur dan titik pemicu tunak yang sama. |
| tidak dapat disimpulkan | Tidak dapat disimpulkan: interval selisih tidak seluruhnya di dalam ±m dan tidak seluruhnya di luar ±m; estimasi dan interval dilaporkan. |
| tidak dapat diputuskan (n kurang) | Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6), jadi uji ini tidak memberi kesimpulan. *(ditambahkan 2026-10-28, keputusan pemilik; Part 24 G-2)* |

Kalimat H3 berarah sampai v0.5.5 dipindah ke riwayat 23.19.

**Syarat tafsir RM2 (v0.5.5, MF-1).**
- Setiap kalimat RM2 disertai tiga hal dari 23.5.5: T_CPU per sesi, batas rasio CPU per sesi, dan batas rasio laju.
- HL H3′ per sesi dilaporkan.
- Frasa "pada jalur dan titik pemicu tunak yang sama" hanya berlaku untuk sesi yang T_CPU-nya dikalibrasi di *node*
  `sut`-nya sendiri (23.8 butir 5).

RM4 (v0.5, bersyarat):

**Rasio jenuh terukur (v0.5.5, MF-3)** = median laju selesai per *pod* B1-hidup pada k6 t 190–540 s, dibagi 1,1 × L\*,
untuk setiap blok penuh kampanye.
- Baris "< 1" dipakai bila semua rasio per blok < 1, dan baris "≥ 1" bila semua ≥ 1. Selain itu dipakai baris "kedua
  sisi 1".
- Angka *ladder* (10-30: 0,997; 10-31: 1,056) hanya prediksi sebelum pilot.

| Rasio jenuh terukur | H4a | Kalimat simpulan |
|---|---|---|
| < 1 | didukung (bermakna) | Pada ambang laju di atas plato satu *pod* (L\* ≥ P / 1,1), HPA laju yang dihitung sesudah titik *shedding* tidak dapat memicu penskalaan dari satu *pod*, jadi pada ambang itu penghitung harus berada sebelum titik *shedding*. Pada ambang lebih rendah (K1: 0,3 × C) laju selesai bekerja. |
| < 1 | didukung (kecil) / tidak terbukti / tidak dapat disimpulkan | Prediksi aritmetika ambang tidak terlihat pada keluaran sebesar δ; dilaporkan dengan lintasan replika dilayani-hidup. |
| < 1 | berlawanan | Dengan *shedding*, laju selesai lebih baik daripada laju diterima pada ambang ini; prediksi aritmetika ambang tidak terlihat. *(ditambahkan 2026-10-28, keputusan pemilik; Part 24 G-1)* |
| < 1 | tidak dapat diputuskan | Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6), jadi uji ini tidak memberi kesimpulan. *(ditambahkan 2026-10-28, keputusan pemilik; Part 24 G-1, G-2)* |
| ≥ 1 | apa pun | HPA laju selesai dapat menskalakan pada ambang ini (rasio ≥ 1). Hasil H4a dilaporkan menurut tingkatnya, dengan catatan bahwa syarat S13 tidak terpenuhi, jadi tidak ada klaim "harus sebelum titik *shedding*". |
| kedua sisi 1 | apa pun | Ambang berada di tepi plato satu *pod*: rasio jenuh per blok berada di kedua sisi 1, jadi laju selesai menskalakan di sebagian *run* dan terlambat. Hasil H4a dilaporkan menurut tingkatnya bersama lintasan replika dilayani-hidup; tidak ada klaim "harus sebelum titik *shedding*". *(ditambahkan 2026-10-31, keputusan pemilik; MF-3)* |

**Klaim gabungan RM1 + RM2 (v0.6).** Klaim ini ditulis sebagai dua temuan yang berdampingan, **bukan uji interaksi**,
karena CPU-mati (Resource) dan CPU-hidup (H2p) membaca CPU lewat jalur berbeda (23.5.1). Galat gabungan ≤ 0,05.

| H2 | H3′ | Cabang | Kalimat simpulan |
|---|---|---|---|
| didukung (bermakna) | setara secara praktis | penyamaan | *Shedding* menyamakan sinyal: tanpa *shedding* CPU lebih andal daripada laju, dan dengan *shedding* keunggulan itu hilang (kedua sinyal setara dalam satu siklus HPA). |
| didukung (bermakna) | laju unggul secara praktis | berbalik | Urutan sinyal berbalik: tanpa *shedding* CPU lebih andal, dengan *shedding* laju lebih andal lebih dari satu siklus HPA. |
| didukung (bermakna) | CPU unggul secara praktis | CPU tetap | *Shedding* tidak menghapus keunggulan CPU: CPU lebih andal, dengan maupun tanpa *shedding*. |
| didukung (bermakna) | tidak dapat disimpulkan / diputuskan | — | Tanpa *shedding* CPU lebih andal; dengan *shedding* perbedaan laju dan CPU tidak dapat disimpulkan atau diputuskan. Tidak ada klaim gabungan. |
| selain bermakna | apa pun | — | Tidak ada klaim gabungan: keunggulan CPU tanpa *shedding* tidak bermakna. |

Sampai v0.5.5: klaim "urutan sinyal berbalik" hanya ditulis bila H2 didukung (bermakna) **dan** H3 laju unggul
(bermakna). Di v0.6 klaim itu tetap ada sebagai cabang "berbalik", dengan ambang yang lebih ketat (> m).

## 23.7 Daya dan jumlah blok

**Aturan:**
- **10 blok penuh** (R31): RM1 butuh n ≥ 7; cadangan 3 pasangan (R32, berbasis laju gagal DQ terukur).
- **v0.6 (H3′, R47): b_H3′ = min(max(10, b′_perlu), b_max).**
  - b′_perlu = b terkecil dengan P(setara) ≥ 0,8 bila S3 = δ_min(r), yaitu efek kecil yang diperkirakan model, dengan SD
    selisih 0,024 (proksi K1 seperti v0.5) dan m sementara.
  - **Pada r = 1,5 (*ladder* 10-31): m sementara 0,0338, δ 0,0119, b′_perlu = 13**, P(setara) 0,71 pada b = 10 [H,
    `k2_topik_a.b_rule_equiv` pada data *ladder* 10-31, 20.000 ulangan]. Kepekaan SD: 0,031 → 19; 0,037 → 26 [H,
    tinjauan pasca-*ladder* §10.2].
  - Pemilihan b dari varians pilot (tinjauan SR-10, sesuai protokol gerbang 4) belum diputuskan pemilik; sampai itu
    diputuskan, berlaku proksi K1.
  - Butir di bawah ini adalah aturan H3 berarah sampai v0.5.5 (riwayat).
- **b_H3 = min(max(10, b_perlu), b_max)** blok untuk pasangan H3 (R47). b_perlu = b terkecil dengan daya ≥ 0,8 untuk H3 pada
  efek δ dan SD selisih 0,024 (proksi K1, konvensi K2 P23). b_max = min(b_kalender, b_anggaran) seperti Part 19 §19.3.7;
  satu blok H3 tambahan = 2 *run* ≈ 0,62 jam klaster ≈ US$0,46 [H].
- **Pada r = 2,1: δ = 0,0187, b_perlu = 17** [H, `k2_sim.py power --r 2.1`: daya 0,826 pada b = 17; 0,57 pada b = 10].
  Bila R04 menurunkan λp, b_perlu dihitung ulang dari r baru (r = 1,8 → 22; r = 1,5 → 36; Part 19 §19.3.7) sebelum pilot.
- **Kepekaan δ (v0.5):** dengan δ satu siklus (0,032), b_perlu hanya 8 (daya 0,84) [H, tinjauan v0.4]. Jadi b_H3 = 17
  konservatif terhadap arti δ yang lebih longgar.
- Bila b_perlu > b_max, efek terkecil yang terdeteksi pada b terpilih dibekukan di muka.

Dasar [H, simulasi 2026-10-26 dan 2026-10-27: `simB.py`, `simC.py` di *scratchpad* sesi; `k2_sim.py`/`k2_stats.py` tanpa
perubahan]: uji eksak satu sisi; selisih diasumsikan normal; sebaran diambil dari K1 sebagai proksi.

**RM1 pada 10 blok** (Holm atas {H1, H5, H2}: 0,0083 → 0,0125 → 0,025; 40.000 ulangan per skenario):

| Skenario (proksi K1) | P(H1 lolos) | P(H5 lolos) | P(H2 lolos) |
|---|---|---|---|
| Semua laju tanpa *shedding* runtuh: S1a 0,79 (SD 0,037), S1b 0 (SD 0,005), S5 0 (SD 0,005), S2 0,60 (SD 0,15) | 1,00 | 0,03 | 1,00 |
| Sama, SD H1b 0,014 | 0,75 | 0,02 | 1,00 |
| laju-mati-T menskalakan: S5 0,50 (SD 0,15) | 1,00 | 1,00 | 1,00 |
| laju-mati-T sebagian: S5 0,19 | 1,00 | 0,93 | 1,00 |
| S2 0,19 dan S5 0,19 | 1,00 | 0,92 | 0,92 |
| laju-mati membantu: S1b 0,10 (SD 0,10), S2 0,30, S5 0,10 | 0,00 (benar: H1 tidak didukung) | 0,28 | 0,99 |

- **P(setara H1b)** pada S1b = 0 dan SD 0,014: 0,91 dengan interval 95%; 0,75 dengan interval 97,5%; 0,66 dengan interval
  98,3% [H]. Pada SD ≤ 0,005 (keduanya runtuh): ≈ 1,00 pada semua tingkat.
- **Bacaan H1b** pada S1b = 0,05 / 0,10 / 0,30 (SD 0,10 / 0,10 / 0,15), interval 95% [H, tinjauan v0.4 Lampiran A]:
  - "terbantah" (batas bawah > δ): 0,14 / 0,61 / 1,00;
  - "membantu kecil": 0,15 / 0,17 / 0,00.
- **Catatan H2:** di dekat batas 0,996 sebaran normal tidak cocok. Wilcoxon menilai tanda dan peringkat, jadi H2 lolos
  selama CPU-mati < laju-mati di setiap blok, bahkan bila selisihnya kecil. Karena itu H2 dibaca terhadap δ (bermakna/kecil),
  bukan hanya lolos/tidak.

**RM4 pada 10 blok** (H4a, satu uji pada 0,025): bila rasio jenuh < 1, S4a ≈ 0,79 (dilayani-hidup ≈ B1-hidup 0,888;
laju-hidup ±0,10), SD 0,037, lolos ≈ 1,00. Bila rasio ≥ 1, S4a lebih kecil dan dapat bimodal antar-*run*; tidak ada angka
daya yang ditulis untuk kasus itu, dan b tidak diubah.

**Peluang P(setara) H3′ (v0.6)** (interval HL 95% di dalam ±m, m = 0,0338; 20.000 ulangan per sel) [H, tinjauan
pasca-*ladder* §10.2]:

| Skenario | b = 10 | b = 13 | b = 17 | b = 24 |
|---|---|---|---|---|
| S3 = 0, SD 0,024 | 0,94 | — | 1,00 | 1,00 |
| S3 = δ (0,0119), SD 0,024 | 0,71 | ±0,8 | 0,93 | 0,99 |
| S3 = 2δ (0,024), SD 0,024 | 0,20 | — | 0,33 | 0,47 |
| S3 = m (efek satu siklus; seharusnya **tidak** setara) | 0,03 | — | 0,02 | 0,02 |
| S3 = 0, SD 0,037 | 0,46 | — | 0,85 | 0,97 |

**Riwayat (H3 berarah sampai v0.5.5). Peluang tiap tingkat putusan H3** (bermakna / kecil / CPU unggul / tersingkir / tidak dapat disimpulkan; 40.000 ulangan
per sel):

| S3 sebenarnya | b_H3 = 17, SD 0,024 | b_H3 = 17, SD 0,031 | b_H3 = 17, SD 0,037 | b_H3 = 10, SD 0,024 |
|---|---|---|---|---|
| 0 | 0 / 0,02 / 0,02 / 0,80 / 0,15 | 0,01 / 0,02 / 0,02 / 0,59 / 0,37 | 0,01 / 0,01 / 0,02 / 0,44 / 0,51 | 0,01 / 0,02 / 0,02 / 0,55 / 0,40 |
| 0,01 | 0,07 / 0,26 / 0 / 0,25 / 0,41 | 0,11 / 0,10 / 0 / 0,17 / 0,61 | 0,12 / 0,04 / 0 / 0,13 / 0,71 | 0,10 / 0,11 / 0 / 0,16 / 0,62 |
| δ = 0,0187 | 0,50 / 0,32 / 0 / 0,02 / 0,16 | 0,47 / 0,14 / 0 / 0,02 / 0,37 | 0,41 / 0,05 / 0 / 0,02 / 0,52 | 0,44 / 0,14 / 0 / 0,02 / 0,40 |
| 0,03 | 0,97 / 0,03 / 0 / 0 / 0 | 0,91 / 0,04 / 0 / 0 / 0,05 | 0,83 / 0,02 / 0 / 0 / 0,14 | 0,89 / 0,04 / 0 / 0 / 0,07 |
| 0,05 | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 |
| 0,063 (K1) | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 | 1,00 / 0 / 0 / 0 / 0 |

**Bacaan.**
- Pada b_H3 = 17 dan SD proksi, H3 informatif ke kedua arah. Bila S3 = 0, efek ≥ δ tersingkir dengan peluang 0,80. Bila
  S3 = δ, uji lolos dengan peluang 0,82.
- **Kepekaan SD (ditulis di muka):**
  - SD 0,031 (tak berpasangan K1): daya pada δ turun ke 0,61, dan "tidak dapat disimpulkan" naik ke 0,37.
  - SD 0,037 (batas atas 80% SD K1, faktor Browne seperti K2): 0,46 dan 0,52.
  - b_perlu pada kedua SD itu 26 dan 35. Tambahannya murah (2 *run* per blok), tetapi aturannya tetap memakai proksi K2
    agar konsisten dengan Part 19. Efek terkecil yang terdeteksi dilaporkan bersama hasil.
- Proksi SD K1 berasal dari pasangan per *rep* di blok *rep* ±12 jam, jadi kemungkinan konservatif untuk blok ±2,5 jam [P].
- Tidak ada pemicu tertulis untuk menaikkan b dari data pilot, supaya b tidak bergantung data pilot.
- **Perluasan deskriptif (23.5.6) tidak punya target daya.** Jumlah 3 blok dipilih dari biaya (R49), dan tafsirnya dibatasi
  aturan R51. Perluasan itu tidak mengubah b, b_H3, atau tingkat galat uji konfirmatori.

## 23.8 *Ladder* (cek parameter gerbang 1–2; satu hari)

Cara dan perkakas sama dengan Part 22, satu layanan saja (v0.5.3: perintah *cloud* Part 22 khusus GKE; padanannya di EKS
ada di `scripts/k2/aws/`, Part 24 §24.13.4; v0.5.4: lembar perintah EKS di Part 24 §24.13.11, dan seperti Part 22
*ladder* dijalankan dari VM *runner*). Langkah 150 s (2 menit + jeda 30 s), *overhead* 165 s per
pemanggilan, transien 19,5 menit, jeda operator 5 menit per pemanggilan (Part 22 §22.6, §22.8). Tidak ada penyetelan
skala *carrier*: skala tetap 1,0 (R13), dan p95 pada laju rendah hanya dicatat dari langkah putaran 1. Semua *ladder*
memakai *image* terkunci yang sama dengan kind, dengan penghitung diterima.

| # | Langkah | Isi | Menit |
|---|---|---|---|
| 0 | Persiapan | klaster, *stack*, *pre-pull*, catatan gerbang 1 (versi, `pip freeze` *image*, DaemonSet `sut`, mode kube-proxy, model CPU, parameter layanan R39–R44, R54, R55). **v0.5.3 (EKS):** juga versi dan *platform version* EKS, AMI dan disk *node*, versi *add-on*, *metrics-server* Available tanpa `--kubelet-insecure-tls`; tanpa *event* `HpaProfilePerformance` dan `gke-metrics-agent` (khusus GKE). **v0.5.4:** cek [BD] Part 24 §24.13.6 yang butuh klaster (BD-1–BD-5, BD-8, BD-9) dijalankan di sini; BD-1 yang gagal adalah titik henti sebelum langkah 1 (*node group* ke 0, pemilik memilih aturan cadangan). Lama pembuatan klaster EKS belum diukur; angka 60 menit berasal dari rencana GKE | 60 |
| 1 | Putaran 1, *shedding* mati (`--max-inflight 0`) | *grid* naik {0,2; 0,4; 0,6; 0,8; 0,9; 1,0; 1,1; 1,2; 1,3; 1,5; 2,1} × C_pred, dengan C_pred = 50 req/s (nilai K1). Langkah runtuh sengaja di akhir *grid*, karena *pod* yang kolaps dapat tetap sakit melewati jeda 30 s (Part 08 §8.5); putaran 2 memakai *Deployment* baru | 30,25 |
| 1b | Putaran 1, laju-mati-T (v0.5) | *Deployment* baru dengan `METRICS_PORT`; langkah 1,5 dan 2,1 × C_pred; dicatat `up` port metrik, penghitung diterima terhadap laju k6, dan antrean *accept* | 7,75 |
| 2 | Putaran 2, *shedding* hidup (K = ⌈C₁ × SLO⌉) | {0,2; 0,4; 0,6} × C₁ (1 ulangan) + {0,8; 0,9; 1,0; 1,1; 1,2} × C₁ (3 ulangan) + {1,5; 2; 2,1; **2,5**; 3; 4; 5; 6} × C₁ (kelebihan beban: plato P, λ_runtuh_hidup, dan margin λp) | 67,75 |
| 2b | Cek K′ (deskriptif, v0.5) | K′ = ⌈P × SLO⌉ pada langkah 2,1 × C₁, 3 ulangan; dicatat fraksi lambat dan *goodput* (akibat R10). **v0.5.4 (implementasi):** di direktori hasil terpisah, karena `calibrate` membaca setiap *ladder* di direktori utama sebagai putaran K (seperti `$DIR-k15` Part 22 §22.6); fraksi lambat = `fraction_bad` − `error_pct`/100 dari `k2_analysis.py ladder` | 10,25 |
| 3 | Transien B1 (bentuk *spike* 720 s) pada λp kandidat | **B1-mati harus runtuh:** *goodput* k6 t 190–540 s < ½ × P. **B1-hidup tidak boleh runtuh:** *goodput* ≥ ½ × P, `up` = 1, Ready, dan penghitung diterima ≥ 95% laju k6 (R03, R45, R59). Keduanya juga memberi angka awal efek perlindungan langsung, antrean *accept* per *pod* (perkakas transien K2), umur *pod*, dan transisi Ready | 39 |
| 4 | Cek 17: kesegaran jalur CPU Resource (v0.5.3: *metrics-server* EKS; sampai v0.5.2 juga profil HPA GKE) | HPA Resource CPU satu *pod*, `--cpu-percent=1000 --min=1 --max=2` (target tidak pernah tercapai pada *limit* 500m), laju bergantian 0,1 × C dan 0,6 × C, 4 langkah; dicatat selang pergantian nilai CPU di HPA dan jeda dari langkah beban (seperti Part 22 butir 23). **v0.5:** dicatat juga irama pembaruan `status.currentMetrics` sebuah HPA metrik Pods (laju diterima) dan *event reason* HPA dari `kubectl describe hpa`. **v0.5.4 (implementasi):** `k2_checks.py DIR fresh` dengan satu HPA (`templates/fresh-check.yaml`: Resource CPU `averageUtilization` 1000 dan laju diterima 1000 req/s per *pod*, min 1 maks 2), sehingga tidak ada dua HPA pada *pod* yang sama; `kubectl autoscale --cpu-percent` tidak ada lagi di bantuan kubectl 1.35 (padanannya `--cpu=1000%`). Di-*poll* tiap 5 s: `status.currentMetrics`, entri Metrics API *pod* (`timestamp`, `window`), dan nilai *adapter*; *event* HPA dibaca di akhir | 12,75 |
| 5 | Cek pemicu | rasio metrik/target pada 1,1 × L\* untuk laju diterima, laju selesai, CPU-hidup (deret H2p), dan CPU-mati (Resource), 3 ulangan; toleransi dari SD-nya per jalur (R18). **v0.5:** satu objek HPA dengan beberapa entri `metrics` dan min = maks = 1; dicek di kind 2026-10-28: keempat entri `status.currentMetrics` terlapor di 51 dari 51 *poll* (Part 24 §24.6 butir 4), jadi cadangan berurutan tidak diperlukan. **v0.5.5 (MF-1):** cek ini diulang di pilot dan di setiap sesi kampanye dengan *node* `sut` baru, sebelum *run* pertama (±20 menit). T_CPU sesi = rerata CPU H2p pada 1,1 × L\* / 1,1 (`t_cpu_session` di `trigger-check-ship.json`, rumus R17) ditulis ke `k2-config.json`; L\*, λp, dan K tetap | 30 |
| 6 | Cek 6 | HPA tanpa `behavior`. **v0.5.4 (implementasi):** `k2_checks.py DIR behavior` memasang keempat templat HPA dengan angka sesi lewat `kubectl apply --dry-run=server` (objek seperti yang akan disimpan server, tanpa membuat objek) | 10 |
| — | Jeda operator | ±9 pemanggilan | 45 |
| | **Perkiraan** | | **±313 menit (±5,2 jam)** |

**Kontinjensi:**
- K belum konvergen: putaran 3, +65 menit.
- Transien tidak memenuhi syarat jendela: transien ulang pada λp pengganti (R04), +39 menit.
- Penyempitan *grid*: +13 menit.

Kasus terburuk ±7,2 jam. Batas lunak 8 jam dan batas keras 12 jam klaster [DEC, disetujui pemilik 2026-10-30 di S-L6]. Kriteria henti
seketika sama dengan Part 22 §22.9 A1–A6, A8.

**Definisi yang dipakai *ladder*:**
- **Plato P** = median *goodput* langkah kelebihan beban putaran 2 (pada K final) antara 1,2 × C₁ dan λp kandidat yang tidak
  runtuh.
- **Runtuh** = *goodput* langkah (atau jendela transien k6 t 190–540 s) < ½ × P (R45, R59).
- **Buta (satu *pod*, langkah *ladder*)** = penghitung diterima < 95% laju k6, `up` < 1, atau *pod* tidak Ready
  (`k2_analysis.py:779–783`, dengan deret diterima). Definisi ini hanya untuk *ladder*; status per *run* memakai tiga
  komponen di 23.5.5.
- **λ_runtuh_hidup** = laju *ladder* terendah dengan *shedding* yang runtuh atau buta.
- **λ_buta_mati** = laju terendah tanpa *shedding* yang runtuh atau buta.
- **Margin λp (v0.5):** λ_runtuh_hidup ≥ 1,25 × λp, yaitu λp ≤ 0,8 × λ_runtuh_hidup (faktor 0,8 K2, Part 19 §19.3.3); bila
  tidak, R04 diterapkan.
- **Kriteria terima K** (R11) = porsi *shed* pada C_SLO ≤ 1% (sama dengan batas *error* R07) **dan** tidak runtuh pada semua
  langkah sampai λp.

**Angka yang dihasilkan:**
- C_SLO, K, P, L\*, T_CPU, toleransi pemicu, λ0, λp, r, δ, b_perlu, N_perlu, λ_buta_mati, λ_runtuh_hidup, CPU per permintaan,
  dan kesegaran jalur CPU Resource;
- **rasio jenuh** P / (1,1 × L\*) untuk L\* = 0,7 / 0,8 / 0,9 × C (analitis dari data *ladder*; menutup kepekaan R16). Rasio
  pada 0,8 × C ditulis bersama prediksi H4a sebelum pilot;
- hasil laju-mati-T putaran 1 (*scrape* bertahan atau tidak), sebagai bukti gerbang 1 (g);
- **syarat λp2** (23.5.6 A): dicek pada langkah 1,5 × C₁ yang sudah ada di putaran 1 (runtuh tanpa *shedding*) dan putaran 2
  (tidak runtuh dengan *shedding*), jadi tanpa langkah atau transien tambahan.

## 23.9 Pilot, kampanye, jam, dan biaya

| Tahap | *Run* | Jam klaster [H] | Isi |
|---|---|---|---|
| *Ladder* | — | ±5,2 (sampai 7,2) | 23.8 |
| Pilot (gerbang 4) | 2 blok × 8 + 1 dilayani-mati = 17 | 17 × 18,5 menit + 15 menit naik *pool* + ukur ulang C_SLO (R09; 3 langkah × 3 ulangan, ±25 menit) ≈ **±5,9** | gladi *pipeline* dan analisis lengkap, draf tabel/gambar BAB 4, cek konstruk (laju-mati, laju-mati-T, dilayani-mati, dan CPU-mati pada bentuk *run* sebenarnya, replika maksimum CPU-mati vs kapasitas `sut`, jalur *scrape* laju-mati-T), keterulangan C_SLO antar-hari. **2026-11-01:** ditambah cek pemicu dan T_CPU sesi (MF-1, ±20 menit) dan *grid* margin K = 50 pada 80 / 85 / 90 req/s (SR-1, ±8 menit), jadi ±6,4 jam |
| Kampanye | 10 × 8 + 7 × 2 = 94 konfirmatori; 3 × 6 (λp2) + 3 (dilayani-mati) = 21 deskriptif; total 115 | 115 × 18,5 menit = 35,5 jam + *run* ulang ±10% [P] + 5 sesi × 15 menit ≈ **±40,3** | uji RM1, RM2, RM4; perluasan deskriptif 23.5.6 |
| **Total** | 132 | **±51** (sampai ±57 dengan kontinjensi *ladder* dan *run* ulang 20%) | |

**v0.5.5 (MF-1):** cek pemicu ±20 menit per *node* `sut` baru menambah ±0,3 jam di pilot dan ±1,7 jam di kampanye (5 sesi),
±US$1 pada c ≈ US$0,504 [H]. Angka tabel di atas dihitung sebelum *ladder* (r = 2,1) dan belum memuat r = 1,5 (b_perlu 36)
dan λp2 yang gugur (Part 24 §24.16.4).

**2026-11-01 (sesudah pilot):** b_H3′ = 19, jadi kampanye = 10 × 8 + 9 × 2 + 3 dilayani-mati = **101 *run*** (31,3 jam + *run* ulang 10% + per sesi ±35 menit cek R09/SR-1 dan ±20 menit cek pemicu) ≈ **±40 jam klaster** dalam ±5 sesi [H]. Pilot P1 sudah dijalankan (Part 24 §24.21).

**v0.6:** dengan b_H3′ = 13 dan λp2 gugur, kampanye = 10 × 8 + 3 × 2 + 3 dilayani-mati = **89 *run***. Itu 27,4 jam,
ditambah *run* ulang 10%, 5 sesi, dan MF-1, sehingga **±33 jam klaster** [H]. Pilot tetap 17 *run*. Bila b_max < 13, b_H3′
= b_max dan P(setara) pada b itu dibekukan di muka.

- **Durasi per *run* ±18,5 menit:** di kind 1.023–1.086 s dengan `STABILIZE_WAIT` 90 s, ditambah 30 s sejak keputusan
  F19 (Part 19 §19.3.10, Part 21 §21.6) [F/H]. *Run* B1 memakai langkah yang sama supaya waktu antar-*run* seragam.
- **Biaya pemakaian (v0.5.3, EKS ap-south-1):** c ≈ **US$0,504 per jam klaster** [H], terdiri atas:
  - empat *node group* m6a US$0,4444 per jam (harga resmi On-Demand ap-south-1, daftar harga publik AWS 2026-10-28);
  - disk *boot* bawaan ±US$0,040 per jam (gp3 US$0,0912 per GB-bulan) [BD: ukuran bawaan, dicatat di gerbang 1];
  - empat IPv4 publik US$0,02 per jam.

  Jadi **±US$26**, sampai ±US$29 dengan kontinjensi [H]. Di us-east-1, perbandingan awal v0.5.3, c ≈ US$0,746 dan
  pemakaian ±US$38–43. Rinciannya di Part 24 §24.13.5.
  - Dibanding v0.4: konkurensi dihapus (−4 *run*), H4b menjadi deskriptif (dilayani-mati 10 → 3 blok, −7 *run*),
    laju-mati-T menjadi konfirmatori (3 → 10 blok, +7 *run*), *ladder* +±25 menit.
- **Biaya tetap (v0.5.3, EKS):** biaya ini berjalan selama klaster atau VM ada, juga ketika *node group* = 0:
  - *control plane* EKS US$0,10 per jam, tanpa *free tier* (halaman harga EKS);
  - PVC Prometheus 10 GiB;
  - VM *runner* t3.micro (US$0,0104 per jam), IPv4-nya, dan disk 20 GiB.

  Dua cara; **pemilik memilih P2 pada 2026-10-30** (v0.5.4, Part 24 I-13) [DEC]. **Deviasi bertanggal 2026-10-30:**
  syarat P2 (BD-11, kredit berlaku) gagal karena kredit akun gugur, jadi klaster dihapus ("Ya, hapus klaster") dan
  pekerjaan berlanjut sebagai **P1** (Part 24 §24.14.6):
  - P1 (usulan awal): klaster dibuat dan dihapus per tahap (*ladder*, pilot, kampanye; ±61–80 jam keberadaan) →
    ±US$8–10;
  - **P2 (dipilih): satu klaster hidup ±3 minggu**, *node group* = 0 di antara tahap → ±US$53. *Image* *node* tetap
    sama dari *ladder* sampai kampanye; tambah ±US$2,5 per hari bila jeda antartahap lebih panjang.

  Pada keduanya VM *runner* dimatikan di luar kampanye.
- **Total:** ±US$34–39 dengan P1; **±US$79–82 dengan P2 (dipilih)** [H] (us-east-1: ±US$46–53 dan ±US$91–96). Sampai v0.5.2 (GKE, Part 22 §22.8): c ≈ US$0,7507,
  total ±US$42–46 dengan *free tier* atau ±US$97–101 tanpa *free tier*.
- **Kalender** [P]:
  - persetujuan prinsip pembimbing sebelum *ladder*;
  - kode, penguncian *image*, dan kind ±2–3 hari kerja;
  - *ladder* 1 hari;
  - pilot 1 hari + uji coba analisis 2–3 hari;
  - pembekuan dan gerbang 6;
  - kampanye 1–2 hari mesin tanpa ditunggui (VM *runner*).
  - Total ±2–3 minggu termasuk gerbang, di luar penulisan.

## 23.10 Mutu data

- **Dipakai apa adanya:** DQ1–DQ5 dan DQ7–DQ9 Part 19 §19.3.11, termasuk aturan pengulangan sekali di akhir blok dan
  pelaporan *run* ulang per konfigurasi.
- **Diubah:**
  - **DQ6 hanya untuk konfigurasi dengan *shedding* hidup (termasuk dilayani-hidup), dan membaca deret diterima.**
    - DQ6 menghitung porsi laju per *pod* (`k2_dq.py` baris 181–205). Pada konfigurasi mati, *pod* yang runtuh menerima
      lebih lambat atau tidak ter-*scrape*, jadi porsinya tampak < 20%.
    - Tanpa perubahan ini DQ6 akan gagal, *run* diulang, gagal lagi, dan sesi berhenti, padahal yang terlihat adalah
      fenomena yang diteliti.
    - *Connection pinning*, yang ingin dideteksi DQ6, tidak mungkin terjadi dengan `noConnectionReuse` (kind: porsi
      minimum ≥ 0,98, Part 21 §21.8). Pada konfigurasi mati, porsi per *pod* dilaporkan sebagai keluaran.
  - DQ5 tidak lagi memuat KEDA dan *auth-db* (tidak dipasang). **Ditambahkan 2026-10-28 (keputusan pemilik, Part 24 G-3):**
    DQ5 juga memuat jalur metrik CPU-mati, yaitu *pod* `kube-system` *metrics-server* (kind: *chart* `kind-up.sh`; GKE:
    *Deployment* terkelola) dan `gke-metrics-agent` (profil Performance HPA), untuk semua *run*, karena jalur metrik
    adalah bagian perlakuan (alasan DQ5, Part 19 §19.3.11). Nama *pod* GKE dicek di gerbang 1 [BD]. **v0.5.3 (EKS):**
    yang diperiksa adalah *pod* *metrics-server* dari *chart* yang dipasang `install-stack.sh`. `gke-metrics-agent` tidak
    ada di EKS, jadi awalan itu tidak memeriksa apa pun di sana; kode tidak berubah.
  - Aturan henti berbasis pergeseran B2 tidak dipakai (tidak ada B2). Perubahan `lscpu` dan versi tetap menghentikan sesi.
- **Paling penting untuk desain ini:** gagal *scrape*, `up` = 0, `ScalingActive=False`, `FailedGetPodsMetric`, dan *pod*
  NotReady **setelah *onset*** adalah **keluaran**, bukan alasan eksklusi. Bila dieksklusi, H1 dan H2 bias ke nol. DQ3 tetap
  hanya memeriksa sebelum *onset*.
- **laju-mati-T:** DQ6 tidak dijalankan (kondisi mati). *Scrape* port metrik terpisah yang gagal setelah *onset* adalah
  keluaran, sama seperti konfigurasi lain. Sebelum *onset*, DQ3 berlaku pada port itu. Deret ganda dari dua port pada satu
  *pod* adalah cacat implementasi: *run* diulang setelah *relabel* diperbaiki (dicek di kind, 23.12 butir 5).
- **Kapasitas `sut` (v0.5, R58):** CPU-mati dapat menskalakan berlebih, karena *pod* runtuh membaca 500m (dipakai HPA
  setelah 5 menit), rasionya ±1,75 per ronde, dan *scale-down* 300 s. `sut` n2d-standard-8 memuat ±28 *pod* pada 250m
  (v0.5.3: `sut` m6a.2xlarge, vCPU sama, ±28 *pod*; batas *pod* VPC CNI 58 [H], Part 24 §24.13.3).
  Aturan tertulis di muka (v0.5.3: n2d-standard-16 dibaca m6a.4xlarge, kuota = kuota vCPU On-Demand Standard akun):
  1. kuota untuk n2d-standard-16 dicek sebelum *ladder* (rincian akun di catatan privat pemilik);
  2. bila replika maksimum CPU-mati di pilot > ½ kapasitas `sut`, `sut` dinaikkan ke n2d-standard-16 sebelum pembekuan
     (aturan Part 19 §19.3.2: kapasitas ≥ 2 × replika tertinggi pilot);
  3. bila kuotanya tidak tersedia, `maxReplicas` semua konfigurasi diturunkan ke batas eksplisit yang muat di `sut`. Untuk
     batas ini `ScalingLimited/TooManyReplicas` menjadi keluaran, bukan DQ7, dan batasnya ditulis sebagai batasan. DQ7
     tetap menghentikan sesi untuk *pod Pending*.
- **Catatan:** pada *shipping*, *liveness probe* (60 s × 10 kegagalan) dapat me-*restart* *pod* yang kolaps sekitar 9,5
  menit setelah *onset* (pilot K1, Part 08 §8.7 butir 4). Itu di luar jendela beban. *Restart* layanan uji dicatat sebagai
  kovariat, bukan DQ.

## 23.11 Register parameter

| # | Parameter | Nilai | Label | Dasar ("dari mana") | Alternatif | Kepekaan |
|---|---|---|---|---|---|---|
| R01 | Layanan uji | *shipping-rate-service*, kode K1 (`BULKHEAD_SLOTS` 0) + penghitung diterima + `METRICS_PORT` | B | pilot K1: tanpa *shedding*, sinyal laju (penghitung penyelesaian) buta dan CPU tetap menskalakan pada layanan ini [F, Part 08 §8.7]; kode aplikasi sama dengan K1; *runtime* dikunci (R56) | *auth*: di pilot K1 sinyal lajunya tidak buta; dua layanan (×2 biaya) | generalisasi: satu proses *async* satu *worker* |
| R02 | Pola dan bentuk *run* | *spike*, 720 s (120 / 10 + 410 / 180 s) | B-konv | bentuk K1 (`rateStages`) dan templat K2; fenomena muncul saat kelebihan beban mendadak | *gradual* (+60 *run*) | klaim bersyarat *spike* |
| R03 | Puncak dan syarat jendela | λp = 2,1 × C_SLO; syarat: B1-mati runtuh **dan** B1-hidup tidak runtuh (R45), tidak buta, penghitung diterima ≥ 95% k6; **margin λ_runtuh_hidup ≥ 1,25 × λp** (v0.5) | DEC kontinuitas K1 (rasio) + B-rumus (syarat terukur) + DEC konvensi K2 (margin) | rasio K1 (105 / 50 req/s) tempat fenomena teramati; asal 105 req/s di K1 *ad hoc* (Part 08 §8.5: aturan 75% plafon B2 dan ≥ 2,5 × C bertabrakan, lalu "*pick the best path*"). Syarat dari mode terukur: B1-mati *goodput* ±1 req/s, B1-hidup 41,5–43,7 req/s, jauh dari ½ × P ≈ 21,7 [H]. Margin: faktor 0,8 K2 (Part 19 §19.3.3); tinjauan v0.4 menyarankan 1,2, dan 1,25 sedikit lebih ketat dengan konvensi bernama. **SR-1 (pemilik 2026-11-01):** *grid* *ladder* 10-31 melompat dari 75 (bertahan) ke 100 req/s (runtuh), jadi margin yang terbukti hanya 75 / 67,5 = 1,11. Di hari pilot, bersama ukur ulang R09, langkah K = 50 pada 80, 85, dan 90 req/s dijalankan di *pod* baru (1 ulangan × 150 s, ±8 menit); λ_runtuh_hidup diganti nilai terendah yang runtuh atau buta di *grid* ini. Bila nilainya < 1,25 × 67,5 = 84,4 req/s, margin gagal, R04 tidak punya λp lebih rendah, dan menurut aturan R04 desain ditinjau ulang sebelum pembekuan. Di kampanye, "B1-hidup runtuh" dilaporkan per blok penuh sebagai keluaran, bukan alasan eksklusi | dua tingkat beban (dosis–respons) | tinggi untuk RM1: di bawah titik runtuh tanpa *shedding* efeknya hilang; di atas titik runtuh dengan *shedding* H1a hilang |
| R04 | Aturan bila syarat R03 gagal | λp diturunkan ke 1,8 lalu 1,5 × C sampai syarat terpenuhi; bila tidak ada, desain ditinjau ulang sebelum pilot; δ dan b_perlu dihitung ulang dari r baru | **BB** (DEC), diterima dengan cek kepekaan | urutan *grid* K2; tanpa sumber. Kepekaan: dengan syarat v0.2, data K1 memenuhi syarat pada 2,1 × C; margin v0.5 mungkin memicunya bila λ_runtuh_hidup < 2,6 × C | titik tengah jendela terukur [λ_buta_mati, λ_runtuh_hidup] | rendah–sedang (hanya bila terpakai; mengubah r, δ, b) |
| R05 | Beban dasar | λ0 = 0,2 × C_SLO | DEC kontinuitas K1 + syarat DQ3, berbasis lewat kepekaan | rasio K1: 10 req/s = 0,2 × 50 req/s di pilot dan kampanye K1; asal angka K1 *ad hoc* (Part 08 §8.5). Dijaga cek "tidak menskalakan sebelum *onset*" (DQ3) | 0,1 × C | rendah (K1: CPU 54m pada 10 req/s vs T_CPU ±275m [H]; EKS 2026-10-31: 69m pada 10 req/s vs T_CPU 288–304m [F, Part 24 §24.16.4]) |
| R06 | SLO | 1.000 ms | B-konv | Nielsen (1993) lewat NN/g: "1.0 second is about the limit for the user's flow of thought to stay uninterrupted" [F, dibaca 2026-10-26] | 1.500 ms (eksploratori, tanpa *run*) | tinggi untuk C_SLO (p95 dasar 917 ms), dan juga untuk K, fraksi lambat B1-hidup, serta arti δ; rendah untuk arah RM1 |
| R07 | Kriteria langkah *ladder* lolos | p95 ≤ SLO dan *error* ≤ 1% | B-konv | aturan *ladder* K1 | — | C_SLO |
| R08 | C_SLO: ulangan | 3 ulangan dekat C; satu laju lolos bila p95 **sampel gabungan** ketiga ulangan ≤ SLO dan *error* gabungan ≤ 1% | DEC (3 ulangan, K2 `REPLICATES_NEAR_C`) + B-konv (R07 pada sampel gabungan), berbasis lewat kepekaan | sampel gabungan tidak runtuh oleh satu kegagalan sporadis (K2 V1: tepat 1,000%) | "ketiga ulangan lolos" (K2); batas atas interval *error* | rendah untuk H3′ (L\* dan T_CPU bergeser bersama) |
| R09 | Keterulangan C_SLO | satu sesi *ladder* + ukur ulang singkat di hari pilot (langkah 0,9 / 1,0 / 1,1 × C, 3 ulangan); bila C_SLO bergeser > 1 langkah (10%), angka turunan diganti sebelum pembekuan dan dicatat bertanggal. **v0.5.5 (MF-1):** di setiap *node* `sut` baru (pilot dan tiap sesi kampanye), sebelum *run* pertama, cek pemicu 23.8 butir 5 dijalankan dan T_CPU sesi diturunkan dengan R17; L\*, λp, K, δ, dan b tetap. **2026-11-01 (pemilik: \"Tetap + cek per sesi\"):** angka *ladder* 10-31 (L\* 36, λp 67,5, K 50) tetap. Di setiap sesi dengan *node* `sut` baru, sebelum *run* pertama: *ladder* K = 50 pada 0,9 / 1,0 / 1,1 × 45 req/s (3 ulangan) + 80 / 85 / 90 req/s (±35 menit). **Aturan henti:** langkah 80 req/s runtuh (*goodput* < ½ × P) atau buta → sesi berhenti sebelum *run* pertama (margin R03). C_SLO, P, dan batas rasio sesi dilaporkan per sesi; pergeseran C tidak mengubah angka di dalam kampanye | B-rumus | diukur; ±25 menit klaster | dua sesi penuh (K2) | rendah untuk H3′; sedang untuk λp/C |
| R10 | Batas *in-flight* | K = ⌈C_SLO × SLO⌉ | DEC kontinuitas K1 (K1: K = 48 dengan aturan ⌈C × p99⌉), berbasis lewat kepekaan | Hukum Little memberi waktu tinggal rata-rata pada C, tetapi pada saturasi *goodput* P < C, jadi waktu tinggal ≈ K / P ≈ 1,1 s > SLO dan permintaan yang diterima melanggar SLO (p95 diterima 1.264–1.364 ms pada 60–105 req/s) [F]. Akibatnya untuk RM3 dan δ ditulis (23.2, 23.6); cek K′ = ⌈P × SLO⌉ deskriptif di *ladder* (23.8 butir 2b) | K = ⌈C × p99(C)⌉ (aturan K1); K′ = ⌈P × SLO⌉ | **sedang–tinggi** (B1-hidup, RM3, arti δ) |
| R11 | Putaran K dan kriteria terima K | putaran 1 tanpa K (Q1 = B); konvergensi ≤ 10%, ≤ 3 putaran; terima K bila *shed* pada C_SLO ≤ 1% dan tidak runtuh (R45) sampai λp | DEC (Q1 = B, pemilik 2026-10-23) + B-konv (tafsir verifikasi K1), berbasis lewat kepekaan | Part 22 §22.6 butir 4. Kriteria terima = arti asli verifikasi K1 "*goodput holds above C*" (`pilot-config.env:20–22`, lolos dengan *goodput* 42–44 < C, jadi = tidak runtuh) dan batas *error* R07 | kriteria K2 "*goodput* ≥ C_SLO" (gagal pada data K1) | rendah |
| R12 | *Shedding* mati | `MAX_INFLIGHT_REQUESTS` = 0 | B | kode: "Off unless MAX_INFLIGHT_REQUESTS > 0" (`admission_control.py:62`); konfigurasi pilot K1. Sejak v0.2 saklar ini hanya mengubah penerimaan, karena penghitung diterima berjalan di kedua kondisi (cek gerbang 1 b) | — | — |
| R13 | Skala *carrier* | `CARRIER_DELAY_SCALE` = 1,0 | B-konv | kontinuitas K1: pembalikan urutan sinyal teramati pada skala ini (Part 08 §8.7); mengubahnya berarti mengubah kondisi bukti | 0,5 × SLO (v0; tanpa dasar bernama) | **tinggi** untuk C_SLO dan fraksi lambat (p95 dasar ±917 ms); kesetaraan pemicu tidak terganggu (R08); cek kepekaan: analisis ulang SLO 1.500 ms, tanpa *run* |
| R14 | Pengecualian *shedding* dan penghitung | `/metrics`, `/health`, `/ready` | B | `EXEMPT_PREFIXES` (`admission_control.py:34`); penghitung diterima memakai daftar yang sama. **Dikecualikan dari *shedding* tidak sama dengan terlindung dari *threadpool* dan *event loop*** (R54) | — | tinggi: tanpa pengecualian, *shedding* ikut membutakan *scrape* |
| R15 | Sinyal laju diterima | `http_requests_received_total` (naik saat masuk *middleware* terluar, sebelum cek K, semua *path* kecuali yang dikecualikan, aktif juga saat K = 0) → `k2:http_requests_received:rate1m` → `k2_http_requests_received_per_second` | B-rumus | arti sama di kedua kondisi (K-2 tinjauan v0.1); dengan *shedding* setara dilayani + ditolak (cek 1 kind K2 ≤ 0,04%); juga menghitung `/`, `/docs`, `/openapi.json`, dan 403 *gateway*, yang tidak dipanggil k6 (uji unit); diuji ulang di kind pada kedua kondisi (23.12 butir 5). Batasan: antrean *accept* kernel tidak terhitung | penghitung penyelesaian + *shed* (v0.1; arti berubah dengan *shedding*) | **tinggi** untuk H1b, H5, dan H2 |
| R16 | Ambang laju | L\* = 0,8 × C_SLO | B-konv, berbasis lewat kepekaan | target 80% bawaan HPA dipindah ke kapasitas pada SLO (Part 19 §19.3.1); rasio jenuh untuk 0,7 / 0,8 / 0,9 × C dilaporkan dari *ladder* (23.8) | 0,7; 0,9 | sedang untuk H3′ (waktu pemicu); **tinggi untuk H4a** (rasio jenuh pada 0,8 × C: 0,96–1,01 di K1; 0,997 dan 1,056 di *ladder* EKS 10-30 dan 10-31 [F]) |
| R17 | Target dan jalur CPU | T_CPU = CPU(1,1 L\*) / 1,1 (*millicore*); **v0.5.5 (MF-1): CPU(1,1 L\*) diukur langsung lewat H2p di cek pemicu pada *node* `sut` sesi itu. Angka *ladder* (304m dari kurva; ±288m dari cek pemicu 2026-10-31) hanya angka awal**; CPU-mati: Resource `cpu`, `AverageValue` = T_CPU; CPU-hidup: H2p (Pods, `k2_cpu_usage_cores_ready`), `AverageValue` = T_CPU | B-rumus | `AverageValue` untuk Resource: "If a target raw value is set, the raw metric values are used directly" [F, dok HPA, dibaca 2026-10-26]; H2p: Part 19 §19.3.1 dan templat `h2p.yaml`; toleransi 10% di GKE [F, dok konsep GKE HPA]; v0.5.3 (EKS): toleransi bawaan Kubernetes 0,1 [F, dok HPA], EKS tidak mendokumentasikan nilai lain [P]. **Dicek ulang 2026-11-01:** dok HPA dan referensi `kube-controller-manager` memberi `--horizontal-pod-autoscaler-tolerance` bawaan 0,1, yang hanya dapat diubah lewat *flag* *controller* untuk seluruh klaster; kolom toleransi per HPA (*feature gate* `HPAConfigurableTolerance`) beta dan mati secara bawaan di 1.35, dan cek 6 memastikan templat tidak memakainya [F, dibaca lewat ringkasan alat pengambil halaman, kutipan belum diverifikasi kata per kata]; dok EKS (*best practices* *control plane*) tidak menyebut *flag* `kube-controller-manager` [F, dicari 2026-11-01] → bahwa EKS memakai 0,1 tetap [P]. Toleransi berlaku sama untuk semua HPA satu klaster, jadi tidak membedakan kontras mana pun; ia menyentuh batas rasio (mis. laju selesai 1,12 vs 1,1, H4a) | 80% dari *request* (praktik); CPU Resource juga untuk hidup (v0.1) | tinggi untuk H3′; sedang untuk H2 |
| R18 | Toleransi cek pemicu | ± maks(0,03; 2 × SD rasio metrik/target dari 3 ulangan pada 1,1 × L\*), per jalur (laju diterima, laju selesai, H2p, Resource); satu HPA multi-metrik min = maks = 1, atau berurutan bila kind menunjukkan masalah. v0.5.5 (MF-1): dicek ulang di setiap sesi bersama kalibrasi T_CPU | B-rumus | derau bacaan terukur di *ladder*; batas bawah 0,03 dari Part 19 §19.3.1 | ±0,03 tetap (v0) | rendah: hanya memutuskan apakah H3′ ditulis "pemicu tunak setara" |
| R19 | *Behavior* dan batas replika | bawaan; min 1; maks 100 (atau batas eksplisit `sut`, R58) | B / B-konv | dok HPA: *scale-up* 100% atau 4 *pod* per 15 s, *scale-down* 300 s [F]; templat K2 | maks 20 | yang mengikat lebih dulu adalah kapasitas `sut` (R58) |
| R20 | Jalur metrik laju dan H2p | `rate` 1 menit; *scrape* 15 s; evaluasi 15 s; *relist* 15 s; `metrics-max-age` 1 m; `scrape_timeout` 10 s (R55); **2026-11-01 (F-P1): *job* cAdvisor dengan `honor_timestamps: false`** (sampel CPU memakai waktu *scrape*, bukan stempel waktu kubelet yang tertinggal 1–15 s; tanpa ini `rate[1m]` H2p bergantung pada fase grup aturan: −22% di klaster pilot, 0,90–1,14 × median di kind; dengan ini 0,94–1,00 di kind; Part 24 §24.22.5) | B-konv / B-rumus | K1 dan K2 (Part 21 F19, F23); README *adapter*; `prometheus-values.yaml:14–15` | `rate` 30 s | sedang (H3′); tinggi untuk H1b/H5 lewat *timeout* |
| R21 | **Jalur metrik Resource (v0.5.3, EKS)**; sampai v0.5.2: profil HPA GKE | *metrics-server* v0.9.0 (*chart* 3.14.0 dari `versions.env`, sama dengan kind), argumen bawaan *chart* (`--metric-resolution=15s`), tanpa `--kubelet-insecure-tls`, di `infra`, dipasang `install-stack.sh` (`K2_PLATFORM=eks`); *add-on* bawaan eksctl (≥ 0.201.0 memasang *metrics-server*) dimatikan supaya hanya ada satu. Sampai v0.5.2: **performance** dengan syarat Autoscaling API dan `roles/autoscaling.metricsWriter`, diverifikasi lewat `HpaProfilePerformance` | B-konv (kontinuitas kind gerbang 3) + B | dok AWS *View resource usage with the Kubernetes Metrics Server*: tidak dipasang EKS secara bawaan, dipasang dengan *manifest* hulu tanpa *flag insecure* [F, dibaca 2026-10-29]; dok eksctl *Addons*: *metrics-server* menjadi *add-on* bawaan sejak v0.201.0 [F, dibaca 2026-10-29]; README *metrics-server* (15 s; 0.9.x untuk Kubernetes 1.34+) [F, Part 24 §24.4]. Sertifikat kubelet *node* Ubuntu 24.04 EKS diterima atau tidak: [BD], dicek di langkah 0 *ladder* (v0.5.4: `scripts/k2/aws/step0-checks.sh`, titik henti) dengan aturan cadangan Part 24 §24.13.6. **Terjawab:** BD-1 lolos di kedua klaster *ladder* (2026-10-30 dan 2026-10-31), tanpa `--kubelet-insecure-tls`; cek 17: nilai CPU Resource berganti tiap 15,0 s (median, 15,0–30,7) [F, Part 24 §24.14.3, §24.16.5] | *add-on* komunitas EKS *metrics-server* (versi dipilih AWS); profil GKE (v0.5.2) | sedang untuk H2 (kesegaran jalur CPU Resource, diukur di cek 17); H3′ tidak tersentuh (v0.5.2 "tidak diketahui untuk H3′" gugur karena tidak ada profil) |
| R22 | Langkah per *run* | `RESET_WAIT` 120 s, `STABILIZE_WAIT` 120 s (syarat ≥ 120 s, dipra-registrasi), penundaan U(0, 15) s, `EXPORT_WAIT` 30 s, *watcher* 5 s | B-rumus / B | Part 19 §19.3.10; umur *pod* saat *onset* di kind 261–275 s dengan 120 s, 231–245 s dengan 90 s [F, tinjauan v0.4] | — | rendah selama syarat ≥ 120 s dan R39 tetap |
| R23 | k6 | 0.46.0; VU ⌈1,5 × λp × 5 s⌉; *timeout* 5 s; `noConnectionReuse`; resolusi 0,1 req/s; hanya `/shipping/quotes` | B / B-konv | Part 17 R30–31; dok k6: iterasi tersebar rata [F]; pilot K1 kondisi mati memakai ≤ 527 dari 788 VU [F] | — | rendah; kedatangan deterministik ditulis sebagai batasan |
| R24 | *Request*/*limit* CPU | 250m / 500m | B-konv | kontinuitas K1 | — | tinggi untuk batas jenuh CPU (rasio maks ±1,8 × T_CPU di K1; EKS 2026-10-31: CPU jenuh 0,43–0,47 *core*, batas rasio 1,42–1,53 pada T_CPU 304m dan ±1,6 pada 288m [F/H, tinjauan pasca-*ladder* §2.1]); ditulis sebagai batasan; batas rasio dilaporkan per sesi (MF-1) |
| R25 | Platform (v0.5.3) | **Amazon EKS 1.35, ap-south-1 (Mumbai), empat *managed node group* m6a di satu AZ (label dan *taint* `k2-pool`), *node* Ubuntu 24.04, tanpa NAT *gateway*** (23.1.2). Sampai v0.5.2: GKE Standard zonal us-central1, N2D Milan, *release channel* | DEC (pemilik 2026-10-29) + [F] | alasan akun dan *billing* di catatan privat pemilik; region: harga On-Demand m6a terendah di antara 18 region yang dibandingkan (ap-south-1 dan ap-south-2 US$0,4444 per jam untuk keempat *node*; us-east-1/us-east-2/us-west-2 US$0,6912), dari daftar harga resmi AWS 2026-10-28 [F, Part 24 §24.13.5]; *control plane* EKS di ap-south-1 juga US$0,10 per jam [F, daftar harga AmazonEKS ap-south-1]; 1.35 = minor kind gerbang 3 dan dalam dukungan standar EKS sampai 2027-03-27 [F, dok *Kubernetes version lifecycle*, dibaca 2026-10-29]; m6a = AMD EPYC 7R13 (Milan), 2 *thread* per *core*, generasi yang sama dengan N2D [F, dok tipe instans EC2]; klaster butuh *subnet* di ≥ 2 AZ, *node group* dapat dibatasi ke satu AZ [F, dok eksctl]; Ubuntu = kontinuitas K1 seperti P27 [B-konv]; rincian Part 24 §24.13.3 | GKE (v0.5.2); AKS (kontinuitas K1); m7a (Genoa, tanpa SMT); c6a (2 GiB per vCPU) | sedang (jalur CPU, H2) |
| R26 | Keluaran primer | fraksi permintaan buruk [120, 540) | B-konv | rasio SLI (Beyer dkk. 2016); definisi di `k2_raw.py` | O1 (detik di atas SLO) | — |
| R27 | δ (batas penting dan margin kesetaraan H1b) | δ_min(r) = (1 − 1/r) × 15 / 420; 0,0187 pada r = 2,1 (±setengah siklus HPA pada sistem ini); **0,0119 pada r = 1,5 (*ladder* 2026-10-31), ±⅓ siklus (0,0119 / 0,0338 = 0,35) [H, koreksi fakta, tinjauan pasca-*ladder* SR-17]** | DEC, konvensi K2 (P15), berbasis lewat kepekaan | Part 19 §19.3.7. **Premis turunannya tidak berlaku di sini** (*pod* kurang kapasitas tidak melayani C permintaan baik; laju buruk 0,888 / 0,996), jadi satu siklus = 0,032–0,036 [H, tinjauan v0.4 M-2]. Dipertahankan untuk konsistensi dengan K2 dan karena konservatif untuk kesetaraan; ½ × dan 2 × δ (≈ satu siklus) bagian dari putusan | δ dari laju buruk B1 terukur (f_B1 × 15 / 420; b_H3 ±10) | sedang–tinggi (b_H3 17 vs ±10; arti "bermakna") |
| R28 | Uji dan estimasi | Wilcoxon *signed-rank* eksak + HL | B-konv | Hollander & Wolfe; kode `k2_stats.py` diuji dengan `scipy` | uji tanda (sensitivitas) | — |
| R29 | α dan multiplisitas | satu sisi 0,025; RM1 = Holm atas {H1, H5, H2} dengan p_H1 = maks(p_H1a, p_TOST,H1b); RM2 = H3′ (v0.6: kesetaraan, α 0,025 per sisi); RM4 = H4a; galat per keluarga ≤ 0,025; gabungan dua keluarga ≤ 0,05, tiga ≤ 0,075 | B-konv | Holm (1979); keluarga = uji yang digabung menjadi satu kesimpulan (Bender & Lange 2001); *intersection–union* (Berger 1982); ICH E9 §5.5 (dikutip Part 19) | H1b di luar Holm dengan galat RM1 ≤ 0,05 (v0.4) | rendah–sedang (P(setara H1b) turun pada langkah Holm ketat) |
| R30 | Kesetaraan (H1b; v0.6 juga H3′) | interval HL pada 1 − 2α langkah Holm di dalam ±δ; putusan H1 lewat *intersection–union*. v0.6: H3′ = interval HL 95% di dalam ±m (R61) | B-konv | TOST (Schuirmann, D. J. 1987, *Journal of Pharmacokinetics and Biopharmaceutics* 15(6), 657–680, doi:10.1007/BF01068419); *intersection–union* (Berger, R. L. 1982, *Technometrics* 24(4), 295–300, doi:10.1080/00401706.1982.10487790); estimasi HL (Hodges & Lehmann 1963, *Annals of Mathematical Statistics* 34(2), 598–611, doi:10.1214/aoms/1177704172) [F, metadata Crossref dibaca 2026-11-01]; aturan "interval 1 − 2α di dalam batas = setara" dinyatakan Lakens 2017 (§TOST dan meta-analisis: "If the 90% CI falls within the equivalence bounds, … statistically equivalent") [F, salinan PMC dibaca 2026-11-01]. Abstrak Schuirmann tidak dapat dibuka (akses penerbit) | interval 95% tetap (v0.4) | — |
| R31 | Blok penuh | 10 (8 konfigurasi per blok) | B-rumus (proksi K1) | RM1 butuh n ≥ 7; daya H1 0,75–1,00 (bergantung SD H1b), H5 0,93 dan H2 0,92 pada efek 0,19 (23.7) | 8; 12 | H2 dan H5 bila efeknya kecil |
| R32 | Cadangan blok penuh | 3 pasangan | B-rumus (v0.5) | laju gagal DQ per percobaan: kind 1 dari 21 *run* blok, K1 0 dari 180 [F, Part 21 §21.9.3, Part 08 §8.13]. Pada p = 0,05 dengan aturan ulang sekali, P(*run* hilang) ≈ 0,0025 dan P(pasangan hilang) ≤ 0,005, sehingga P(> 3 pasangan hilang dari 10) ≈ 10⁻⁷. Pada p = 0,2 (cadangan untuk konfigurasi mati yang belum terukur) ≈ 0,005 [H]. Jadi 3 cadangan lebih dari cukup | 4 (aturan K2) | rendah |
| R33 | Pilot | 2 blok penuh × 8 + 1 dilayani-mati | **BB** (DEC), diterima dengan cek kepekaan | protokol gerbang 4 meminta pilot dan uji coba analisis; 2 blok = gladi + cadangan bila satu blok gagal; satu *run* dilayani-mati untuk gladi jalurnya. Kepekaan nol terhadap uji, karena data pilot tidak dipakai; yang berubah hanya biaya (±2,5 jam per blok) | 1 blok | nol terhadap uji |
| R34 | B1 di setiap blok penuh | B1-mati dan B1-hidup di 10 blok | B | kontrol konstruk: H1a dan H1b adalah kontras di dalam blok terhadap B1, sehingga efek perlindungan langsung *shedding* (K1: 0,996 → 0,888) tidak masuk uji | B1 di 3 blok (v0); tanpa B1 | tinggi: tanpa B1 di blok, H1 tidak dapat diuji berpasangan |
| R35 | DQ | DQ1–DQ9; DQ6 hanya untuk konfigurasi hidup dan membaca deret diterima; kegagalan setelah *onset* = keluaran | B | Part 19 §19.3.11; `k2_dq.py` baris 181–205; 23.10 | DQ6 untuk semua (v0) | tinggi: DQ6 pada konfigurasi mati mengeksklusi fenomena |
| R36 | T_cukup | dua definisi: Ready ≥ N_perlu; Ready dan tidak runtuh (laju selesai per *pod* ≥ ½ × laju diterima per *pod*); disensor 420 s | B-rumus | kapasitas terukur; keluaran *time-to-scale* RM1 proposal; *pod* runtuh dapat sempat Ready lagi tanpa *shedding* (tinjauan v0.4 m-12) | waktu sampai *pod* kedua Ready | — (sekunder) |
| R37 | Status sinyal per *run* | tiga komponen: tidak tersedia bagi HPA; tersedia tetapi kurang; NotReady (23.5.5) | B | dok kondisi HPA: `ScalingActive` "When it is False, it generally indicates problems with fetching metrics" [F]; `status.currentMetrics` HPA; Ready dari *watcher* | penghitung < 95% k6 per *run* (v0.1; benar menurut definisi pada kondisi mati) | tinggi (mekanisme RM1) |
| R38 | Kovariat g(N) | CPU per *pod* dan CPU per permintaan per jumlah *pod* Ready, per *run* | B-rumus | Part 19 §19.3.1 (indikasi kind) | langkah *ladder* N *pod* (K2) | sedang untuk tafsir H3′ |
| R39 | *Probe readiness* | `/ready`, *initialDelay* 5 s, *period* 15 s, *timeout* 10 s, *failureThreshold* 6 (syarat pra-registrasi) | B-konv | kontinuitas K1 (templat `deployment-shipping-rate-service.yaml`); `/ready` lokal tanpa cek *carrier* (`health_handler.py`) | *period* 5 s | **tinggi untuk CPU-mati dan laju-mati**: *pod* runtuh NotReady ≥ ±75 s setelah *onset* dan keluar dari Endpoints; melindungi CPU *pod* pertama (umur ≥ ±340 s) |
| R40 | *Probe liveness* | `/health`, *initialDelay* 10 s, *period* 60 s, *timeout* 15 s, *failureThreshold* 10 | B-konv | kontinuitas K1 (templat); *restart* ±9,5 menit setelah *onset* (Part 08 §8.7) | — | rendah (di luar jendela) |
| R41 | uvicorn | 1 *worker* (satu proses per kontainer), `--backlog 2048` | B | dokumentasi FastAPI "*FastAPI in Containers – Docker*": dengan Kubernetes, replikasi ditangani di tingkat klaster dan "*you probably would want to have a single (Uvicorn) process per container*" [F, dibaca 2026-10-26]; *backlog* = bawaan uvicorn (Part 19 §19.3.3); sama dengan K1 (`Dockerfile`). *Threadpool* dan *handler sync* dicatat terpisah (R54) | 2 *worker* (FastAPI menyebutnya kasus khusus untuk satu server, bukan klaster) | **tinggi**: menentukan titik runtuh, laju penerimaan saat jenuh, dan kerja basi; menjadi syarat berlaku klaim (23.13.1) |
| R42 | Klien *carrier* | *pool* httpx 80 koneksi (klien bersama per *pod*), `CARRIER_TIMEOUT_SECONDS` 10 | B-konv | kontinuitas K1 (`carrier_client.py`: `max_connections=80`, klien modul bersama; templat) [F] | — | sedang |
| R43 | Aturan *readiness* HPA CPU dan umur *pod* | `cpu-initialization-period` 5 menit, `initial-readiness-delay` 30 s (bawaan; tidak dapat diubah di *control plane* terkelola [P]); umur *pod* pertama saat *onset* ±250–275 s, dicatat per *run* | B | dok HPA dan kode `replica_calculator.go` (`GetRawResourceReplicas` meneruskan nama *resource*, jadi logika *readiness* berlaku untuk Resource `AverageValue`; tidak berlaku untuk metrik Pods) [F, tinjauan v0.4]; umur dari R22 dan kind `metadata.json` [F]. **Dicek ulang 2026-11-01:** dok HPA dan referensi `kube-controller-manager` memberi `--horizontal-pod-autoscaler-initial-readiness-delay` 30 s dan `--horizontal-pod-autoscaler-cpu-initialization-period` 5 m, hanya dapat diatur untuk seluruh klaster, dan menggambarkannya untuk metrik CPU [F, lewat ringkasan alat, kutipan belum diverifikasi kata per kata]; dok EKS tidak menyebutnya → nilai bawaan di EKS tetap [P]; diamati tidak langsung di pilot lewat *run* CPU-mati (perlakuan *pod* baru) | — | **tinggi untuk H2**, terutama lewat perlakuan *pod* baru |
| R44 | *Grace period* terminasi | 30 s (bawaan) | B | bawaan Kubernetes | — | rendah (menutup kerja basi sebelum *run* berikutnya) |
| R45 | Ambang "runtuh" | *goodput* < ½ × P (P = plato satu *pod* dengan *shedding*) | B-rumus; titik tengah DEC, berbasis lewat kepekaan | keluaran satu *pod* bimodal pada data K1: runtuh 0–7,5 req/s, tidak runtuh 41–44 req/s (Part 08 §8.11; kampanye B1). Setiap ambang antara ±0,25 × P dan ±0,9 × P memberi putusan yang sama pada data K1 [H] | *goodput* ≥ C_SLO (K2; gagal pada data K1) | rendah selama keluaran tetap bimodal |
| R46 | Penyaring Ready H2p | *pod* Ready sepanjang 60 s (`min_over_time` + `kube_pod_status_ready_time` ≥ 60 s; metrik KSM 2.20 EXPERIMENTAL, versi dikunci) | B-rumus | Part 19 §19.3.1; Part 21 F9. **Tidak meniru** aturan CPU Resource: H2p selalu membuang *pod* sampai Ready ≥ 60 s, sedangkan Resource tetap memakai *pod* NotReady setelah 5 menit (v0.5, tinjauan v0.4 m-6) | tanpa penyaring | sedang (visibilitas *pod* baru, H3′) |
| R47 | Blok H3 (v0.6: H3′) | **v0.6:** b_H3′ = min(max(10, b′_perlu), b_max); b′_perlu = b terkecil dengan P(setara) ≥ 0,8 bila S3 = δ, SD 0,024, m R61; **13 pada r = 1,5**. **2026-11-01:** b_max ≥ 13 (pemilik: "b_max ≥ 13"), jadi b_H3′ = 13. **SR-10 (pemilik 2026-11-01):** SD 0,024 adalah proksi K1 dan **BELUM BERBASIS untuk r = 1,5**; dasarnya diperoleh di gerbang 4 lewat simulasi daya dengan varians pilot (protokol gerbang 4). Bila simulasi itu memberi b′_perlu > 13, b_max diputuskan ulang (bertanggal) sebelum gerbang 5. **2026-11-01 (pemilik, sesudah pilot):** SD dari pilot (SD per *run* gabungan 0,0108, df 4; selisih √2 × SD) pada **batas atas satu sisi 80%** (Browne 1995, *Stat. Med.* 14(17):1933–1940, doi:10.1002/sim.4780141709; Kieser & Wassmer 1996, *Biom. J.* 38(8):941–949, doi:10.1002/bimj.4710380806: batas atas 100(1 − γ)% memberi daya rencana dengan peluang ≥ 1 − γ; γ = 0,2 DEC, sejalan dengan daya 0,8) = 0,0238 → **b′_perlu = 19** pada m = 0,0290; **b_max ≥ 19** (pemilik), jadi **b_H3′ = 19**; BB SD SR-10 ditutup (Part 24 §24.22.2). Sampai v0.5.5: b_H3 = min(max(10, b_perlu), b_max); b_perlu pada δ dan SD 0,024; 17 pada r = 2,1 (36 pada r = 1,5) | B-rumus (proksi K1; daya 0,8 B-konv Cohen 1988) | 23.7; `k2_sim.py power --r 2.1` [H]; terikat R27 (dengan δ satu siklus, b_perlu 8) | b_H3 = 10 (v0.1) | sedang: SD 0,031 → daya 0,61 pada δ |
| R48 | Tingkat beban kedua (deskriptif) | λp2 = 1,5 × C_SLO; syarat: λp2 ≥ λ_buta_mati + 0,1 × C, B1-hidup tidak runtuh pada λp2, dan λp ≥ 1,8 × C; bila gagal, dibatalkan dan dicatat bertanggal | B-konv (titik *grid* kelebihan beban K2, Part 19 §19.3.5 d) + B-rumus (syarat dari langkah *ladder*), berbasis lewat kepekaan | K1: tanpa *shedding* gagal 99,9–100% pada 70–80 req/s (1,4–1,6 × C), dengan *shedding* plato pada 60–80 req/s [F, Part 08 §8.5, §8.11] | titik tengah jendela [λ_buta_mati, λ_runtuh_hidup] | nol terhadap uji; untuk tafsir: menunjukkan apakah pola bertahan di dekat titik runtuh |
| R49 | Jumlah blok perluasan deskriptif | 3 blok λp2; dilayani-mati di 3 blok penuh (dipilih ber-*seed*) | **BB** (DEC biaya), diterima dengan cek kepekaan | dipilih dari biaya (±7,5 jam termasuk pilot); kepekaan nol terhadap uji, karena tidak ada uji di atasnya; tafsir dibatasi R51; hasilnya tidak menentukan cakupan klaim (23.5.6) | 5 blok (sebaran lebih terlihat); 10 blok dengan uji | nol terhadap uji |
| R50 | Server metrik terpisah (laju-mati-T, konfirmatori sejak v0.5) | `METRICS_PORT` = 9464 (bebas); `prometheus_client.start_http_server` di *thread daemon*; Prometheus hanya men-*scrape* port ini pada *pod* varian | B | dok client_python: "*start a HTTP server in a daemon thread on the given port*" [F, dibaca 2026-10-26]; registri bawaan `registry=REGISTRY` sama dengan Instrumentator [F, kode `exposition.py`, tinjauan v0.4]; nomor port tidak memengaruhi hasil; versi `prometheus_client` dikunci (R56) | *sidecar exporter*; port Instrumentator kedua di *event loop* yang sama (tidak menguji apa pun) | nol (nomor port); mekanismenya adalah yang diuji H5 |
| R51 | Aturan bacaan deskriptif | "searah" bila ketiga selisih blok bertanda sama dengan tanda acuan (A: estimasi HL tingkat utama; B: prediksi S4b > 0), selain itu "campuran"; tanpa interval 95% (n = 3 → interval eksak terlebar 75%) | **BB** (DEC), diterima dengan cek kepekaan | aturan bacaan, bukan uji; peluang "searah" kebetulan dengan tanda acuan tetap = 0,125, ditulis di muka [H] (v0.4 salah menulis 0,25) | 2 dari 3 blok | nol terhadap uji |
| R52 | Sinyal laju selesai ("dilayani") | `http_requests_total` *handler* beban, dicatat setelah aplikasi selesai (termasuk permintaan yang kliennya sudah *timeout* dan respons 5xx; yang ditolak tidak terhitung) → `k2:http_requests_served:rate1m` (dipindah ke grup sinyal) → `k2_http_requests_served_per_second`; L\* sama dengan laju diterima | B-konv | sinyal H3/K1 K1 (Part 08 §8.10, Part 19 §19.3.4); bentuk contoh baku *prometheus-adapter* (*walkthrough*: `http_requests_total` → laju per detik, metrik Pods) [F, dibaca 2026-10-26]; kode Instrumentator v6.1.0 (`finally`) [F, tinjauan v0.4]; L\* sama karena di bawah C kedua laju sama | ambang dilayani sendiri (mis. 0,3 × C seperti K1; mengubah titik pemicu) | **tinggi untuk H4a**: rasio jenuh 0,96–1,01 di K1 |
| R54 | *Threadpool* dan *handler sync* (v0.5) | pembatas *threadpool* anyio 40 token (bawaan); `/metrics` (Instrumentator), `/health`, `/ready`, dan dependensi `get_shipping_service` adalah fungsi *sync* | B | dok FastAPI *Concurrency and async / await* (fungsi `def` di *threadpool* eksternal); dok anyio *Working with threads* (40); kode `health_handler.py:9`, `:14`, `shipping_handler.py:51`, `:58` [F] | `async` *handler* (mengubah kode K1) | **tinggi untuk H1b, H5, dan H2** |
| R55 | `scrape_timeout` Prometheus (v0.5) | 10 s (*scrape* 15 s) | B-konv | `prometheus-values.yaml:14–15`; kontinuitas K1 | 5 s (lebih cepat buta) | **tinggi untuk H1b dan H5** |
| R56 | Versi dependensi *image* (v0.5) | *base image* `python:3.11-slim` dirujuk *digest*; dependensi dikunci dengan *constraints* dari `pip freeze` (termasuk `prometheus_client`, `anyio`, `uvloop`, `httptools`); satu *build* untuk kind dan GKE | B | protokol gerbang 7 ("*Versions captured*"); Part 08 §8.10 (peringatan dependensi transitif tak terkunci di K1); `Dockerfile:1` dan `requirements.txt` sekarang tidak mengunci dependensi transitif [F] | *rebuild* bebas (versi dapat berbeda antara kind dan GKE) | sedang (batas *accept*/*parse* menentukan titik runtuh) |
| R57 | *Carrier-mock* (v0.5) | 5 replika; *request* 100m / *limit* 500m; jeda dasar 220 / 360 / 520 ms + tambahan zona + *jitter*, × `CARRIER_DELAY_SCALE`; *pool* `deps` n2d-standard-2 (v0.5.3: *node group* `deps` m6a.large, 2 vCPU, 8 GiB) | B-konv | kontinuitas K1 dan Part 19 §19.3.8 (CPU maks *carrier-mock* K1 0,41 *core* total pada puncak) [F] | `deps` n2d-standard-4 (aturan 70% Part 19) | rendah–sedang (CPU-mati dengan banyak *pod*) |
| R58 | Ukuran dan kapasitas `sut` (v0.5) | n2d-standard-8 (±28 *pod* pada 250m); naik ke n2d-standard-16 bila replika maks pilot > ½ kapasitas; bila kuota tidak ada, batas `maxReplicas` eksplisit untuk semua konfigurasi (23.10). **v0.5.3 (EKS):** m6a.2xlarge (8 vCPU, 32 GiB; ±28 *pod*; batas *pod* VPC CNI 4 × (15 − 1) + 2 = 58), naik ke m6a.4xlarge (16 vCPU) | B-rumus (Part 19 §19.3.2) + DEC (batas eksplisit sebagai cadangan), berbasis lewat kepekaan | Part 19 §19.3.2, §19.3.8; `gke.env.example`, `aws.env.example`; ENI dan IP per ENI m6a [F, dok tipe instans EC2] dengan rumus *max pods* EKS [F, dok *Choose an optimal instance type*]; kuota di catatan privat pemilik | `sut` n2d-standard-16 sejak awal | sedang (DQ7, CPU-mati) |
| R59 | Jendela *goodput* untuk "runtuh" di transien (v0.5) | k6 t 190–540 s (60 s setelah akhir kenaikan) | B-konv | aturan transien K2 (Part 19 §19.3.3) | seluruh jendela 120–540 s | rendah |
| R60 | Periode *sync* HPA (v0.5) | 15 s | B | dok HPA; GKE: periode hitung ulang standar 15 s [F]; v0.5.3 (EKS): bawaan Kubernetes `--horizontal-pod-autoscaler-sync-period` 15 s, EKS tidak mendokumentasikan nilai lain [P]; irama diukur di cek 17. **Terukur di EKS 2026-10-31:** `status.currentMetrics` HPA berganti tiap 15,0 s (median, jalur Resource dan laju diterima) [F, Part 24 §24.16.5] | — | rendah |
| R61 | Margin kesetaraan H3′ m (v0.6) | m = median fraksi buruk B1-hidup × 15 s / 420 s; sementara 0,0338 (transien 10-31); dibekukan dari pilot sebelum gerbang 5 (`h3_margin`). **Dari pilot P1 (2026-11-01): m = 0,0290** (B1-hidup 0,7994 dan 0,8223; Part 24 §24.22.1) | B-rumus | satu siklus HPA (*sync* 15 s, dok HPA; R60) dikali laju permintaan buruk satu *pod* yang kurang kapasitas, dibagi jendela 420 s (R26); batas kesetaraan dari efek terkecil yang penting dan ditetapkan di muka (Lakens 2017, *Social Psychological and Personality Science* 8(4), 355–362) [F] | δ_min(r) (⅓ siklus pada r = 1,5; di bawah resolusi HPA, b besar); ½ siklus (b′ 19–30); 2 siklus (terlalu longgar) | tinggi untuk H3′ (menentukan "setara"); rentang 0,032–0,036 (K1 vs EKS) hampir tidak menggeser peluang |

**Catatan register:**
- **R53 (konkurensi) dihapus di v0.5** (tinjauan v0.4 M-5); nomornya tidak dipakai ulang.
- **Belum tercatat sebagai entri, dicatat di gerbang 1:** mode *dataplane*/kube-proxy GKE [BD] (pengaruh rendah pada penyebaran
  koneksi baru). v0.5.3 (EKS): mode kube-proxy *add-on* EKS dan versi *add-on* VPC CNI [BD], dengan pengaruh yang sama.
  **Terjawab 2026-10-30/31:** kube-proxy v1.35.3-eksbuild.62 mode iptables, VPC CNI v1.22.4-eksbuild.10, sama di kedua
  klaster *ladder* (Part 24 §24.14.2, §24.16.2).
- **v0.5.3:** R17, R21, R25, R57, R58, R60 diperbarui untuk EKS (23.1.2). Jumlah entri dan entri BB tidak berubah.
- **v0.5.5:** R09, R17, R18 diperbarui (MF-1). Labelnya tetap B-rumus, karena rumus R17 tidak berubah; yang berubah titik
  ukur (langsung) dan frekuensinya (per *node* `sut`). Jumlah entri dan entri BB tidak berubah.

- **v0.6:** R61 baru (margin m H3′); R29, R30, R47 diperbarui. Entri BB tidak bertambah, karena m berbasis rumus dari
  pengukuran.

**Rekap:** 60 entri sejak v0.6 (R01–R61 tanpa R53; sampai v0.5.5 59 entri).
- **2026-11-01 (SR-10):** SD proksi di R47 untuk r = 1,5 menjadi BB tambahan, diterima sampai gerbang 4 (simulasi daya
  dengan varians pilot). Kampanye tidak boleh mulai selama BB ini belum ditutup.
- **4 BELUM BERBASIS, semuanya diterima dengan cek kepekaan:** R04 (rendah–sedang) dan R33 (nol terhadap uji); R49 dan R51
  (nol terhadap uji; hanya perluasan deskriptif).
- **Ditutup di v0.5:** R32 (dasar laju gagal DQ terukur; tinjauan v0.4 menilai BB karena melingkar); R56 (dependensi dikunci).
- **Label dibetulkan di v0.5:** R03, R05, R08, R10, R11 (DEC kontinuitas / konvensi), R27 (premis δ), R46 (dasar tertulis);
  kepekaan R16, R21; R29 (galat RM1).
- **Ditambahkan di v0.5:** R54–R60. **Dilengkapi:** R20 (`scrape_timeout`), R40 (*initialDelay*), R41 (rujukan R54).
- Label di tabel ini ditulis menurut dasar yang ditemukan, bukan menurut keputusan.
- **2026-11-01 (pemeriksaan ganda gerbang 2, Part 24 §24.19):** angka terukur diisi di 23.11.1. R05, R16, R21, R24, R27,
  R60 dilengkapi angka EKS; R17, R30, R43 dicek ulang di sumber. Label tidak berubah, entri BB tidak bertambah.

### 23.11.1 Angka terukur *ladder* EKS 2026-10-31 (pengisian angka dari aturan tertulis, 23.1.1 butir 1)

Sumber: `experiment-results-topik-a-eks/ladder-2026-10-31/analysis/calibration.json`, `checks/`, dan `transients/`
(keluaran laptop; Part 24 §24.16). Bukti gerbang 1–2, bukan data tesis.

| Besaran | Aturan | Nilai | Status untuk pilot |
|---|---|---|---|
| C₁ (putaran 1, K = 0) | R07, R08 | 50 req/s (klaster 10-30, disalin; Part 24 D9) | tetap |
| C_SLO (putaran 2, K = 50) | R08 | 45 req/s | angka masukan; diukur ulang di hari pilot (R09) |
| K | R10, R11 | 50; K tersirat ⌈45 × 1 s⌉ = 45; perubahan C terhadap C₁ 0,10, jadi konvergen (≤ 10%); R11 diterima (*shed* pada C_SLO 0,0%) | tetap 50 |
| P, ½ × P | R45 | 41,82 dan 20,91 req/s | tetap |
| λ_buta_mati, λ_runtuh_hidup | 23.8 | 55 req/s (10-30); 100 req/s (*grid* 75 → 100) | — |
| L\* | R16 | 36 req/s | tetap |
| λ0 | R05 | 9,0 req/s | tetap |
| λp, r | R03, R04 | 67,5 req/s, r = 1,5 (margin gagal pada 2,1 dan 1,8 × C; transien B1-mati runtuh, B1-hidup bertahan) | tetap |
| N_perlu | 23.8 | 2 | — |
| δ | R27 | 0,0119 (±⅓ siklus) | tetap |
| m | R61 | sementara 0,0338 (transien B1-hidup 0,947) | dibekukan dari pilot |
| b′_perlu | R47 | 13 (P(setara) 0,71 pada b = 10); b H3 berarah 36 (riwayat) | b_H3′ = min(maks(10, 13), b_max) |
| T_CPU | R17 | 304m (kurva *ladder*); 288m (cek pemicu, galat baku relatif 2,1%); putaran 1 K = 0: 211m | dikalibrasi per *node* `sut` (MF-1) |
| Toleransi pemicu | R18 | laju diterima ±0,030; laju selesai ±0,030; H2p ±0,075; Resource ±0,198 (semuanya di dalam 1,10 ± toleransi) | dicek ulang per sesi |
| Jalur Resource, periode *sync* | R21, R60 | 15,0 s (median, cek 17) | — |
| *Behavior* | R19 | keempat HPA tanpa `behavior` dan `tolerance` (cek 6) | — |
| λp2 | R48 | gugur (λp < 1,8 × C); perluasan A tidak dijalankan | — |
| Rasio jenuh 0,7 / 0,8 / 0,9 × C | 23.8 | 1,207 / 1,056 / 0,939 | baris RM4 dari kampanye (MF-3) |
| CPU per permintaan pada C | 23.8 | 8,25 ms (10-30: 6,11 ms; Part 24 §24.16.6) | kovariat (SR-18 bila diterima) |

## 23.12 Yang harus dikerjakan sebelum *ladder*

**v0.5.3 (EKS, 23.1.2): butir 1–3 diganti sebagai berikut.** Teks GKE di bawahnya tetap sebagai riwayat dan masih berlaku
untuk K2.

- **1′. Versi EKS dan *platform version*:**
  - versi 1.35 ditulis eksplisit (`K8S_MINOR`); dukungan standar sampai 2027-03-27, dan klaster dihapus sebelum itu,
    jadi tidak masuk *extended support* US$0,60 per jam;
  - *platform version* tidak dapat dikunci ("*You cannot change the platform version*") dan diperbarui EKS sendiri, jadi
    dicatat saat pembuatan, per *run* (DQ8: `gitVersion` server dan kubelet), dan tiap 10 menit di VM *runner*;
  - *managed node group* tidak ikut diperbarui;
  - perkakas: `scripts/k2/aws/create-cluster.sh` dan `infrastructure/k2/aws/eksctl-cluster.yaml` (uji kering lokal lolos
    2026-10-29, Part 24 §24.13.4).
- **2′. *metrics-server*:**
  - *add-on* bawaan eksctl dimatikan; *chart* 3.14.0 dipasang `install-stack.sh` dengan `K2_PLATFORM=eks`;
  - cek di langkah 0 *ladder* (v0.5.4, `scripts/k2/aws/step0-checks.sh`; sampai v0.5.3 di S-L4): APIService
    `v1beta1.metrics.k8s.io` Available dan `kubectl top nodes`, tanpa `--kubelet-insecure-tls` (R21);
  - bila gagal: aturan cadangan Part 24 §24.13.6 (keputusan pemilik, bukan *flag* diam-diam).
- **3′. Kuota (per region, di ap-south-1):** kuota vCPU "*Running On-Demand Standard (A, C, D, H, I, M, R, T, Z) instances*" (L-1216C47A) ≥ 18
  (16 untuk *node group* dan 2 untuk *runner*), dan ≥ 26 untuk opsi `sut` m6a.4xlarge (R58) [H]. Rincian akun di catatan
  privat pemilik.

1. **Perbaikan *release channel*** (penghalang Hari 1 di GKE untuk desain apa pun, juga K2). Opsi tanpa *release channel*
   tidak tersedia bagi pelanggan baru [F, dok GKE *release channels*, dibaca 2026-10-26], jadi:
   - pilih *channel*;
   - buang `--no-enable-autoupgrade`;
   - pasang pengecualian `no_minor_or_node_upgrades` sampai akhir dukungan dan `no_upgrades` ≤ 30 hari per tahap;
   - cek dulu dengan `gcloud container get-server-config`;
   - ubah `scripts/k2/gke/create-cluster.sh:24` (masih `--release-channel None`) dan `maintenance-exclusion.sh`, serta teks
     Part 19 §19.3.8 dan Part 22 §22.3 bila K2 juga dipertahankan.
2. **Profil HPA:** aktifkan `autoscaling.googleapis.com`, beri `roles/autoscaling.metricsWriter` pada SA *node*, pasang
   `--hpa-profile performance`, lalu verifikasi lewat *event reason* `HpaProfilePerformance` dan *request*
   `gke-metrics-agent` (R21). Di desain ini profil menyentuh perlakuan CPU-mati.
3. **Kuota (v0.5):** cek kuota untuk opsi `sut` n2d-standard-16 sebelum *ladder* (R58; rincian di catatan privat pemilik).
4. **Perubahan kode dan perkakas** (implementasi, tanpa *cloud*):
   - **layanan:** `http_requests_received_total` di `AdmissionControlMiddleware` (naik untuk setiap permintaan HTTP
     non-*exempt* sebelum cek K dan juga saat K = 0), dengan uji unit:
     - jumlah sama untuk K = 0 dan K > 0 di bawah K;
     - permintaan yang ditolak ikut terhitung;
     - `/metrics`, `/health`, `/ready` tidak terhitung; `/`, `/docs`, dan 403 *gateway* terhitung.

     Deret K2 tidak berubah.
   - **layanan, laju-mati-T:** `METRICS_PORT` (bawaan 0 = mati). Bila > 0, `prometheus_client.start_http_server` dijalankan
     saat *startup* pada port itu. Uji unit:
     - registri yang dilayani sama dengan `/metrics` Instrumentator;
     - nilai 0 tidak membuka port apa pun.
   - ***image* (v0.5):** *base image* dengan *digest*, berkas *constraints* dari `pip freeze`, satu *build* yang dimuat ke kind
     dan didorong ke Artifact Registry (v0.5.3: ECR, `scripts/k2/aws/build-push.sh`) dengan *digest* yang sama; `pip freeze`
     disimpan untuk catatan gerbang 1 (R56).
   - **Prometheus, laju-mati-T:** *relabel* di job `ecommerce-services` sehingga *pod* berlabel `k2-metrics=thread` hanya
     di-*scrape* di `METRICS_PORT`, dan *pod* lain tetap di port layanan. Tujuannya satu target per *pod*, tanpa deret
     ganda.
   - **Prometheus/*adapter*:**
     - aturan `k2:http_requests_received:rate1m` (grup `k2-autoscaling-signals`, interval 15 s) dan metrik *adapter*
       `k2_http_requests_received_per_second`;
     - aturan `k2:http_requests_served:rate1m` dipindah dari grup diagnostik ke grup sinyal, dengan metrik *adapter*
       `k2_http_requests_served_per_second`;
     - aturan dan metrik K2 tetap.
   - **templat:**
     - `cpu.yaml` (HPA Resource `AverageValue`, tanpa `behavior`) untuk CPU-mati;
     - `h2p.yaml` apa adanya untuk CPU-hidup;
     - varian `h3.yaml` yang membaca metrik diterima (laju-mati, laju-mati-T, laju-hidup) dan metrik selesai
       (dilayani-hidup, dilayani-mati);
     - templat cek pemicu: satu HPA multi-metrik min = maks = 1.
   - **`k2_runner.py`:**
     - delapan konfigurasi blok penuh dengan `MAX_INFLIGHT_REQUESTS` per konfigurasi (mati = 0, hidup = K), termasuk
       laju-mati-T (label *pod* `k2-metrics=thread`, `METRICS_PORT`) dan dilayani-hidup;
     - konfigurasi deskriptif dilayani-mati;
     - `make_plan` untuk blok penuh, blok H3, dan blok λp2 (λp per blok), dengan penempatan dilayani-mati di 3 blok penuh
       ber-*seed*.
   - **`k2_analysis.py`:**
     - keluarga RM1 (Holm atas {H1, H5, H2}, p_H1 = maks(p_H1a, p_TOST,H1b)), RM2, dan RM4 (H4a bersyarat);
     - `decision_level` dengan α langkah Holm;
     - bacaan H1b empat tingkat dengan interval 1 − 2α langkah Holm; putusan H1; catatan lantai;
     - δ_min(r) dari r final; tingkat ½ × dan 2 × δ;
     - tabel kalimat 23.6 (termasuk H5 dan RM4 bersyarat rasio jenuh);
     - HL H3′ per jenis blok (kepekaan);
     - tabel deskriptif 23.5.6 A–B (selisih per blok, median, bacaan R51 dengan tanda acuan), terpisah dari tabel uji dan
       berlabel "deskriptif".
   - **`run_outcomes`:** status tiga komponen (23.5.5), dua definisi T_cukup, komposisi, O1, *error rate*, *goodput*,
     replika-detik, g(N), umur *pod* saat *onset*, dan transisi Ready.
   - **`calibrate`:** plato P, ambang runtuh ½ × P, λ_runtuh_hidup dan λ_buta_mati, margin λp (R03), kriteria terima K
     (R11), aturan C_SLO sampel gabungan (R08), toleransi pemicu dari SD 3 ulangan per jalur (R18), r, δ, b_perlu, dan
     rasio jenuh untuk 0,7 / 0,8 / 0,9 × C.
   - **`transient_rows`:** syarat R03 dengan jendela R59.
   - **`k2_checks.py`:** rasio pemicu laju diterima, laju selesai, H2p, dan Resource dari satu HPA multi-metrik.
   - **`k2_dq.py`:** DQ6 hanya untuk konfigurasi hidup dan membaca deret diterima; DQ5 tanpa KEDA dan *auth-db*; DQ7
     memperlakukan `TooManyReplicas` sebagai keluaran bila batas eksplisit R58 dipakai; uji negatifnya.
5. **Cek ulang di kind** (bagian gerbang 3 untuk unsur baru), dengan *image* yang sama dengan GKE: satu blok penuh
   (delapan konfigurasi ditambah dilayani-mati), satu blok H3, dan satu *run* pada λp2. Cek bahwa:
   - laju-mati-T punya tepat satu target per *pod* (port metrik terpisah) dan tidak ada deret ganda; `up` port itu
     dicatat sepanjang *run*, dibandingkan dengan `up` laju-mati;
   - laju selesai = laju diterima (≤ 1%) di bawah C, dan laju selesai tidak memuat *shed* di atas C;
   - penghitung diterima = laju k6 (≤ 1%) di bawah C pada kedua kondisi, dan kondisi hidup = dilayani + ditolak;
   - satu HPA multi-metrik min = maks = 1 melaporkan semua `status.currentMetrics` (R18); bila tidak, cek pemicu berurutan;
   - laju-mati, laju-mati-T, dan CPU-mati berperilaku seperti yang dilaporkan status tiga komponen;
   - DQ6 tidak dijalankan pada konfigurasi mati, dan DQ lain tidak mengeksklusi kegagalan setelah *onset*;
   - laporan menghasilkan tabel 23.6, 23.7, keluaran 23.5.5, dan tabel deskriptif 23.5.6.

   Biaya nol.
6. **Register parameter layanan:** R39–R44 dan R54–R60 sudah masuk register. Nilainya dicek ulang di catatan gerbang 1 dari
   objek yang berjalan.
7. **Persetujuan:**
   - pembimbing: persetujuan prinsip atas judul, rumusan masalah, dan hipotesis (bahan 23.3.4) **sebelum *ladder***;
   - pemilik: desain dan biaya *ladder*.

## 23.13 Risiko, batasan, dan pertanyaan penguji

- **H1a dapat ditebak.** Kontribusinya adalah formalisasi terkontrol, besar efek, dan pemisahan efek perlindungan dari
  efek sinyal (B1). H1b, H5, dan H2 terbuka.
- **Cakupan klaim H1 ditentukan H5 (v0.5).** Bila laju-mati-T menskalakan, klaim prasyarat hanya berlaku untuk metrik yang
  dilayani jalur permintaan; ini sudah ditulis di tabel kalimat 23.6 sebelum data.
- **Orisinalitas** ±6–7,5/10 [P]:
  - fenomena metrik aplikasi yang hilang saat kelebihan beban sudah tercatat sebagai tantangan produksi (Straesser dkk.
    2022: "*Scaling metrics might be delayed, invalid, or unavailable*");
  - prinsip "hitung sinyal sebelum titik penolakan" sudah dikenal praktik (KEDA HTTP *add-on* dan Knative mengukur di luar
    kontainer), jadi RM4 ditulis bersyarat ambang;
  - studi terkontrol "*shedding* × sinyal HPA standar" tidak ditemukan di tiga penelusuran (Part 16; tinjauan v0.1 dan v0.4).
- **Satu layanan, satu pola, satu tingkat beban utama:** klaim ditulis bersyarat (23.13.1). Mekanisme buta bergantung pada
  arsitektur layanan (satu proses *async*, satu *worker*, *backlog* 2048, *threadpool* 40, *handler sync*, *probe*; R39–R41,
  R54). *Auth* di pilot K1 tidak buta. Tingkat beban kedua (23.5.6 A) hanya memberi bukti deskriptif.
- **Penghitung diterima tidak melihat antrean *accept* kernel.** Klaim H1 ditulis untuk "sinyal laju yang dihitung
  aplikasi". Penghitung di *ingress* atau *gateway* di luar cakupan.
- **"Mati" = tanpa *admission control* di dalam *pod*.** *Readiness* dan Endpoints tetap mengeluarkan *pod* yang runtuh.
- **Di *cloud* (EKS sejak v0.5.3) titik runtuh dapat bergeser.** Syarat R03, margin λp, dan aturan R04 menangkapnya
  sebelum pilot.
- **(v0.5.3) *Platform version* EKS diperbarui AWS dan tidak dapat dikunci.** DQ8 mengulang *run* yang versi servernya
  berubah. Log versi tiap 10 menit di VM *runner* memberi waktu perubahan di antara *run* (Part 24 §24.13, I-14). Klaster
  dibuat sekali (P2, v0.5.4) pada *platform version* terbaru; versinya dicatat di catatan gerbang dan per *run*.
- **Skala *carrier* 1,0 membuat C_SLO peka**, karena p95 dasar dekat SLO (R13). Kesetaraan pemicu tidak terganggu; λp/C
  sebenarnya dapat bergeser satu langkah (R09 mengukurnya).
- **H2 bergantung pada jalur CPU platform** dan aturan *readiness* HPA. Dilaporkan bersama cek 17, umur *pod*, dan transisi
  Ready.
- **H3′ memuat dinamika transien, visibilitas *pod* baru, dan g(N)** (23.5.4). Dilaporkan bersama kovariat R38.
- **H4a hampir ditentukan rasio jenuh** (0,96–1,01 di K1). Klaimnya bersyarat ambang (S13). Pada rasio dekat 1 hasil per
  *run* dapat bimodal.
- **δ = ±⅓ siklus HPA pada r = 1,5** (±setengah siklus pada r = 2,1), bukan satu siklus. Kolom 2 × δ dibaca sebagai "≈ 0,8 siklus" (SR-17).
- **Blok penuh lebih panjang** (8–9 konfigurasi, ±2,5–2,8 jam), sehingga selisih berpasangan berjarak lebih jauh. Urutan
  acak dan cek *lag*-1 tetap berlaku; HL H3′ dilaporkan per jenis blok.
- **Kedatangan k6 tersebar rata, bukan Poisson,** jadi kapasitas terukur cenderung optimistis.
- **Pertanyaan penguji yang mungkin:**
  - "Kalau di pilot sudah terlihat, apa yang baru?"
  - "Perbaikannya karena sinyal atau karena *shedding*-nya sendiri?" (B1 di setiap blok menjawabnya.)
  - "Butanya karena *shedding*, karena cara menghitung, atau karena *endpoint* metrik?" (penghitung sama di kedua kondisi;
    letak *endpoint* diuji H5.)
  - "`/metrics` FastAPI Anda berjalan di *threadpool* 40 bersama dependensi setiap permintaan. Apakah kebutaan berasal dari
    situ?" (H5, R54.)
  - "Dengan *shedding* pun 89% permintaan B1 buruk; perlindungannya di mana?" (23.2.)
  - "Bila tanpa *shedding* laju ternyata jelas membantu, apa putusan H1?" (tidak didukung; 23.6.)
  - "Berapa galat keluarga RM1?" (≤ 0,025; H1 masuk Holm lewat p_H1 = maks.)
  - "Kenapa hanya *shipping*?"
  - "Kenapa KEDA dibuang padahal ada di judul lama?" (K1 menjawab: tidak berbeda saat ada *shedding*.)
  - "Dari mana 2,1 × C dan δ? Bukankah satu siklus bernilai 0,032?" (R03, R27: δ konvensi K2, ±setengah siklus.)
  - "Kenapa H3 diganti uji kesetaraan setelah *ladder*? Bukankah itu menyesuaikan hipotesis dengan data?" (23.19.
    Penggantian dicatat bertanggal sebelum pilot. Data *ladder* tidak memuat kontras CPU-hidup vs laju-hidup. RM2 sudah
    netral sejak v0.5, dan H3′ tetap dapat berakhir "laju unggul secara praktis" bila efeknya sebesar K1.)
  - "Kenapa ada dua ambang, δ dan m?" (23.6: δ untuk uji berarah, m = satu siklus HPA untuk kesetaraan.)
  - "Mengapa tingkat beban utama di tepi atas jendela?" (margin λp, R03.)
  - "H4a dapat dihitung dari P / L\* sebelum eksperimen. Apa yang ditambahkan eksperimen?" (klaim bersyarat; eksperimen
    menguji apakah aritmetika itu terlihat pada keluaran di bawah dinamika *spike*.)
  - "K1 sendiri menunjukkan laju selesai bekerja dengan *shedding*." (Ya, pada ambang 0,3 × C; RM4 bersyarat ambang.)
  - "Apakah *runtime image* Anda sama dengan K1 dan kind?" (R56.)
  - "Apakah *shedding* di *pod* realistis dibanding di *gateway*?"
  - "Kenapa CPU dikalibrasi, padahal praktisi memakai 80%?"
  - "Bagaimana HPA memperlakukan *pod* yang NotReady?" (R43.)
  - "Apakah berlaku pada kelebihan beban yang lebih ringan?" (λp2, 23.5.6 A.)
  - "Kenapa hanya CPU dan laju? Bagaimana dengan sinyal lain?" (S12.)

### 23.13.1 Syarat berlaku klaim

Klaim RM1, RM2, dan RM4 berlaku untuk sistem yang memenuhi syarat di bawah. Kolom "bila tidak terpenuhi" adalah dugaan
[P], bukan hasil. Tabel ini masuk BAB 5 sebagai batas validitas eksternal.

| # | Syarat | Nilai di desain | Dasar | Bila tidak terpenuhi, yang diperkirakan berubah [P] | Bukti yang ada |
|---|---|---|---|---|---|
| S1 | Layanan Python *async* satu proses per kontainer; `/metrics` dan dependensi beban *sync* di *threadpool* anyio (40) dan *event loop* yang sama; `scrape_timeout` 10 s | uvicorn 1 *worker* (R41), R54, R55 | dokumentasi FastAPI dan anyio [F] | *runtime* dengan *thread* atau proses terpisah untuk metrik (umum di Go dan Java): *scrape* lebih tahan, tetapi penghitung tetap kurang menghitung saat jenuh | **H5 (konfirmatori)**: laju-mati-T |
| S2 | Penghitung laju di dalam aplikasi: diterima (saat masuk, sebelum *shedding*) atau selesai (sesudah *shedding*) | R15, R52 | — | penghitung di *ingress*, *gateway*, atau *service mesh* melihat beban walau *pod* runtuh, jadi H1b kemungkinan "laju membantu"; *shedding* di *gateway* membuat laju di *pod* = laju selesai | Straesser dkk. 2022 (metrik aplikasi dapat hilang saat kelebihan beban); letak penghitung di dalam aplikasi diuji di RM4; *gateway* tidak diuji |
| S3 | *Shedding* di dalam *pod* (*middleware* terluar), K = C × SLO | R10, R14 | Part 08 §8.10 | *shedding* di *gateway* tidak memakan CPU *pod*: plato lebih tinggi, CPU tidak naik oleh biaya menolak, H3 dapat bergeser | *ladder* K1: penempatan *shedding* di dalam lapisan lain runtuh pada 105 req/s (Part 08 §8.10–8.11) |
| S4 | Kapasitas satu *pod* dibatasi CPU di *limit* 500m walau layanan menunggu dependensi | R24 | K1 (Thesis-2.3 5.1) | layanan yang dibatasi slot atau koneksi (desain K2 dengan *bulkhead*): CPU berhenti naik sebelum kapasitas, sehingga H3 cenderung ke laju | kind K2 W = 10 (Part 21 F14) [indikatif] |
| S5 | Beban melonjak (*spike*, naik dalam 10 s) di atas titik runtuh tanpa *shedding* | R02, R03 | K1 | kenaikan pelan: HPA laju mungkin sempat menskalakan sebelum *pod* runtuh, sehingga "prasyarat" melemah | K1 *gradual* (dengan *shedding*); tidak diuji tanpa *shedding* |
| S6 | Tingkat beban di dalam jendela: di atas titik runtuh tanpa *shedding* (±1,2 × C di K1) dan ≤ 0,8 × titik runtuh dengan *shedding* (margin R03) | 2,1 × C; 1,5 × C deskriptif | *ladder* | di bawah jendela, H1b dan H2 hilang (tidak ada yang runtuh); di atasnya, H1a hilang (semua runtuh) | *ladder* putaran 1–2 (dosis–respons mekanisme); λp2 (23.5.6 A) |
| S7 | *Readiness* 15 s × 6; *pod* NotReady keluar dari Endpoints; `STABILIZE_WAIT` ≥ 120 s | R39, R22 | K1 | *probe* lebih cepat: *pod* runtuh keluar lebih cepat, CPU-mati membaik; *probe* yang membuat *pod* pertama NotReady sebelum umur 5 menit membuat CPU-nya disisihkan | — |
| S8 | HPA bawaan (toleransi 10%, *sync* 15 s, *behavior* bawaan, periode inisialisasi CPU 5 menit) | R19, R43, R60 | dokumentasi Kubernetes [F] | *behavior* lebih agresif mempercepat semua konfigurasi; selisih dapat mengecil | K1 H2 (CPU 50%, *behavior* cepat) |
| S9 | **(v0.5.3)** EKS dengan *metrics-server* v0.9.0 yang dipasang sendiri, resolusi 15 s (jalur CPU Resource); sampai v0.5.2: GKE dengan profil Performance HPA | R21, R25 | dokumentasi AWS dan README *metrics-server* [F] | platform dengan jalur CPU lebih lambat (AKS ±61 s) membuat H2 condong ke laju; jalur yang lebih cepat (misalnya profil Performance GKE) mungkin menguntungkan CPU-mati (diukur di cek 17 hanya untuk platform yang dipakai) | data K1 di AKS; kind (Part 24 §24.4) |
| S10 | Permintaan dengan biaya CPU dan waktu tunggu seperti *shipping* | R01, R13 | K1 | layanan dengan permintaan murah dan cepat (seperti *auth* K1) mungkin tidak buta | pilot K1: *auth* tidak buta |
| S11 | Kedatangan *open-loop* deterministik (k6) | R23 | dok k6 [F] | kedatangan Poisson: antrean lebih panjang, titik runtuh lebih rendah | — |
| S12 | Sinyal yang dicakup: CPU (Resource dan H2p), laju diterima (dengan *endpoint* metrik di jalur permintaan dan di *thread* terpisah), laju selesai | 23.5.1 | dok Kubernetes HPA, *prometheus-adapter* [F] | **tidak dicakup:** konkurensi (dihapus v0.5: *gauge* di sini diukur sesudah penerimaan dan dibatasi K menurut konstruksinya, sedangkan Knative mengukurnya di *queue-proxy* di luar kontainer; saran penelitian lanjutan dengan pengukuran di luar kontainer); laju ditolak (0 di bawah kapasitas, jadi sebagai metrik tunggal membuat HPA turun ke minimum); latensi (tidak sebanding dengan jumlah replika, padahal rumus HPA mengandaikan itu); memori (tidak mengikuti beban pada layanan *async* ini); laju di *gateway* (mengubah jalur permintaan). Klaim tidak berlaku untuk sinyal-sinyal ini | saran penelitian lanjutan |
| S13 | **Rasio jenuh P / (1,1 × L\*) < 1** (ambang laju di atas plato satu *pod*), untuk klaim RM4; v0.5.5 (MF-3): diukur per blok penuh dari B1-hidup kampanye, dan semua blok harus < 1 | R16, R52 | rumus HPA ⌈N × rasio⌉ dan toleransi 10% [F] | rasio ≥ 1 (mis. L\* = 0,7 × C, atau ambang K1 0,3 × C): HPA laju selesai menskalakan dengan *shedding*, jadi klaim "harus sebelum titik *shedding*" tidak berlaku | K1: laju selesai pada ambang 0,3 × C adalah konfigurasi terbaik (0,096); rasio jenuh *ladder* K1 0,96–1,01 pada 0,8 × C |
| S14 (2026-11-01, SR-3) | **Tanpa *shedding*, laju yang diterima aplikasi saat kewalahan berada di bawah 1,1 × L\*** (penghitung diterima berada sesudah antrean *accept* kernel). Untuk klaim "*shedding* adalah prasyarat" (H1) dan H5 | R15, R41 | *ladder* 1b: 25,4–26,5 req/s vs ambang 39,6 (rasio 0,64–0,67); kind 21,8–23,5 [F] | ambang laju di bawah laju penerimaan saat kewalahan (mis. L\* ≤ ±0,5 × C): HPA laju tanpa *shedding* dapat sempat memicu, jadi klaim prasyarat tidak berlaku | kalimat H1 memuat "pada ambang di atas laju penerimaan aplikasi saat kewalahan" |
| S15 (2026-11-01, SR-11) | **Beban puncak cukup dilayani 2 *pod*** (λp / C_SLO = 1,5, N_perlu = 2): klaim RM2 tentang pemicu pertama, bukan penskalaan bertahap | R03, R04 | *ladder* 10-31, R04 [F] | N_perlu ≥ 3 (r ≥ 2,1): batas rasio CPU dapat memperlambat langkah kedua; tidak diuji di sini, karena *shedding* di dalam *pod* runtuh di ≤ 100 req/s | kalimat H3′ memuat "pada beban satu langkah penskalaan" (sudah sejak v0.6) |

## 23.14 Sumber

- K1:
  - Part 08 §8.5 (*ladder* v1), §8.7 (pilot v1), §8.9 (mekanisme dan perbaikan), §8.10–8.11 (*ladder* v2 dengan batas
    *in-flight*), §8.13 (DQ kampanye);
  - Part 13 §13.3 (proposal) dan §13.6.3 (hasil kampanye);
  - `experiment-results-openloop/analysis/cache` dan `experiment-results-pilot-openloop/analysis/cache` lewat
    `scripts/k2/k2_sim.py k1-proxy` (fraksi buruk SLO 1.000 ms); `experiment-results-openloop/analysis/ladder.json`;
    `experiment-results-openloop/pilot-config.env`.
- K2:
  - Part 19 §19.3.1, §19.3.2, §19.3.3, §19.3.7, §19.3.8–19.3.11, §19.4.8;
  - Part 21 §21.5, §21.6, §21.8, §21.9, §21.13;
  - Part 22 §22.6, §22.8, §22.9;
  - kode `scripts/k2/` (termasuk `k2_dq.py` baris 181–205 dan `k2_analysis.py` baris 779–783), `infrastructure/k2/`
    (termasuk `templates/h2p.yaml`, `helm/prometheus-values.yaml`), `backend/services/shipping-rate-service/`
    (`admission_control.py`, `health_handler.py`, `shipping_handler.py`, `carrier_client.py`, `Dockerfile`).
- Tinjauan:
  - [23-review-redteam-topik-a-v0.1.md](23-review-redteam-topik-a-v0.1.md) (2026-10-26; Lampiran A: `k1fb.py`, `b1good.py`,
    `simA.py`);
  - [23-review-redteam-topik-a-v0.4.md](23-review-redteam-topik-a-v0.4.md) (2026-10-26; Lampiran A: `pilotfb.py`, `k1b1.py`,
    `simR.py`, `podage.py`; verifikasi kode `replica_calculator.go`, Instrumentator v6.1.0, `exposition.py`).
- Dokumentasi resmi (dibaca 2026-10-26):
  - Kubernetes *Horizontal Pod Autoscaling* (`AverageValue` untuk metrik Resource; *pod* tanpa metrik dan belum siap;
    `cpu-initialization-period` 5 menit dan `initial-readiness-delay` 30 s; *behavior* bawaan; kondisi `ScalingActive`);
  - README *metrics-server* (pengumpulan dari kubelet `/metrics/resource`, tiap 15 s);
  - GKE *Horizontal Pod autoscaling* (toleransi 10%) dan *Configuring horizontal Pod autoscaling* (syarat profil
    Performance; *event* `HpaProfilePerformance`);
  - GKE *release channels* (opsi tanpa *channel* tidak tersedia bagi pelanggan baru; lingkup pengecualian);
  - dokumentasi k6 *ramping-arrival-rate*; NN/g;
  - FastAPI *FastAPI in Containers – Docker* (satu proses Uvicorn per kontainer di Kubernetes; R41) dan *Concurrency and
    async / await* (fungsi `def` di *threadpool*; R54);
  - anyio *Working with threads* (pembatas 40; R54);
  - client_python *Exporting – HTTP* (`start_http_server` di *thread daemon*; R50);
  - *prometheus-adapter* *walkthrough* (`http_requests_total` → laju per detik, metrik Pods; R52);
  - Knative *KPA-specific* dan *Autoscaling metrics* (alasan penghapusan konkurensi, S12).
- Dokumentasi resmi AWS (dibaca 2026-10-29, v0.5.3; tautan di Part 24 §24.13.3):
  - EKS *Kubernetes version lifecycle* (1.35 standar sampai 2027-03-27);
  - EKS *platform versions* (pembaruan otomatis, tidak dapat diubah);
  - halaman harga EKS (US$0,10 per jam; *extended support* US$0,60);
  - EKS *View resource usage with the Kubernetes Metrics Server* dan *Scale pod deployments with Horizontal Pod Autoscaler*;
  - EKS *Choose an optimal Amazon EC2 node instance type* (rumus *max pods*);
  - eksctl *Addons*, *VPC Configuration*, *Subnet Settings*, *EKS managed nodegroups*, *Custom AMI support*;
  - EC2 *General purpose instances* (m6a: AMD EPYC 7R13, 2 *thread* per *core*, ENI dan IP per ENI);
  - daftar harga publik On-Demand EC2 untuk 18 region, termasuk ap-south-1 dan us-east-1 (diterbitkan 2026-10-28);
    daftar harga EBS (gp3) dan AmazonEKS ap-south-1; halaman harga VPC (IPv4 publik);
  - API EKS `NodeRepairConfig` (*auto repair* mati secara bawaan).
- Literatur: Straesser dkk., ICPE 2022; TopFull, SIGCOMM 2024; Beyer dkk. 2016 (*Site Reliability Engineering*);
  Holm 1979; Hollander & Wolfe; Schuirmann 1987; Berger 1982; Bender & Lange 2001; Cohen 1988; daftar lengkap dan tautan
  di Part 16 bagian 2026-10-26.
- Simulasi:
  - v0.1: `power2x2.py`, `h2stress.py`, `h3levels.py`, `h1ab.py`;
  - v0.2: `simB.py` dan `k2_sim.py power --r 2.1`;
  - v0.5: `simC.py` (Holm RM1 atas {H1, H5, H2}, p_H1 = maks, kesetaraan H1b pada langkah Holm).
  - Semuanya ada di *scratchpad* sesi, tidak di repositori, dan memakai `k2_sim.py` serta `k2_stats.py` tanpa perubahan.

## 23.15 Catatan perubahan

| Tanggal | Versi | Perubahan | Pemicu |
|---|---|---|---|
| 2026-10-26 | v0 | usulan pertama: rancangan 2 × 2, hipotesis H1–H3, aturan keputusan, daya, *ladder* satu hari, register 35 entri, perkiraan jam dan biaya | permintaan pemilik |
| 2026-10-26 | v0.1 | (1) rancangan 2 × 3 lengkap dengan B1-mati dan B1-hidup di setiap blok; H1 dirumuskan ulang sebagai H1a (uji arah) dan H1b (bacaan kesetaraan) sehingga semua kontras konfirmatori berada di dalam satu kondisi *shedding* dan efek perlindungan langsung tidak masuk uji; putusan H1 dan tabel kalimat diperbarui. (2) DQ6 hanya untuk konfigurasi hidup (DQ6 v0 akan mengeksklusi *run* tanpa *shedding*). (3) g(N) masuk paket H3 dan menjadi kovariat R38. (4) toleransi cek pemicu dari SD 3 ulangan (R18 menjadi B-rumus). (5) `CARRIER_DELAY_SCALE` = 1,0 seperti K1 (R13 menjadi B-konv; langkah penyetelan skala di *ladder* dihapus). (6) keluaran mekanisme T_cukup dan status sinyal buta (R36, R37). (7) label λ0 menjadi B-konv replikasi kondisi bukti K1 (R05). Akibat: 72 *run*, ±30 jam klaster, ±US$22 pemakaian; BB 9 → 5; register 38 entri | tinjauan ulang atas v0 (2026-10-26); keputusan pemilik 2026-10-26: "terapkan semua rekomendasi" |
| 2026-10-26 | v0.2 | (1) syarat jendela R03 dan kriteria terima K R11 diganti kriteria "tidak runtuh" berbasis plato (R45), karena kriteria "*goodput* ≥ C_SLO" gagal pada data K1. (2) penghitung diterima, sama di kedua kondisi (R15), sehingga H1b dan H2 terbuka. (3) CPU-hidup = H2p (jalur sama dengan laju); CPU-mati tetap Resource. (4) δ = δ_min(r) aturan K2 (R27), tanpa klaim "setara" untuk H3; tingkat H3 seperti K2. (5) dua keluarga per rumusan masalah (R29); pernyataan galat. (6) b_H3 = 17 blok untuk H3 dengan blok H3 tambahan (R47); 74 *run* kampanye. (7) status sinyal tiga komponen (R37). (8) parameter mekanisme kondisi mati masuk register (R39–R44), kovariat umur *pod* dan transisi Ready, rumusan "mati" di gerbang 1. (9) angka B1-hidup dikoreksi (0,888, bukan ±0,60); efek perlindungan langsung ±0,11. (10) pemetaan proposal → K1 → topik A dan judul pilihan 3; persetujuan prinsip pembimbing sebelum *ladder*. (11) butir minor: kalimat "kecil", kepekaan SD, R21 eksplisit, cek 17 terdefinisi, kapasitas `sut`, asal 2,1 × C, biaya tetap, fungsi pilot. (12) R08 sampel gabungan, R09 ukur ulang singkat, R32 turunan. Akibat: 86 *run* termasuk pilot, ±35 jam klaster, ±US$26 pemakaian; BB 5 → 2 (keduanya diterima dengan cek kepekaan); register 47 entri | tinjauan independen atas v0.1 ([23-review-redteam-topik-a-v0.1.md](23-review-redteam-topik-a-v0.1.md), 5,5/10); keputusan pemilik 2026-10-26: "Perbaiki semua temuan" (opsi yang direkomendasikan tinjauan) |
| 2026-10-26 | v0.3 | (1) tabel syarat berlaku klaim (23.13.1, S1–S11). (2) R41 menjadi B: dokumentasi FastAPI menyarankan satu proses Uvicorn per kontainer di Kubernetes. (3) perluasan deskriptif A: tingkat beban kedua λp2 = 1,5 × C, 3 blok × 6 konfigurasi, syarat dari langkah *ladder* yang ada (R48). (4) perluasan deskriptif B: varian laju-mati-T dengan server metrik di *thread* terpisah, di 3 blok penuh + 1 *run* pilot (R50). (5) aturan bacaan deskriptif tanpa interval (R51) dan jumlah blok deskriptif (R49), keduanya BB yang diterima karena tidak menyentuh uji. (6) kode, *relabel*, `make_plan`, analisis, dan cek kind untuk unsur baru (23.12). Uji konfirmatori, b, dan b_H3 tidak berubah. Akibat: 108 *run* termasuk pilot (21 + 1 deskriptif), ±42 jam klaster, ±US$32 pemakaian; register 51 entri; BB 4 (semuanya diterima dengan cek kepekaan) | permintaan pemilik 2026-10-26 setelah pembahasan "klaim sempit" dan "kode yang sudah ada": tabel syarat berlaku, R41 berbasis FastAPI, opsi A (1,5 × C, 3 blok), varian port metrik terpisah (3 blok, deskriptif) |
| 2026-10-26 | v0.4 | (1) sinyal laju dilayani (`http_requests_total`, sesudah titik *shedding*; sinyal K1 dan contoh baku *prometheus-adapter*) sebagai konfigurasi dilayani-mati dan dilayani-hidup di 10 blok penuh (R52). (2) RM4 "letak penghitung terhadap *shedding*" dengan H4a dan H4b, satu sisi dengan alasan mekanisme, Holm di dalam RM4 (R29); kalimat dan peluang putusan (23.6, 23.7); rasio jenuh dilayani diukur di *ladder*. (3) konkurensi-hidup (*gauge in-flight*, metrik bawaan Knative KPA, jendela 60 s) di 3 blok penuh lain + 1 *run* pilot, deskriptif (23.5.6 C, R53). (4) syarat S2 diperbarui dan S12 baru (sinyal yang tidak dicakup dan alasannya). (5) judul pilihan 4. (6) cek pemicu lima jalur, kode, dan cek kind (23.8, 23.12). Uji RM1, RM2, b, dan b_H3 tidak berubah; blok λp2 tetap enam konfigurasi v0.3. Akibat: 136 *run* termasuk pilot (94 konfirmatori kampanye), ±52 jam klaster, ±US$39 pemakaian; register 53 entri; BB 4 (semuanya diterima) | permintaan pemilik 2026-10-26: "fokus topik ini *load shedding* × berbagai sinyal penskalaan"; opsi 1 (laju dilayani, RM4) dan opsi 2 (konkurensi, deskriptif) |
| 2026-10-27 | v0.5 | (1) laju-mati-T menjadi konfirmatori di 10 blok penuh dengan **H1c** di keluarga RM1; kalimat cakupan klaim H1 ditetapkan di muka; *threadpool* anyio 40, *handler sync*, dan `scrape_timeout` 10 s masuk register (R54, R55) dan syarat S1; laju-mati-T diuji di *ladder* putaran 1 dan kind. (2) putusan H1: H1b empat tingkat ("terbantah" → H1 tidak didukung); Holm atas {H1, H1c, H2} dengan p_H1 = maks(p_H1a, p_TOST,H1b), galat RM1 ≤ 0,025. (3) δ tetap δ_min(r) sebagai konvensi K2 (DEC), ditulis ±setengah siklus HPA; 2 × δ ≈ satu siklus. (4) RM4 dipersempit: H4a bersyarat rasio jenuh (S13), rasio untuk 0,7 / 0,8 / 0,9 × C dari *ladder*; H4b menjadi deskriptif (dilayani-mati 3 blok). (5) konkurensi dihapus (R53). (6) dependensi *image* dikunci, satu *build* untuk kind dan GKE (R56); *carrier-mock*, kapasitas `sut`, jendela *goodput*, *sync* HPA masuk register (R57–R60). (7) butir minor: R10 dan label DEC lain; R51 0,125 dengan tanda acuan; R21 kepekaan H3 tidak diketahui dan cek 17 diperluas; R16 tinggi untuk H4a; R32 berbasis laju gagal DQ; R46 dan teks *pod* baru; margin λp dan langkah 2,5 × C₁; syarat `STABILIZE_WAIT` ≥ 120 s dan R39; laju selesai didefinisikan; cakupan penghitung diterima; kuota dan batas eksplisit `sut`; dua definisi T_cukup; alasan satu sisi; HL H3 per jenis blok; cek pemicu satu HPA multi-metrik; bacaan deskriptif "efek *shedding* pada HPA CPU" dihapus; catatan lantai H1b. Akibat: 132 *run* termasuk pilot (94 konfirmatori kampanye), ±51 jam klaster, ±US$39 pemakaian; register 59 entri; BB 4 (semuanya diterima) | tinjauan independen atas v0.4 ([23-review-redteam-topik-a-v0.4.md](23-review-redteam-topik-a-v0.4.md), 6,0/10 tanpa kecocokan proposal); keputusan pemilik 2026-10-27: "Perbaiki semua temuan … dengan opsi yang direkomendasikan tinjauan (termasuk hapus konkurensi dan persempit RM4)" |
| 2026-10-27 | v0.5.1 | 23.1.1 baru: lingkup dibekukan pada v0.5 (perubahan yang diizinkan mengikuti Part 19 §19.3.6); tidak ada tinjauan *red team* sebelum gerbang 6; syarat mulai *ladder* S-L1–S-L6; definisi *must-fix* gerbang 6 dan cara menutupnya tanpa skor. Isi desain tidak berubah | keputusan pemilik 2026-10-27 setelah tiga tinjauan berturut-turut berskor 5–6/10: "catat … lingkup dibekukan, tidak ada tinjauan red team lagi sebelum gerbang 6, syarat mulai ladder yang bisa dicentang, dan definisi must-fix gerbang 6" |
| 2026-10-28 | v0.5.2 | (1) Tabel kalimat 23.6: baris RM4 rasio < 1 untuk "berlawanan" dan "tidak dapat diputuskan" (G-1); kalimat "tidak dapat diputuskan" (pasangan di bawah n minimum setelah DQ) untuk H1, H2, H3, dan H4a (G-2). (2) DQ5 memuat jalur metrik CPU-mati: *metrics-server* dan `gke-metrics-agent` di `kube-system` (G-3, 23.10). (3) R03 "`up` = 1" untuk transien B1-hidup dibaca harfiah: `up` minimum = 1 di jendela R59 (G-8; teks tidak berubah). (4) Dikonfirmasi tanpa perubahan teks: fallback aturan laju selesai sebelum penyelesaian pertama (G-9), *carrier-mock* tidak dikunci tetapi satu *build* dipakai di kind dan GKE (G-6), tafsiran implementasi I-1…I-12. (5) S-L1 dan S-L2 tercentang (23.1.1). Konfigurasi, hipotesis, sinyal, uji, dan jumlah *run* tidak berubah | keputusan pemilik 2026-10-28 atas Part 24 §24.9: "Tetap harfiah" (G-8) dan "Terapkan semua rekomendasi: G-3 opsi A, G-1 dan G-2 tambah kalimat, G-6 dan G-9 dipertahankan, semua I-n dikonfirmasi" |
| 2026-10-29 | v0.5.3 | **Deviasi bertanggal: platform *cloud* GKE → Amazon EKS** (23.1.2). (1) R25: EKS 1.35, empat *managed node group* m6a di satu AZ, *node* Ubuntu 24.04, tanpa NAT; region mula-mula us-east-1, lalu pada hari yang sama diganti ke **ap-south-1 (Mumbai)** atas keputusan pemilik ("Ya, ganti ke Mumbai"), karena m6a termurah di sana (c ≈ US$0,504 vs US$0,746). (2) R21 diganti: jalur metrik Resource = *metrics-server* v0.9.0 yang dipasang sendiri (*chart* kind), *add-on* bawaan eksctl dimatikan; "tidak diketahui untuk H3" gugur. (3) R17, R57, R58, R60 dan S9 diperbarui; baris jalur metrik 23.5.4; langkah 0 dan 4 *ladder* (23.8); biaya 23.9 (c ≈ US$0,504 di ap-south-1; *control plane* US$0,10 per jam; usulan klaster per tahap); DQ5 dan kapasitas `sut` (23.10); 23.12 butir 1′–3′; S-L3 dan S-L4; risiko *platform version* (23.13). (4) Perkakas `scripts/k2/aws/` dan uji (Part 24 §24.13). Rumusan masalah, hipotesis, konfigurasi, sinyal, uji, aturan δ dan b, DQ1–DQ9, *image*, dan jumlah *run* tidak berubah; S-L1 dan S-L2 tetap tercentang | keputusan pemilik 2026-10-29: "Ya, pindah ke AWS" (alasan akun dan *billing* di catatan privat pemilik) dan "Ya, ganti ke Mumbai" (region) |
| 2026-10-30 | v0.5.4 | (1) Pilihan implementasi EKS I-13…I-18 dikonfirmasi (Part 24 §24.13.7). I-13 = **P2**: satu klaster untuk semua tahap, *node group* = 0 di antara tahap, karena *image* *node* Ubuntu tetap sama dari *ladder* sampai kampanye dan kredit akun mencukupi; bersyarat BD-11, dengan peralihan ke P1 yang dicatat bertanggal bila syarat gagal. (2) Biaya 23.0 dan 23.9 (±US$79–82), risiko 23.1.2, dan baris *platform version* 23.13 disesuaikan. (3) S-L4: kuota vCPU 32 di ap-south-1 disetujui dan alarm anggaran dipasang (2026-10-29). (4) Cek [BD] yang butuh klaster (BD-1–BD-5, BD-8, BD-9) dijalankan di langkah 0 *ladder* dengan titik henti BD-1 sebelum langkah 1, bukan sebagai cek terpisah di S-L4; S-L4 tinggal BD-7 dan BD-11 (Part 24 §24.13.6). (5) BD-7: `eksctl` 0.231.0 dan AWS CLI 2.38.1 dipasang, diverifikasi, dan dikunci di `aws.env.example`; `create-cluster.sh` menolak versi lain; S-L3 tercentang. (6) BD-11 terjawab (kredit berlaku untuk EKS dan EC2), jadi syarat P2 terpenuhi dan S-L4 tercentang. (7) S-L6 tercentang: langkah, jam, batas 8/12 jam, dan biaya *ladder* disetujui pemilik (Part 24 §24.13.10). (8) Perbaikan sebelum *ladder* (implementasi, tanpa perubahan lingkup): lembar perintah *ladder* EKS (Part 24 §24.13.11); *ladder* dijalankan dari VM *runner* seperti Part 22 (`runner-vm.sh push`/`fetch`, `python3-numpy`); cek K′ di direktori terpisah; cek 17 = `k2_checks.py fresh` dengan satu HPA (`--cpu-percent` tidak ada di kubectl 1.35); cek 6 = `k2_checks.py behavior` (`--dry-run=server`); `scripts/k2/aws/step0-checks.sh` untuk [BD] langkah 0, ditambah BD-12 (izin tarik ECR); teks usang R21, 23.12 butir 2′, dan 23.8 langkah 5 dibetulkan; langkah 2b/4/6 diuji di kind (Part 24 §24.13.12). Isi desain dan jumlah *run* tidak berubah | keputusan pemilik 2026-10-30: "P2, sisanya ya", "Ya, langkah 0", "Ya, pasang", "Ya, berlaku" (BD-11), "Setuju S-L6", dan "Ya, kerjakan" (perbaikan sebelum *ladder*) |
| 2026-10-31 | v0.5.5 | Empat *must-fix* tinjauan pasca-*ladder* diterapkan (23.18). (1) **MF-1:** T_CPU dikalibrasi di setiap *node* `sut` baru lewat cek pemicu (R09, R17, R18; 23.8 butir 5); baris batas rasio CPU dan kalibrasi T_CPU di paket H3 (23.5.4); syarat tafsir RM2 dan HL H3 per sesi (23.5.3, 23.6); keluaran kalibrasi dan plato (23.5.5); +±2 jam klaster (23.9). (2) **MF-2:** baris H1c "didukung (kecil)" dengan kalimat sendiri; catatan lantai "ketiganya runtuh" (23.6). (3) **MF-3:** rasio jenuh terukur = laju selesai per *pod* B1-hidup kampanye per blok penuh / (1,1 × L\*); baris RM4 "kedua sisi 1" (23.4, 23.5.4, 23.6, S13). (4) **MF-4:** gerbang 1 (c) dan (d) dapat ditutup sebelum pilot dengan bukti yang ada (23.1). Kode: `k2_topik_a.py` (`session_t_cpu`, `b1_hidup_plateaus`, `rm4_regime`, kalimat MF-2/MF-3, laporan) dan `k2_checks.py trigger` (`t_cpu_session`); uji 76/76. Hipotesis, konfigurasi, sinyal, uji, aturan δ, dan jumlah *run* tidak berubah | tinjauan independen pasca-*ladder* ([23-review-redteam-topik-a-pasca-ladder.md](23-review-redteam-topik-a-pasca-ladder.md)); keputusan pemilik 2026-10-31: "Terapkan 4 must fix dulu" |
| 2026-10-31 | v0.6 | **Deviasi lingkup bertanggal** (23.19). (1) RM2: H3 berarah → **H3′ kesetaraan** dalam m = satu siklus HPA (R61, baru), dibaca pada interval HL eksak 95% (TOST); tingkat putusan dan kalimat RM2 baru; δ tetap untuk uji berarah dan H1b (23.4, 23.6, R29, R30). (2) Klaim gabungan H2 + H3′ dengan lima cabang di muka ("penyamaan", "berbalik", "CPU tetap", dua tanpa klaim), ditulis sebagai dua temuan berdampingan, bukan uji interaksi (23.0, 23.6). (3) Aturan blok H3′: b′_perlu = 13 pada r = 1,5 (R47, 23.7), kampanye ±89 *run* ±33 jam (23.9). (4) Asal rumusan ditulis terbuka; pertanyaan penguji baru (23.13). Kode `k2_topik_a.py` (`h3_margin_value`, `h3_equivalence`, `combined_claim`, `b_rule_equiv`, laporan) dan uji 77/77. H4a′ tidak diambil; konfigurasi, sinyal, keluaran primer, uji RM1 dan RM4 tidak berubah | keputusan pemilik 2026-10-31: "Terapkan ke Part 23" (H3′ dan klaim gabungan, rekomendasi tinjauan pasca-*ladder* §10 sesudah koreksi atas H1d dan H4a′) |
| 2026-11-01 | v0.6.1 | Penamaan, tanpa perubahan isi uji (23.20). (1) **H1c → H5** dan kontras **S1c → S5**, karena H1c adalah hipotesis tersendiri (penjelasan saingan dengan uji dan putusan sendiri), bukan bagian H1; H1 = H1a ∧ H1b tetap satu hipotesis. Diganti di 23.0–23.14; riwayat 23.15–23.19 tetap memakai nama lama. (2) Rujukan "H3" yang masih berarah di bagian desain diganti H3′ (definisi *must-fix* 23.1.1, RM2, peran konfigurasi, 23.5.3–23.5.4, register, risiko). "Tingkat putusan uji arah" tidak lagi memuat H3′. Kode: kunci `H5`, `S5`, `sentence_H1_H5`; uji 77/77 | pemilik 2026-11-01: "pisahkan hipotesis yang perlu dipisahkan dan cek lagi" |
| 2026-11-01 | v0.6.1 (catatan gerbang) | Tanpa perubahan desain (23.1.1 butir 1: pengisian angka dan koreksi fakta). (1) Gerbang 1 lolos sesudah pemeriksaan ganda (23.1; Part 24 §24.19.2). (2) Angka *ladder* 10-31 di 23.11.1; R05, R16, R21, R24, R27 (δ ±⅓ siklus pada r = 1,5, SR-17), R60 dilengkapi angka EKS; R17, R30, R43 dicek ulang di sumber; catatan register kube-proxy/VPC CNI terjawab. (3) Status kepala dokumen dan baris jam 23.0 diperbarui. (4) Cek gerbang 3 tanpa klaster, perbaikan perkakas E1/E10/E11/E15, dan peringatan laporan untuk `calibration.json` lama (Part 24 §24.19.1); uji 79/79. (5) Keputusan pemilik: gerbang 3 ditutup; b_max ≥ 13 (R47, b_H3′ = 13); saran tinjauan diterapkan menurut rekomendasi (SR-1 di R03 dan 23.9, SR-10 di R47 sekarang; sisanya sebelum gerbang 5, 23.18); gerbang 2 lolos; S-L5 dilewati untuk pilot (deviasi bertanggal) | pemilik 2026-11-01: "gerbang 1 dan 2 DOUBLE CHECK LAGI … cek gerbang 3 tanpa klaster dan pengisian register sekarang"; lalu "Tutup sekarang", "b_max ≥ 13", "Terapkan rekomendasi", "Lewati lagi, deviasi" |
| 2026-11-01 | v0.6.2 | Sesudah pilot P1 (Part 24 §24.21–§24.22), keputusan pemilik: (1) F-P1, *job* cAdvisor `honor_timestamps: false` (R20; verifikasi kind §24.22.5; uji `test_cadvisor_scrape_ignores_the_kubelet_timestamps`); (2) b_H3′ = 19 dari batas atas 80% SD pilot (Browne 1995; Kieser & Wassmer 1996), b_max ≥ 19, BB SD SR-10 ditutup (R47); (3) m = 0,0290 dari pilot (R61); (4) R09: angka *ladder* 10-31 tetap, cek R09 + margin SR-1 di awal setiap sesi dengan aturan henti; (5) kampanye 101 *run*, ±40 jam (23.9). Gerbang 3 dibuka lagi, lalu lolos lagi sesudah cek kind dengan *values* baru (Part 24 §24.22.6) | pemilik 2026-11-01: "Terapkan + cek kind", "Batas atas 80%: b = 19", "Tetap + cek per sesi", lalu "Ya, tutup" |
| 2026-11-01 | v0.7 | **Pembekuan (gerbang 5).** Saran tinjauan terjadwal diterapkan (23.21: SR-3, 5, 7, 9, 11, 13, 15, 17, 18, 19; SR-20 gugur); S14 dan S15; kode SR-9/SR-18 dan kalimat H1 (uji 82/82); gerbang 4 lolos; gerbang 6 dan S-L5 dilewati (D16, D17) | pemilik 2026-11-01: "Lakukan gerbang 5 dan gerbang 4. Skip gerbang 6, dan S-L5." |

## 23.16 Tindak lanjut tinjauan independen atas v0.1 (2026-10-26)

Opsi yang dipakai adalah opsi yang direkomendasikan tinjauan. "Ditutup di teks" berarti aturannya sudah tertulis di v0.2;
implementasinya ada di 23.12 dan diverifikasi di kind (gerbang 3). Status di tabel ini adalah status saat v0.2; status
sesudah tinjauan v0.4 ada di 23.17.

| Temuan | Ringkas | Tindakan v0.2 | Status |
|---|---|---|---|
| K-1 | syarat R03 dan kriteria K gagal pada data K1 | kriteria "tidak runtuh" berbasis plato ½ × P (R45); R03 dan R11 baru; definisi *ladder* di 23.8 | ditutup di teks; kode di 23.12 butir 4 (`calibrate`, `transient_rows`) |
| K-2 | *shedding* juga mengubah makna penghitung | opsi (a): penghitung diterima `http_requests_received_total` di kedua kondisi (R15); H1 "prasyarat sinyal laju yang dihitung aplikasi"; gerbang 1 (b) dapat diuji | ditutup di teks; perancu berpindah ke *endpoint* metrik (tinjauan v0.4 K-1, 23.17) |
| M-1 | B1-hidup 0,888, bukan ±0,60 | 23.2, 23.7, R34 dikoreksi; komposisi dan Hukum Little ditulis | ditutup |
| M-2 | tiga hipotesis dapat ditebak | H1b dan H2 terbuka berkat K-2 (a); H2 dibaca terhadap δ; H1a disebut formalisasi (23.4, 23.13) | ditutup |
| M-3 | H3 paket jalur + sinyal | opsi (a): CPU-hidup = H2p; CPU-mati tetap Resource (23.5.1, R17, R46) | ditutup di teks |
| M-4 | δ = 0,05 berdasar keliru | opsi (b): δ = δ_min(r) aturan K2 (R27); tanpa klaim setara untuk H3; tingkat H3 seperti K2; b_H3 dari daya (R47) | angka ditutup; dasar dibetulkan di v0.5 (23.17 M-2) |
| M-5 | parameter mekanisme mati tidak terdaftar | R39–R44; kovariat umur *pod* dan transisi Ready; gerbang 1 (c) dan (e) | ditutup di teks; nilai dicek di gerbang 1 |
| M-6 | definisi buta tidak mengukur HPA | status tiga komponen per *run* (23.5.5, R37); definisi *ladder* dipisah (23.8) | ditutup di teks; kode di 23.12 butir 4 |
| M-7 | judul dan hipotesis bergantung pada pembimbing | pemetaan 23.3.4; judul pilihan 3 dengan "Efisiensi *Resource*"; persetujuan prinsip sebelum *ladder* (23.1, 23.12 butir 7) | **terbuka**: menunggu pembimbing |
| m-1 | keluarga Holm tanpa alasan; H3 terkunci | dua keluarga per rumusan masalah dengan alasan (R29) | ditutup; galat RM1 dibetulkan di v0.5 |
| m-2 | kalimat "kecil" | tabel kalimat RM1/RM2 terpisah; "mengungguli" hanya untuk bermakna | ditutup |
| m-3 | kepekaan SD H3 | kolom SD 0,031 dan 0,037 di 23.7 | ditutup |
| m-4 | R21 tidak eksplisit | "performance" dengan syarat dan verifikasi | ditutup di teks; verifikasi di gerbang 1 |
| m-5 | cek 17 tidak terdefinisi | 23.8 butir 4 | ditutup |
| m-6 | risiko DQ7 pada CPU-mati | aturan kapasitas `sut` di 23.10; replika maks di pilot | ditutup; diperluas di v0.5 (R58) |
| m-7 | asal 2,1 × C *ad hoc* | disebut di R03 | ditutup |
| m-8 | pernyataan galat | 23.6 | ditutup; isi RM1 dibetulkan di v0.5 |
| m-9 | biaya hanya pemakaian | 23.0 dan 23.9 memuat biaya tetap | ditutup |
| m-10 | fungsi pilot | 23.9 dan R33 | ditutup |
| BB lain | R08, R09, R32, R33, R04 | R08 sampel gabungan; R09 ukur ulang singkat; R32 turunan; R04 dan R33 diterima dengan cek kepekaan | R32 diberi dasar terukur di v0.5 |
| L6 | `create-cluster.sh` masih tanpa *channel* | 23.12 butir 1 (juga untuk K2) | **terbuka**: implementasi (untuk K2); topik A sejak v0.5.3 di EKS, tidak berlaku (23.1.2) |

v0.3 dan v0.4 bukan tindak lanjut temuan tinjauan. Keduanya menambah perluasan atas permintaan pemilik: syarat berlaku dan
perluasan deskriptif (v0.3); laju selesai dengan RM4 dan konkurensi (v0.4).

## 23.17 Tindak lanjut tinjauan independen atas v0.4 (2026-10-27)

Opsi yang dipakai adalah opsi yang direkomendasikan tinjauan
([23-review-redteam-topik-a-v0.4.md](23-review-redteam-topik-a-v0.4.md)), sesuai keputusan pemilik 2026-10-27. "Ditutup di
teks" berarti aturannya sudah tertulis; implementasinya ada di 23.12 dan diverifikasi di kind (gerbang 3).

| Temuan | Ringkas | Tindakan v0.5 | Status |
|---|---|---|---|
| K-1 | penjelasan saingan *endpoint* metrik hanya deskriptif | (a) laju-mati-T di 10 blok penuh dengan H1c di keluarga RM1 (pilihan 1), kalimat cakupan klaim di muka (23.6); (b) R54 (*threadpool* 40, *handler sync*), R55 (`scrape_timeout`), S1; (c) laju-mati-T di *ladder* putaran 1 (1,5 dan 2,1 × C) dan di kind; kalimat "bila jauh lebih baik" dihapus | ditutup di teks; kode dan kind di 23.12 butir 4–5 |
| M-1 | putusan H1 dan galat RM1 | (i) H1b empat tingkat ("terbantah" → H1 tidak didukung; "tidak dapat disimpulkan" → H1 tidak dapat disimpulkan); (ii) Holm atas {H1, H1c, H2} dengan p_H1 = maks(p_H1a, p_TOST,H1b), galat RM1 ≤ 0,025; harga P(setara) dihitung (23.7) | ditutup |
| M-2 | dasar δ "satu siklus" tidak berlaku | opsi (a): δ_min(r) dipertahankan sebagai konvensi K2 (DEC); kalimat "≥ δ, ±setengah siklus HPA"; 2 × δ ≈ satu siklus; kepekaan b_perlu (8 pada δ satu siklus) ditulis | ditutup |
| M-3 | H4a aritmetika ambang; RM4 terlalu umum; H4b rangkap | (a) H4a bersyarat rasio jenuh, ditulis sebelum rasio diukur; S13; (b) rasio untuk 0,7 / 0,8 / 0,9 × C dari *ladder* (pratinjau K1 di 23.4); (c) H4b menjadi deskriptif (dilayani-mati 3 blok) | ditutup |
| M-4 | dependensi, *carrier-mock*, `sut`, jendela tak tercatat | R56 (kunci dependensi, satu *build*), R57–R60; mode *dataplane* dicatat di gerbang 1 | ditutup di teks; *build* di 23.12 butir 4 |
| M-5 | beban konsep; konkurensi berinformasi rendah | konkurensi dihapus (−4 *run*, −R53, −I\* di cek pemicu); RM4 dipersempit (M-3); cerita dipusatkan pada RM1 + RM2 + H1c | ditutup |
| m-1 | R10 tidak menopang akibatnya | label DEC kontinuitas K1; akibat untuk RM3 dan δ ditulis; cek K′ deskriptif di *ladder* (butir 2b) | ditutup |
| m-2 | angka R51 dan tanda acuan | 0,125; tanda acuan A dan B ditulis (23.5.6) | ditutup |
| m-3 | kepekaan R21 untuk H3 | "tidak diketahui"; cek 17 mencatat irama `status.currentMetrics` metrik Pods dan *event* `HpaProfilePerformance` | ditutup di teks |
| m-4 | kepekaan R16 untuk H4a | "tinggi untuk H4a"; rasio jenuh tiga ambang | ditutup |
| m-5 | R32 melingkar | dasar laju gagal DQ terukur (kind 1/21, K1 0/180), P(> 3 pasangan hilang) ≈ 10⁻⁷ [H] | ditutup (B-rumus) |
| m-6 | R46 "meniru Resource" | teks R46 dan 23.5.4 dibetulkan; angka visibilitas *pod* baru lengkap | ditutup |
| m-7 | λp di tepi atas jendela | langkah 2,5 × C₁ di putaran 2; margin λ_runtuh_hidup ≥ 1,25 × λp (faktor 0,8 K2; tinjauan menyarankan 1,2, dipakai konvensi bernama yang sedikit lebih ketat) | ditutup |
| m-8 | yang melindungi *pod* pertama adalah R39 | teks 23.5.4 dibetulkan; `STABILIZE_WAIT` ≥ 120 s dan R39 dipra-registrasi (23.5.2, S7); mekanisme *pod* baru di gerbang 1 (c) | ditutup |
| m-9 | laju dilayani = penyelesaian | didefinisikan "laju selesai" (termasuk *timeout* klien dan 5xx) (23.5.1, R52) | ditutup |
| m-10 | cakupan penghitung diterima | "semua *path* kecuali yang dikecualikan"; uji unit (R15, 23.12) | ditutup |
| m-11 | CPU-mati berlebih, kuota | cek kuota sebelum *ladder*; aturan naik ukuran atau batas eksplisit ditulis di muka (23.10, R58) | ditutup di teks; kuota di 23.12 butir 3 |
| m-12 | T_cukup melebih-lebihkan | dua definisi, keduanya dilaporkan (23.5.5, R36) | ditutup |
| m-13 | alasan satu sisi H4 | "prediksi berarah yang dipra-registrasi" (23.4) | ditutup |
| m-14 | label R03, R05, R08 | DEC kontinuitas K1 / DEC K2, berbasis lewat kepekaan | ditutup |
| m-15 | blok H3 bercampur | HL H3 per jenis blok sebagai kepekaan pra-registrasi (23.5.3) | ditutup |
| m-16 | beberapa HPA di cek pemicu | satu HPA multi-metrik min = maks = 1, dicek di kind; cadangan berurutan (23.8, R18) | ditutup di teks; [BD] dicek di kind |
| §2.2–2.3, §8.2 | pemicu setara hanya tunak; bacaan deskriptif CPU lintas kondisi; lantai H1b | ditulis di 23.4 dan 23.5.4; bacaan "efek *shedding* pada HPA CPU" dihapus; catatan lantai di 23.6 | ditutup |
| M-7 (v0.1) | pembimbing | tidak berubah | **terbuka** |
| L6 (v0.1) | `create-cluster.sh` | tidak berubah | **terbuka**: implementasi (untuk K2); topik A sejak v0.5.3 di EKS, tidak berlaku (23.1.2) |

## 23.18 Tindak lanjut tinjauan independen pasca-*ladder* (2026-10-31)

Tinjauan: [23-review-redteam-topik-a-pasca-ladder.md](23-review-redteam-topik-a-pasca-ladder.md). Tinjauan ini adalah
pengecualian bertanggal atas 23.1.1 butir 2 (Part 24 §24.16.8 D11). **Keputusan pemilik 2026-10-31:** "Terapkan 4 must
fix dulu".
- Opsi yang dipakai adalah opsi yang direkomendasikan tinjauan.
- Perubahan aturan sebelum gerbang 5 dicatat sebagai deviasi bertanggal (23.1.1 butir 1).
- Hipotesis, konfigurasi, sinyal, uji, dan aturan δ tidak berubah.

| Temuan | Ringkas | Tindakan v0.5.5 | Status |
|---|---|---|---|
| MF-1 (SR-8) | pada r = 1,5, selisih H3 tinggal evaluasi pemicu pertama. Di transien 10-31 H2p 0,330 vs ambang 0,334; kurva *ladder* (304m) dan cek pemicu (±288m) berbeda ±5%; T_CPU bergeser 31% antarklaster; batas rasio CPU bergantung *host* dan tidak tertulis di paket H3 | opsi (a), kalibrasi per *node*: cek pemicu di setiap *node* `sut` baru, T_CPU sesi = CPU H2p / 1,1 (R09, R17, R18; 23.8 butir 5); baris paket 23.5.4; syarat tafsir RM2; HL H3 per sesi; keluaran 23.5.5. Kode: `session_t_cpu`, `b1_hidup_plateaus`, `calibration_note`, `trigger_tolerances`, `k2_checks.py trigger` | ditutup di teks dan kode; dijalankan pertama kali di pilot |
| MF-2 (SR-4) | di lantai, H1c "didukung (kecil)" dipetakan ke kalimat "buta karena *endpoint*" | baris "didukung (kecil)" dengan kalimat sendiri; kalimat *endpoint* hanya untuk "bermakna"; catatan lantai "ketiganya runtuh" (23.6). Kode: `SENT_RM1_H1`, `rm1_sentence`, `rm1_family` | ditutup |
| MF-3 (SR-12) | "rasio jenuh terukur" yang memilih baris RM4 tidak terdefinisi; angka *ladder* di kedua sisi 1 (0,997 dan 1,056) | rasio dari B1-hidup kampanye per blok penuh; baris "< 1" hanya bila semua blok < 1; baris baru "kedua sisi 1" (23.4, 23.5.4, 23.6, S13). Kode: `rm4_regime`, `rm4_sentence`, `SENT_RM4["campuran"]`; angka *ladder* hanya cadangan sementara yang ditandai | ditutup |
| MF-4 (SR-6) | gerbang 1 (c) dan (d) tertulis "butuh pilot", padahal protokol meminta gerbang 1–3 lolos sebelum pilot | (c) dan (d) dapat ditutup dengan bukti yang ada (dok HPA, `replica_calculator.go`, kind `kinda-b02f-p6`; transien EKS, kind, K1); pilot memperhalus angka (23.1; Part 24 §24.17) | ditutup di teks; **centang gerbang 1 tetap keputusan pemilik** bersama butir lain |
| SR-1, SR-3, SR-5, SR-7, SR-9–SR-11, SR-13, SR-15–SR-20 | perbaikan murah dan batasan BAB 5 | **diputuskan pemilik 2026-11-01** ("Terapkan rekomendasi"; Part 24 §24.19.4). Sebelum pilot: SR-1 (R03, 23.9) dan SR-10 (R47) **diterapkan 2026-11-01**. Sebelum gerbang 5 (teks dan analisis, tanpa biaya): SR-3, SR-5, SR-7, SR-9, SR-11, SR-13, SR-15, SR-17 (kalimat 23.6; angka R27 sudah), SR-19; SR-18 hanya kovariat CPU per permintaan pada λ0 (tanpa mengubah ekspor). SR-20: bahan S-L5. SR-16 tertutup oleh v0.6 | SR-1, SR-10: diterapkan; lainnya: **dijadwalkan sebelum gerbang 5** |
| SR-14, §10 (H3′, H4a′, "penyamaan sinyal") | opsi yang mengubah lingkup | **v0.6 (2026-10-31):** H3′ dan klaim gabungan diterapkan (23.19); H4a′ dan SR-14 tidak diambil | H3′: diterapkan, S-L5 terbuka |

**Uji dan pemeriksaan (2026-10-31):**
- `scripts/k2/tests/run_tests.py`: **76/76** (73 lama + 3 baru: `test_mf1_session_t_cpu_and_headrooms`,
  `test_mf2_h1c_small_effect_has_its_own_sentence`, `test_mf3_rm4_row_from_the_campaign_blocks`).
- Satu asersi lama diubah: catatan lantai menjadi "ketiganya runtuh" pada skenario yang ketiganya di lantai.
- Asersi baru ditambahkan di tiga uji lama: keluaran per *run*, laporan ujung ke ujung (sumber rasio RM4, baris
  kalibrasi), dan skenario *endpoint* terpisah (catatan lantai "keduanya runtuh").
- `trigger_tolerances` pada data *ladder* 10-31 memberi `t_cpu_session` = **288m** (H2p 1,0405; galat baku relatif 2,1%),
  sama dengan hitungan tinjauan. Pemeriksaan ini hanya membaca; data *ladder* tidak diubah.

## 23.19 Deviasi lingkup bertanggal 2026-10-31: H3 → H3′ dan klaim gabungan

**Keputusan pemilik 2026-10-31:** "Terapkan ke Part 23", untuk H3′ dan klaim gabungan "penyamaan sinyal". Keduanya
direkomendasikan tinjauan pasca-*ladder* §10, setelah koreksi yang mencabut H1d (§11) dan H4a′ karena hasilnya sudah dapat
ditebak dari aritmetika. Ini perubahan di luar izin 23.1.1 butir 1 (hipotesis berubah), jadi dicatat sebagai deviasi
bertanggal sebelum pilot dan gerbang 5. Persetujuan pembimbing (S-L5) masih terbuka; rumusan ini termasuk bahan S-L5.

**Mengapa diganti (alasan terbuka, untuk BAB 3):**
1. **R04 menurunkan λp ke 1,5 × C.** Pada *ladder* 10-31 margin *shedding* gagal pada 2,1 dan 1,8 × C, jadi N_perlu = 2.
   Laju dan CPU sama-sama hanya perlu satu keputusan 1 → 2 *pod*, dan selisih berarah paling banyak satu evaluasi aturan
   (15 s) [F/H, tinjauan §2.1–§2.2].
2. **Di transien B1-hidup 10-31, CPU H2p 0,330 vs ambang 0,334** pada evaluasi saat laju sudah lewat. Tanda H3 berarah
   karena itu ditentukan kalibrasi T_CPU dan *host*. Peluang "laju unggul (bermakna)" pada b = 36 berkisar 0,1–0,9
   (tinjauan §2.6).
3. **RM2 sudah netral sejak v0.5** ("apakah jenis metrik **masih** memengaruhi …"). Uji kesetaraan menjawab RM2 apa adanya.
   Arah "laju unggul" berasal dari K1, yang berbeda dalam jalur CPU (AKS ±61 s), target CPU (50%), dan N_perlu (3).
4. **Hasilnya tetap terbuka.** Data *ladder* tidak memuat kontras CPU-hidup vs laju-hidup. Bila efeknya sebesar K1 (0,063 ≈
   1,9 siklus), H3′ berakhir "laju unggul secara praktis". Bila efeknya satu siklus, peluang salah menyimpulkan "setara"
   0,02–0,03.

**Yang berubah:**

| Butir | Sampai v0.5.5 | v0.6 |
|---|---|---|
| Hipotesis RM2 | H3: S3 > 0 (laju lebih baik), Wilcoxon satu sisi | **H3′: \|S3\| < m** (setara secara praktis), interval HL eksak 95% (TOST) |
| Batas penting | δ = δ_min(r) (0,0119 pada r = 1,5 ≈ ⅓ siklus) | **m = satu siklus HPA** (R61; sementara 0,0338). δ tetap untuk uji berarah dan H1b |
| Tingkat putusan | 5 tingkat berarah | setara / laju unggul secara praktis / CPU unggul secara praktis / tidak dapat disimpulkan / tidak dapat diputuskan |
| Klaim gabungan | "urutan sinyal berbalik" bila H2 dan H3 bermakna | lima cabang ditulis di muka; "berbalik" tetap salah satu cabang; ditulis sebagai dua temuan berdampingan |
| Blok H3 | b_perlu 36 pada r = 1,5 | **b′_perlu 13** pada r = 1,5 |
| Kampanye | (115 *run* pada r = 2,1; 135 dengan b = 36) | ±89 *run*, ±33 jam klaster |

**Yang tidak berubah:** RM1 (H1a, H1b, H1c, H2), RM4 (H4a dengan MF-3), konfigurasi, sinyal, keluaran primer, aturan δ,
DQ, MF-1–MF-4, dan perluasan deskriptif.

**Riwayat kalimat H3 berarah (v0.5.2–v0.5.5):**

| H3 | Kalimat simpulan |
|---|---|
| laju unggul (bermakna) | Dengan *shedding*, sinyal laju mengungguli CPU pada jalur dan titik pemicu tunak yang sama (selisih ≥ δ, ±setengah siklus HPA). |
| laju unggul (kecil) | Dengan *shedding*, laju lebih baik secara statistik, tetapi selisihnya < δ; tidak disebut "mengungguli". |
| CPU unggul | Dengan *shedding*, CPU lebih baik daripada laju pada jalur dan titik pemicu tunak yang sama. |
| keunggulan laju ≥ δ tersingkir | Dengan *shedding*, keunggulan laju sebesar δ tidak terjadi pada rancangan ini. |
| tidak dapat disimpulkan | Tidak dapat disimpulkan; efek terkecil yang terdeteksi dilaporkan. |

**Kode dan uji (2026-10-31):**
- `k2_topik_a.py`:
  - `h3_margin_value` (m dibekukan dari `k2-config` `h3_margin`, atau sementara dari B1-hidup dengan label);
  - `h3_equivalence` (tingkat putusan H3′, TOST);
  - `combined_claim` (lima cabang);
  - `b_rule_equiv` (b′_perlu);
  - laporan (baris RM2 dengan m, ½ m, 2 m; margin dan sumbernya; kalimat klaim gabungan).
- `calibrate` menulis b′_perlu sebagai `b_perlu`, dan b H3 berarah sebagai `b_perlu_H3_berarah` (riwayat).
- Pada data *ladder* 10-31 (baca saja) hasilnya m sementara 0,0338, b′_perlu 13, daya 0,71 pada b = 10.
- `run_tests.py` **77/77** (76 + `test_h3_equivalence_levels_and_combined_claim`). Tiga asersi lama diubah ke label H3′.

**Masih terbuka:** S-L5 (pembimbing); nilai m dari pilot; SR-10 (b dari varians pilot); SR-17 (frasa "±setengah siklus"
pada kalimat H2 dan R27, sekarang ⅓ siklus pada r = 1,5); saran tinjauan lain.

## 23.20 Penamaan hipotesis 2026-11-01: H1c → H5

**Keputusan pemilik 2026-11-01:** "pisahkan hipotesis yang perlu dipisahkan dan cek lagi". Ini perubahan nama, bukan
perubahan uji.

**Hasil pemeriksaan struktur:**

| Hipotesis | Perlu dipisah? | Alasan |
|---|---|---|
| H1 = H1a ∧ H1b | **tidak** | klaim "*shedding* adalah prasyarat" butuh kedua sisi: laju berguna dengan *shedding* (H1a) **dan** tidak berguna tanpa *shedding* (H1b). Satu sisi saja tidak mendukung klaim. Uji *intersection–union* p_H1 = maks(p_H1a, p_TOST,H1b) tidak menambah galat dan memakai satu langkah Holm (Berger 1982). Bila dipisah, keduanya memakan dua langkah Holm, padahal klaimnya tetap butuh keduanya |
| H1c | **ya → H5** | menguji penjelasan saingan (letak *endpoint* metrik), dengan kontras (S5 = laju-mati − laju-mati-T), uji, tingkat putusan, dan langkah Holm sendiri. Nama "H1c" membuatnya tampak bagian H1 |
| H2, H3′ | tidak | masing-masing satu kontras dan satu putusan |
| H4a / H4b | tidak | H4a satu-satunya uji RM4; H4b bacaan deskriptif |
| Klaim gabungan | tidak berlaku | bukan hipotesis, tetapi bacaan bersama H2 dan H3′ |

**Mengapa nomor H5, bukan menomori ulang:** H2, H3′, dan H4a sudah dirujuk di Part 24, tinjauan, kode, dan catatan
keputusan. Menomori ulang semuanya membuat riwayat sulit dilacak. H5 tetap anggota keluarga RM1 = Holm atas {H1, H5, H2}.
Di naskah (BAB 1 dan 3), hipotesis dapat disajikan per rumusan masalah dengan nama ini.

**Pemeriksaan ulang yang sekaligus dikerjakan:** rujukan "H3" berarah di bagian desain yang berlaku diganti H3′, yaitu di:
- definisi *must-fix* 23.1.1;
- RM2;
- peran konfigurasi CPU-hidup dan laju-hidup;
- 23.5.3 dan 23.5.4;
- register (R08, R09, R16–R18, R20, R21, R38, R46);
- risiko 23.13.

Daftar "tingkat putusan uji arah" (23.6) tidak lagi memuat H3′, karena H3′ memakai kesetaraan. Yang sengaja tidak diganti:
- nama sinyal K1 "H3/K1";
- nama jenis blok "blok H3";
- riwayat (aturan b dan tabel peluang H3 berarah di 23.7, 23.15–23.19).

**Kode:** `k2_topik_a.py` memakai kunci `H5`, `S5`, dan `sentence_H1_H5`, dan laporan menulis "H5". Uji `run_tests.py`
77/77. Pengurutan Holm untuk p yang persis sama kini menempatkan H2 sebelum H5 (urutan nama); ini hanya berpengaruh bila p
kedua uji identik.

## 23.21 Penerapan saran tinjauan dan pembekuan (gerbang 5, 2026-11-01)

**Keputusan pemilik:**
- 2026-11-01 sebelum pilot: "Terapkan rekomendasi", dengan jadwal "sebelum gerbang 5" (Part 24 §24.19.4);
- 2026-11-01 sesudah pilot: "Lakukan gerbang 5 dan gerbang 4. Skip gerbang 6, dan S-L5."

Butir di bawah berlaku sebagai bagian 23.4–23.7 yang dibekukan. Bila ada beda dengan teks lama, bagian ini yang berlaku.

| Saran | Isi yang berlaku | Letak |
|---|---|---|
| SR-3 | syarat S14 (laju penerimaan saat kewalahan < 1,1 × L\*); anak kalimat H1 "pada ambang di atas laju penerimaan aplikasi saat kewalahan"; baris paket H1b/H5: batas atas penghitung diterima tanpa *shedding* = laju penerimaan saat kewalahan, karena penghitung berada sesudah antrean *accept* | 23.13.1, 23.6 (kalimat dan kode `SENT_RM1_H1`) |
| SR-5 | prediksi H5 "tidak terbukti", ditulis bertanggal sebelum pembekuan | 23.4 |
| SR-7 | besar efek H2 tidak diambil dari K1: proksi S2 = 0,60 K1 memakai target 50% *request* (batas rasio ±4), sedangkan di sini batas rasio CPU ±1,4–2,1 per sesi. Mekanisme *pod* pertama yang runtuh dan tidak pulih selama kedatangannya > ±26 req/s dilaporkan lewat T_cukup-sehat dan laju selesai per *pod*. Pilot: S2 = 0,859 / 0,832, dengan CPU-mati memicu awal karena F-P1 sebelum perbaikan (Part 24 §24.21.4) | 23.4, 23.5.5 |
| SR-9 | keluaran mekanisme H3′: Δ_pemicu per blok (CPU-hidup − laju-hidup, waktu pertama > 1,1 × target) dan Δ_eval (jumlah evaluasi antara laju diterima dan H2p melewati 1,1 × target pada B1-hidup), median dan porsi Δ_eval ≥ 1; deskriptif, bersama putusan RM2 | 23.5.5; kode `run_outcomes` (`t_received_over_1_1_s`, `t_h2p_over_1_1_s`, `delta_eval_s`, `delta_eval_n`), `h3_mechanism` |
| SR-11 | syarat S15 (N_perlu = 2); kalimat H3′ "pada beban satu langkah penskalaan" (sudah ada sejak v0.6) | 23.13.1, 23.6 |
| SR-13 | prediksi H4a, bertanggal: bila rasio jenuh kampanye ≥ 1 (pilot: 1,11), laju selesai melewati ambang ±10–20 s setelah laju diterima (pilot: dilayani-hidup pertama > 1,1 × L\* pada +66 s, laju-hidup +50–57 s), dan S4a kecil positif (pilot 0,021 / 0,027); bila < 1, laju selesai tidak memicu dan S4a ≈ fraksi buruk B1-hidup. Keluaran mekanisme: waktu pertama > 1,1 × target dilayani-hidup, replika maksimum, porsi *run* yang menskalakan sebelum +120 s | 23.4, 23.5.5 |
| SR-15 | H4b tetap deskriptif; prediksi dilayani-mati ≈ B1-mati (pilot 0,990), sebagai replikasi kebutaan laju selesai pilot K1 di EKS | 23.5.6 B |
| SR-17 | δ = 0,0119 pada r = 1,5 ≈ ⅓ siklus; 2 × δ ≈ 0,8 siklus | 23.0, 23.6, 23.13, R27 |
| SR-18 | kovariat per *run* CPU per permintaan pada λ0 (k6 t 60–120 s), `cpu_per_request_lambda0_ms`; pilot 5,3–6,4 ms. Tanpa aturan eksklusi, dan tanpa ekspor CPU *user*/*system* | 23.5.5; kode `run_outcomes` |
| SR-19 | K = 50 dibekukan; K tersirat ⌈C_SLO × 1 s⌉ dilaporkan per sesi dari cek R09; BAB 5: K = 50 > K tersirat 45 di klaster 10-31 | R10, R11, R09 |
| SR-20 | gugur: S-L5 dilewati (Part 24 D17) | — |

**Juga berlaku sejak v0.6.2:** F-P1 `honor_timestamps: false` (R20); b_H3′ = 19 (R47); m = 0,0290 (R61); cek R09 + SR-1 per sesi
dengan aturan henti (R09).

**Pembekuan (gerbang 5):**
- 23.4–23.7 dibekukan bersama register 23.11 dan bagian ini (v0.7).
- Commit dan *tag* `topik-a-prereg-v0.7`.
- Perubahan sesudahnya ditulis sebagai eksploratori atau deviasi bertanggal.

**Gerbang yang dilewati** (deviasi bertanggal, Part 24 §24.23):
- gerbang 6 (*red team* atas rencana beku bersama pembimbing);
- S-L5 (persetujuan prinsip pembimbing).
