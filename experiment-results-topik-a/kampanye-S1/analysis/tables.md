# Draf tabel BAB 4 topik A — KAMPANYE TOPIK A sesi S1 (Part 23 v0.7, tag topik-a-prereg-v0.7) - DATA TESIS

> KAMPANYE TOPIK A sesi S1 (Part 23 v0.7, tag topik-a-prereg-v0.7) - DATA TESIS. Dibuat oleh `scripts/k2/k2_topik_a.py` (Part 23 v0.5.1); angka hanya menguji bahwa *pipeline* benar.
> r = 1.5; δ = δ_min(r) = 0.0119; SLO 1000 ms; jendela beban k6 t [120, 540) s; uji Wilcoxon *signed-rank* eksak satu sisi, α = 0,025.

## Tabel A.1 Inventaris *run* dan mutu data

| Jenis blok | Konfigurasi | *Run* | Lolos DQ | Ulang | DQ gagal |
|---|---|---|---|---|---|
| full | B1-mati | 10 | 10 | 0 | — |
| full | CPU-mati | 10 | 10 | 0 | — |
| full | laju-mati | 10 | 10 | 0 | — |
| full | laju-mati-T | 10 | 10 | 0 | — |
| full | B1-hidup | 10 | 10 | 0 | — |
| full | CPU-hidup | 10 | 10 | 0 | — |
| full | laju-hidup | 10 | 10 | 0 | — |
| full | dilayani-hidup | 10 | 10 | 0 | — |
| full | dilayani-mati | 3 | 3 | 0 | — |
| h3 | CPU-hidup | 9 | 9 | 0 | — |
| h3 | laju-hidup | 9 | 9 | 0 | — |

## Tabel A.2 Fraksi permintaan buruk per konfigurasi (median [min, maks] atas blok)

| Jenis blok | B1-mati | CPU-mati | laju-mati | laju-mati-T | B1-hidup | CPU-hidup | laju-hidup | dilayani-hidup | dilayani-mati |
|---|---|---|---|---|---|---|---|---|---|
| full | 0.9898 [0.9892, 0.9905] (n=10) | 0.1594 [0.1462, 0.3428] (n=10) | 0.9897 [0.9889, 0.9902] (n=10) | 0.9896 [0.9893, 0.9901] (n=10) | 0.8247 [0.8006, 0.8383] (n=10) | 0.1556 [0.1211, 0.1720] (n=10) | 0.1149 [0.0919, 0.1297] (n=10) | 0.1430 [0.1187, 0.1801] (n=10) | 0.9898 [0.9895, 0.9898] (n=3) |
| h3 | — | — | — | — | — | 0.1455 [0.1150, 0.1507] (n=9) | 0.1033 [0.0945, 0.1337] (n=9) | — | — |
| lp2 | — | — | — | — | — | — | — | — | — |

## Tabel 23.6 Putusan uji konfirmatori (aturan 23.6)

| Keluarga | Hipotesis | Kontras | n | p satu sisi | α langkah Holm | Holm menolak | Estimasi HL | Interval (1 − 2α) | Tingkat pada δ | ½ × δ | 2 × δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RM1 | H1a | S1a = B1-hidup − laju-hidup | 10 | 0.0010 | 0.0083 | True | 0.7103 | [0.6924, 0.7282] | didukung (bermakna) | didukung (bermakna) | didukung (bermakna) |
| RM1 | H5 | S5 = laju-mati − laju-mati-T | 10 | 0.5000 | 0.0250 | False | 0.0000 | [-0.0003, 0.0003] | tidak terbukti | tidak terbukti | tidak terbukti |
| RM1 | H2 | S2 = laju-mati − CPU-mati | 10 | 0.0010 | 0.0125 | True | 0.8187 | [0.7360, 0.8413] | didukung (bermakna) | didukung (bermakna) | didukung (bermakna) |
| RM1 | H1b (TOST) | S1b = B1-mati − laju-mati | 10 | 0.0010 | 0.0083 | — | 0.0002 | [-0.0002, 0.0006] | setara secara praktis | setara secara praktis | setara secara praktis |
| RM1 | H1 (p_H1 = maks) | H1a ∧ H1b | — | 0.0010 | 0.0083 | True | — | — | didukung | didukung | didukung |
| RM2 | H3′ (TOST, ±m) | S3 = CPU-hidup − laju-hidup | 19 | 0.7294 | 0.0250 | — | 0.0321 | [0.0214, 0.0425] | tidak dapat disimpulkan (m) | laju unggul secara praktis (½ m) | setara secara praktis (2 m) |
| RM4 | H4a | S4a = dilayani-hidup − laju-hidup | 10 | 0.0020 | 0.0250 | — | 0.0298 | [0.0107, 0.0469] | didukung (bermakna) | didukung (bermakna) | didukung (bermakna) |

- Margin kesetaraan H3′ m = 0.0290 (satu siklus HPA = fraksi buruk B1-hidup × 15 / 420; sumber: dibekukan (k2-config h3_margin)). Kolom RM2 dibaca pada m, ½ m, dan 2 m; uji berarah Wilcoxon S3 > 0 (deskriptif): p = 0.0000.
- Catatan lantai H1b: ketiganya runtuh (B1-mati, laju-mati, laju-mati-T).
- Catatan Holm: H5 —; H2 —.
- RM4 bersyarat rasio jenuh P / (1,1 × L\*) = 1.105 (sumber: kampanye (B1-hidup per blok penuh); baris tabel: >=1; S13 terpenuhi: False). Rasio per blok penuh (MF-3): S1:1 1.099, S1:10 1.107, S1:12 1.114, S1:15 1.107, S1:16 1.100, S1:19 1.118, S1:2 1.098, S1:6 1.103, S1:8 1.102, S1:9 1.109.
- Kalibrasi CPU per sesi (MF-1): sesi S1: T_CPU 246m, batas rasio CPU 2.08, batas rasio laju 1.875.
- Mekanisme H3′ (SR-9, deskriptif): Δ_pemicu CPU-hidup − laju-hidup median 18.4 s (n = 19); Δ_eval B1-hidup median 0.5 evaluasi, porsi ≥ 1 = 0.50 (n = 10).
- HL H3 per sesi (kepekaan pra-registrasi, MF-1): S1: n = 19, HL = 0.0321 [0.0214, 0.0425].
- Klaim gabungan (H2 dan H3′, dua temuan berdampingan; galat gabungan ≤ 0,05): cabang "h3_terbuka".
- HL H3 per jenis blok (kepekaan pra-registrasi): full: n = 10, HL = 0.0382 [0.0154, 0.0519]; h3: n = 9, HL = 0.0313 [0.0082, 0.0465].
- Efek perlindungan langsung *shedding* B1-mati − B1-hidup (deskriptif, HL 95%): n = 10, 0.1659 [0.1581, 0.1768].

### Kalimat simpulan (ditetapkan di muka, 23.6; tingkat pada δ)

- **RM1, H1 dan H5** (H1 = didukung, H5 = tidak terbukti): Tanpa *shedding*, HPA laju yang dihitung aplikasi tidak memberi manfaat praktis (keduanya runtuh), juga bila metrik dilayani di *thread* terpisah. *Shedding* adalah prasyarat sinyal laju yang dihitung aplikasi pada layanan ini, pada ambang di atas laju penerimaan aplikasi saat kewalahan (S14).
- **RM1, H2** (didukung (bermakna)): Tanpa *shedding*, HPA CPU lebih andal daripada HPA laju, dengan selisih ≥ δ (±setengah siklus HPA pada sistem ini).
- **RM2** (tidak dapat disimpulkan): Tidak dapat disimpulkan: interval selisih tidak seluruhnya di dalam ±m dan tidak seluruhnya di luar ±m; estimasi dan interval dilaporkan. Syarat tafsir (MF-1): sesi S1: T_CPU 246m, batas rasio CPU 2.08, batas rasio laju 1.875.
- **RM4** (didukung (bermakna)): HPA laju selesai dapat menskalakan pada ambang ini (rasio ≥ 1). Hasil H4a dilaporkan menurut tingkatnya, dengan catatan bahwa syarat S13 tidak terpenuhi, jadi tidak ada klaim "harus sebelum titik *shedding*".
- **Klaim gabungan** (h3_terbuka): Tanpa *shedding* CPU lebih andal; dengan *shedding* perbedaan laju dan CPU tidak dapat disimpulkan atau diputuskan. Tidak ada klaim gabungan.

## Tabel 23.7 Jumlah blok, pasangan, dan p minimum per uji

| Uji | Jenis blok | n pasangan | α langkah | p minimum 1/2ⁿ | Dapat diputuskan | n minimum (23.6) |
|---|---|---|---|---|---|---|
| H1a (RM1) | penuh | 10 | 0.0083 | 0.00098 | True | 7 |
| H1b TOST (RM1) | penuh | 10 | 0.0083 | 0.00098 | True | 7 |
| H5 (RM1) | penuh | 10 | 0.0250 | 0.00098 | True | 7 |
| H2 (RM1) | penuh | 10 | 0.0125 | 0.00098 | True | 7 |
| H3′ (RM2) | penuh + H3 | 19 | 0.0250 | 0.00000 | True | 6 |
| H4a (RM4) | penuh | 10 | 0.0250 | 0.00098 | True | 6 |

- Aturan blok (R31, R47 v0.6): blok penuh = 10; b_H3′ = min(maks(10, b′_perlu), b_max), b′_perlu = b terkecil dengan P(setara) ≥ 0,8 bila S3 = δ; dari *ladder*: r = —, δ = —, m sementara = —, b′_perlu = —, b_H3′ (tanpa b_max) = — (riwayat H3 berarah: b_perlu = —).

## Tabel 23.5.5 Keluaran sekunder dan mekanisme (median atas blok penuh dan H3)

| Konfigurasi | n | T_cukup-Ready (s) [disensor] | T_cukup-sehat (s) [disensor] | tak tersedia (fraksi) | buta (fraksi) | `up` = 0 (fraksi) | NotReady (pod-s) | rasio metrik/k6 per pod | pertama > 1,1 × target (s) | ditolak | gagal lain | lambat | O1 (s) | *error rate* | *goodput* (req/s) | replika-detik | CPU-detik | Ready maks | umur *pod* pertama (s) | transisi Ready |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1-mati | 10 | 420 [10] | 420 [10] | — | — | 0.929 | 220 | — | — | 0.000 | 0.981 | 0.009 | 420 | 0.981 | 1.3 | 420 | 202.2 | 1 | 281 | 3 |
| CPU-mati | 10 | 57 [0] | 84 [0] | 0.000 | — | 0.111 | 133 | — | 37 | 0.000 | 0.152 | 0.007 | 115 | 0.152 | 56.6 | 1463 | 250.3 | 4 | 281 | 5 |
| laju-mati | 10 | 420 [10] | 420 [10] | 0.940 | 0.940 | 0.923 | 220 | 0.334 | — | 0.000 | 0.981 | 0.009 | 420 | 0.981 | 1.3 | 420 | 201.2 | 1 | 284 | 3 |
| laju-mati-T | 10 | 420 [10] | 420 [10] | 0.000 | 0.393 | 0.000 | 220 | 0.380 | — | 0.000 | 0.982 | 0.008 | 420 | 0.982 | 1.2 | 420 | 203.8 | 1 | 280 | 3 |
| B1-hidup | 10 | 420 [10] | 420 [10] | — | — | 0.000 | 0 | — | — | 0.348 | 0.000 | 0.477 | 420 | 0.348 | 43.6 | 420 | 202.5 | 1 | 279 | 0 |
| CPU-hidup | 19 | 88 [0] | 118 [0] | 0.000 | — | 0.000 | 40 | — | 68 | 0.063 | 0.000 | 0.086 | 90 | 0.063 | 62.6 | 1060 | 188.1 | 3 | 283 | 2 |
| laju-hidup | 19 | 68 [0] | 107 [0] | 0.000 | 0.024 | 0.000 | 20 | 0.999 | 48 | 0.047 | 0.000 | 0.063 | 70 | 0.047 | 63.7 | 795 | 187.0 | 2 | 281 | 1 |
| dilayani-hidup | 10 | 84 [0] | 115 [0] | 0.000 | 0.071 | 0.000 | 20 | 0.997 | 64 | 0.060 | 0.000 | 0.083 | 85 | 0.060 | 62.8 | 778 | 187.7 | 2 | 283 | 1 |
| dilayani-mati | 3 | 420 [3] | 420 [3] | 0.940 | 0.940 | 0.917 | 225 | 0.206 | — | 0.000 | 0.981 | 0.009 | 420 | 0.981 | 1.3 | 420 | 204.1 | 1 | 284 | 3 |

g(N) per *run* (CPU per permintaan, ms, per jumlah *pod* Ready; kovariat R38):

- s1-b01f-p1-cpu-hidup: N=1: 7.74 ms (522m/pod), N=2: 6.68 ms (225m/pod)
- s1-b01f-p2-dilayani-hidup: N=1: 6.62 ms (372m/pod), N=2: 6.64 ms (224m/pod)
- s1-b01f-p3-cpu-mati: N=1: 7.00 ms (404m/pod), N=2: 11.94 ms (403m/pod), N=3: 14.09 ms (317m/pod), N=4: 7.66 ms (129m/pod)
- s1-b01f-p4-laju-hidup: N=1: 7.43 ms (404m/pod), N=2: 6.67 ms (225m/pod)
- s1-b01f-p5-b1-mati: N=1: 7.47 ms (502m/pod)
- s1-b01f-p6-b1-hidup: N=1: 7.32 ms (488m/pod)
- s1-b01f-p7-laju-mati: N=1: 6.87 ms (444m/pod)
- s1-b01f-p8-laju-mati-t: N=1: 7.31 ms (469m/pod)
- s1-b02f-p1-cpu-hidup: N=1: 6.03 ms (389m/pod), N=2: 7.32 ms (247m/pod), N=3: 6.90 ms (155m/pod)
- s1-b02f-p2-laju-mati: N=1: 7.22 ms (487m/pod)
- s1-b02f-p3-laju-hidup: N=1: 6.89 ms (434m/pod), N=2: 6.60 ms (223m/pod)
- s1-b02f-p4-b1-hidup: N=1: 7.48 ms (505m/pod)
- s1-b02f-p5-b1-mati: N=1: 6.99 ms (472m/pod)
- s1-b02f-p6-laju-mati-t: N=1: 7.46 ms (503m/pod)
- s1-b02f-p7-cpu-mati: N=1: 5.89 ms (307m/pod), N=2: 13.92 ms (470m/pod), N=3: 13.26 ms (298m/pod), N=4: 7.77 ms (131m/pod)
- s1-b02f-p8-dilayani-hidup: N=1: 7.02 ms (471m/pod), N=2: 7.05 ms (238m/pod)
- s1-b03h-p1-laju-hidup: N=1: 7.09 ms (441m/pod), N=2: 6.84 ms (229m/pod)
- s1-b03h-p2-cpu-hidup: N=1: 6.19 ms (340m/pod), N=2: 6.94 ms (234m/pod), N=3: 6.52 ms (145m/pod)
- s1-b04h-p1-cpu-hidup: N=1: 6.54 ms (441m/pod), N=2: 5.93 ms (200m/pod), N=3: 6.64 ms (149m/pod)
- s1-b04h-p2-laju-hidup: N=1: 7.23 ms (441m/pod), N=2: 6.93 ms (232m/pod)
- s1-b05h-p1-cpu-hidup: N=1: 7.24 ms (489m/pod), N=2: 6.93 ms (234m/pod)
- s1-b05h-p2-laju-hidup: N=1: 6.27 ms (407m/pod), N=2: 6.75 ms (228m/pod)
- s1-b06f-p1-b1-mati: N=1: 7.44 ms (502m/pod)
- s1-b06f-p2-cpu-hidup: N=1: 7.06 ms (472m/pod), N=2: 6.80 ms (230m/pod), N=3: 6.95 ms (156m/pod)
- s1-b06f-p3-dilayani-hidup: N=1: 6.98 ms (471m/pod), N=2: 6.77 ms (229m/pod)
- s1-b06f-p4-laju-mati-t: N=1: 7.47 ms (502m/pod)
- s1-b06f-p5-cpu-mati: N=1: 6.28 ms (422m/pod), N=2: 13.33 ms (450m/pod), N=3: 12.52 ms (282m/pod), N=4: 7.28 ms (122m/pod)
- s1-b06f-p6-laju-mati: N=1: 7.07 ms (475m/pod)
- s1-b06f-p7-b1-hidup: N=1: 7.74 ms (523m/pod)
- s1-b06f-p8-laju-hidup: N=1: 6.86 ms (452m/pod), N=2: 6.95 ms (234m/pod)
- s1-b06f-p9-dilayani-mati: N=1: 7.31 ms (482m/pod)
- s1-b07h-p1-cpu-hidup: N=1: 6.62 ms (430m/pod), N=2: 6.59 ms (222m/pod), N=3: 7.21 ms (162m/pod)
- s1-b07h-p2-laju-hidup: N=1: 7.40 ms (486m/pod), N=2: 6.66 ms (224m/pod)
- s1-b08f-p1-b1-hidup: N=1: 7.63 ms (515m/pod)
- s1-b08f-p2-laju-mati: N=1: 7.48 ms (505m/pod)
- s1-b08f-p3-laju-mati-t: N=1: 7.70 ms (518m/pod)
- s1-b08f-p4-b1-mati: N=1: 7.92 ms (535m/pod)
- s1-b08f-p5-dilayani-hidup: N=1: 7.67 ms (387m/pod), N=2: 6.59 ms (222m/pod)
- s1-b08f-p6-laju-hidup: N=1: 6.27 ms (339m/pod), N=2: 6.96 ms (235m/pod)
- s1-b08f-p7-cpu-hidup: N=1: 7.07 ms (477m/pod), N=2: 6.61 ms (223m/pod), N=3: 6.64 ms (149m/pod)
- s1-b08f-p8-cpu-mati: N=1: 7.87 ms (527m/pod), N=2: 9.08 ms (306m/pod), N=3: 21.07 ms (474m/pod), N=4: 18.24 ms (308m/pod), N=5: 7.53 ms (102m/pod)
- s1-b09f-p1-cpu-mati: N=1: 7.17 ms (463m/pod), N=2: 14.92 ms (504m/pod), N=3: 10.43 ms (235m/pod), N=4: 7.37 ms (124m/pod)
- s1-b09f-p2-b1-mati: N=1: 7.91 ms (534m/pod)
- s1-b09f-p3-laju-mati: N=1: 7.59 ms (512m/pod)
- s1-b09f-p4-dilayani-hidup: N=1: 6.98 ms (466m/pod), N=2: 6.64 ms (224m/pod)
- s1-b09f-p5-dilayani-mati: N=1: 7.31 ms (486m/pod)
- s1-b09f-p6-b1-hidup: N=1: 7.54 ms (509m/pod)
- s1-b09f-p7-laju-hidup: N=1: 7.27 ms (448m/pod), N=2: 6.37 ms (215m/pod)
- s1-b09f-p8-laju-mati-t: N=1: 7.18 ms (476m/pod)
- s1-b09f-p9-cpu-hidup: N=1: 6.45 ms (413m/pod), N=2: 5.94 ms (200m/pod), N=3: 6.70 ms (150m/pod)
- s1-b10f-p1-cpu-mati: N=1: 8.69 ms (586m/pod), N=2: 9.95 ms (336m/pod), N=3: 15.90 ms (358m/pod), N=4: 7.75 ms (130m/pod)
- s1-b10f-p2-b1-hidup: N=1: 7.02 ms (474m/pod)
- s1-b10f-p3-laju-hidup: N=1: 6.82 ms (461m/pod), N=2: 6.70 ms (226m/pod)
- s1-b10f-p4-b1-mati: N=1: 7.35 ms (496m/pod)
- s1-b10f-p5-cpu-hidup: N=1: 7.02 ms (474m/pod), N=2: 7.02 ms (237m/pod), N=3: 6.56 ms (148m/pod)
- s1-b10f-p6-laju-mati-t: N=1: 7.36 ms (497m/pod)
- s1-b10f-p7-dilayani-hidup: N=1: 6.81 ms (460m/pod), N=2: 6.99 ms (236m/pod)
- s1-b10f-p8-laju-mati: N=1: 7.51 ms (507m/pod)
- s1-b11h-p1-cpu-hidup: N=1: 6.10 ms (412m/pod), N=2: 6.06 ms (204m/pod), N=3: 7.01 ms (158m/pod)
- s1-b11h-p2-laju-hidup: N=1: 6.30 ms (370m/pod), N=2: 6.86 ms (230m/pod)
- s1-b12f-p1-dilayani-mati: N=1: 7.39 ms (499m/pod)
- s1-b12f-p2-cpu-hidup: N=1: 5.87 ms (392m/pod), N=2: 7.22 ms (244m/pod), N=3: 6.77 ms (152m/pod)
- s1-b12f-p3-b1-hidup: N=1: 7.52 ms (507m/pod)
- s1-b12f-p4-cpu-mati: N=1: 7.04 ms (432m/pod), N=2: 11.74 ms (396m/pod), N=3: 13.98 ms (314m/pod), N=4: 7.40 ms (124m/pod)
- s1-b12f-p5-b1-mati: N=1: 7.57 ms (510m/pod)
- s1-b12f-p6-laju-hidup: N=1: 6.74 ms (450m/pod), N=2: 6.85 ms (231m/pod)
- s1-b12f-p7-dilayani-hidup: N=1: 7.09 ms (478m/pod), N=2: 6.97 ms (234m/pod)
- s1-b12f-p8-laju-mati: N=1: 7.25 ms (476m/pod)
- s1-b12f-p9-laju-mati-t: N=1: 7.80 ms (527m/pod)
- s1-b13h-p1-laju-hidup: N=1: 6.11 ms (392m/pod), N=2: 6.85 ms (231m/pod)
- s1-b13h-p2-cpu-hidup: N=1: 5.67 ms (364m/pod), N=2: 6.03 ms (203m/pod), N=3: 6.76 ms (152m/pod)
- s1-b14h-p1-cpu-hidup: N=1: 6.40 ms (387m/pod), N=2: 6.75 ms (228m/pod), N=3: 6.76 ms (152m/pod)
- s1-b14h-p2-laju-hidup: N=1: 6.63 ms (421m/pod), N=2: 6.72 ms (227m/pod)
- s1-b15f-p1-laju-mati-t: N=1: 7.31 ms (493m/pod)
- s1-b15f-p2-laju-hidup: N=1: 5.83 ms (391m/pod), N=2: 6.89 ms (233m/pod)
- s1-b15f-p3-laju-mati: N=1: 7.49 ms (505m/pod)
- s1-b15f-p4-b1-hidup: N=1: 7.27 ms (486m/pod)
- s1-b15f-p5-cpu-mati: N=1: 6.31 ms (332m/pod), N=2: 13.66 ms (461m/pod), N=3: 12.03 ms (271m/pod), N=4: 7.48 ms (126m/pod)
- s1-b15f-p6-dilayani-hidup: N=1: 7.63 ms (515m/pod), N=2: 6.96 ms (235m/pod)
- s1-b15f-p7-b1-mati: N=1: 7.43 ms (496m/pod)
- s1-b15f-p8-cpu-hidup: N=1: 6.19 ms (418m/pod), N=2: 7.37 ms (249m/pod), N=3: 6.84 ms (154m/pod)
- s1-b16f-p1-b1-hidup: N=1: 7.26 ms (490m/pod)
- s1-b16f-p2-laju-hidup: N=1: 5.19 ms (347m/pod), N=2: 6.86 ms (232m/pod)
- s1-b16f-p3-cpu-mati: N=1: 4.82 ms (260m/pod), N=2: 11.26 ms (380m/pod), N=3: 12.69 ms (286m/pod), N=4: 7.49 ms (126m/pod)
- s1-b16f-p4-laju-mati: N=1: 7.29 ms (490m/pod)
- s1-b16f-p5-b1-mati: N=1: 6.18 ms (406m/pod)
- s1-b16f-p6-laju-mati-t: N=1: 7.97 ms (538m/pod)
- s1-b16f-p7-dilayani-hidup: N=1: 7.07 ms (398m/pod), N=2: 6.58 ms (222m/pod)
- s1-b16f-p8-cpu-hidup: N=1: 7.48 ms (468m/pod), N=2: 6.67 ms (225m/pod)
- s1-b17h-p1-laju-hidup: N=1: 6.59 ms (445m/pod), N=2: 6.56 ms (221m/pod)
- s1-b17h-p2-cpu-hidup: N=1: 7.32 ms (488m/pod), N=2: 6.76 ms (228m/pod), N=3: 6.59 ms (148m/pod)
- s1-b18h-p1-cpu-hidup: N=1: 7.41 ms (500m/pod), N=2: 6.12 ms (206m/pod), N=3: 6.71 ms (151m/pod)
- s1-b18h-p2-laju-hidup: N=1: 6.84 ms (414m/pod), N=2: 6.52 ms (220m/pod)
- s1-b19f-p1-cpu-hidup: N=1: 6.50 ms (439m/pod), N=2: 7.02 ms (237m/pod), N=3: 6.75 ms (152m/pod)
- s1-b19f-p2-cpu-mati: N=1: 4.74 ms (274m/pod), N=2: 13.09 ms (442m/pod), N=3: 12.21 ms (275m/pod), N=4: 7.44 ms (126m/pod)
- s1-b19f-p3-laju-mati-t: N=1: 7.07 ms (477m/pod)
- s1-b19f-p4-laju-mati: N=1: 7.25 ms (489m/pod)
- s1-b19f-p5-laju-hidup: N=1: 6.08 ms (235m/pod), N=2: 6.83 ms (231m/pod)
- s1-b19f-p6-b1-hidup: N=1: 7.28 ms (491m/pod)
- s1-b19f-p7-dilayani-hidup: N=1: 6.77 ms (391m/pod), N=2: 6.45 ms (218m/pod)
- s1-b19f-p8-b1-mati: N=1: 7.50 ms (506m/pod)

## Tabel 23.5.6 A Tingkat beban kedua λp2 (DESKRIPTIF, tanpa uji; aturan bacaan R51)

Garis acuan δ(r2) = δ_min(1,5) = 0.0119.

| Konfigurasi | n | fraksi buruk per blok | median | tak tersedia | buta | NotReady (pod-s) |
|---|---|---|---|---|---|---|
| B1-mati | 0 | — | — | — | — | — |
| CPU-mati | 0 | — | — | — | — | — |
| laju-mati | 0 | — | — | — | — | — |
| B1-hidup | 0 | — | — | — | — | — |
| CPU-hidup | 0 | — | — | — | — | — |
| laju-hidup | 0 | — | — | — | — | — |

| Kontras | selisih per blok | median | tanda acuan (HL tingkat utama) | bacaan R51 | peluang kebetulan |
|---|---|---|---|---|---|
| S1a | — | — | 1 | tidak dapat dibaca | — |
| S1b | — | — | 1 | tidak dapat dibaca | — |
| S2 | — | — | 1 | tidak dapat dibaca | — |
| S3 | — | — | 1 | tidak dapat dibaca | — |

## Tabel 23.5.6 B Laju selesai tanpa *shedding* (dilayani-mati; DESKRIPTIF, bacaan H4b)

| Kontras | selisih per blok | median | tanda acuan | bacaan R51 | peluang kebetulan |
|---|---|---|---|---|---|
| S4b = dilayani-mati − laju-mati | 0.0004, 0.0004, -0.0000 | 0.0004 | 1 | campuran | 0.125 |
| S4b_B1 = dilayani-mati − B1-mati | -0.0004, 0.0002, 0.0001 | 0.0001 | — | dilaporkan | — |

*Run* dilayani-mati: s1-b12f-p1-dilayani-mati (0.9895), s1-b06f-p9-dilayani-mati (0.9898), s1-b09f-p5-dilayani-mati (0.9898); status sinyal (median): tak tersedia 0.940, buta 0.940, NotReady 225 pod-s.
