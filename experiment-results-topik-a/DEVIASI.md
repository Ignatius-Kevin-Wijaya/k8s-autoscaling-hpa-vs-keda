# Daftar deviasi topik A (konsolidasi untuk naskah skripsi)

Berkas ini memetakan nomor deviasi di naskah skripsi (tabel "Deviasi Bertanggal", Subbab 3.3.6) ke catatan sumbernya di
repositori. Ringkasannya tidak mengubah isi deviasi; rinciannya ada di sumber. Dibuat 2026-12-01.

Sumber:
- `thesis_blueprint/23-topik-a-shedding-sinyal-v0.md`: dokumen pra-registrasi (Part 23), dibekukan di *tag* `topik-a-prereg-v0.7`
  (commit `b89dac5499a29283a4c1f2aed96b36aedfdd6a59`, 2026-11-01 14:29:45 UTC).
- `thesis_blueprint/24-catatan-gerbang-topik-a.md`: catatan gerbang (Part 24), dengan nomor D1–D18.

| No. naskah | Tanggal | Ringkasan | Sumber |
|---|---|---|---|
| 1 | 2026-10-29 | Platform GKE → Amazon EKS, *region* ap-south-1; hanya lapisan platform, RM, hipotesis, konfigurasi, dan uji tetap | Part 23 §23.1.2 |
| 2 | 2026-10-30; 2026-10-31 | Persetujuan prinsip pembimbing (S-L5) dilewati untuk tahap *ladder* | Part 24 D1 (§24.14.6; diterima lagi di §24.16.8) |
| 3 | 2026-10-30 | Hari *ladder* pertama dihentikan sesudah langkah 2b; klaster baru per tahap | Part 24 D3, D4 (§24.14.6) |
| 4 | 2026-10-31 | Putaran *ladder* tanpa *shedding* tidak diulang di klaster baru; datanya disalin dari klaster 2026-10-30 | Part 24 D9 (§24.16.8) |
| 5 | 2026-10-31 | Beban puncak 2,1 × C → 1,5 × C menurut aturan tertulis (bukan perubahan desain) | Part 24 D7 (§24.16.8) |
| 6 | 2026-10-31 | Tinjauan *red team* atas hasil *ladder* sebelum gerbang 6 | Part 24 D11 (§24.16.8) |
| 7 | 2026-10-31 | Empat perbaikan aturan dari tinjauan itu (kalibrasi T_CPU per sesi, kalimat H5, rasio jenuh dari *campaign*, penutupan gerbang 1 (c)(d)) | Part 24 D12 (§24.16.8) |
| 8 | 2026-10-31 | H3 berarah → H3′ kesetaraan dalam m; klaim gabungan H2 + H3′ dengan cabang di muka (sebelum *pilot* dan pembekuan) | Part 24 D13 (§24.16.8); Part 23 §23.19 |
| 9 | 2026-11-01 | Nama H1c → H5, tanpa perubahan uji | Part 24 D14 (§24.16.8) |
| 10 | 2026-11-01, sesudah *pilot* | `honor_timestamps: false` untuk *job* cAdvisor; b_H3′ = 19; m = 0,0290; cek kapasitas dan pemicu di awal setiap sesi | Part 24 §24.22.6 |
| 11 | 2026-11-01 | Syarat berlaku S14 dan S15, prediksi bertanggal, dan keluaran mekanisme tambahan, sebelum pembekuan | Part 23 §23.21 |
| 12 | 2026-11-01 | S-L5 dilewati untuk *pilot* dan *campaign*; rumusan sudah memuat H3′ dan H5 | Part 24 D15 (§24.19.4), D17 (§24.23.3) |
| 13 | 2026-11-01 | Gerbang 6 (*red team* independen atas rencana beku) dilewati | Part 24 D16 (§24.23.3) |
| 14 | 2026-11-01 | Gerbang 7 dilewati; *campaign* satu sesi panjang tanpa ditunggui | Part 24 D18 (§24.24.1) |
| 15 | 2026-10-30; 2026-10-31 | Deviasi operasional: *port* SSH VM *runner* terbuka untuk semua alamat selama 6 detik, satu *node* gagal *bootstrap* dan diganti, tugas eksctl diselesaikan manual, penghapusan PVC tertahan, satu cek CPU per *node* yang tidak direncanakan; tidak menyentuh rancangan maupun data | Part 24 D2 (§24.14.6); D5, D6, D8, D10 (§24.16.8) |
| 16 | 2026-10-28 | Sesudah lingkup dibekukan 2026-10-27: kalimat simpulan yang belum ada ditambahkan, dan aturan mutu data diperluas ke jalur metrik CPU-mati | Part 23 v0.5.2; Part 24 §24.9, §24.12 |
| 17 | 2026-11-28 | RM3 deskriptif dokumen pra-registrasi (harga *shedding*, replika) tidak lagi dijadikan rumusan masalah, atas permintaan pembimbing pada konsultasi 2026-11-28; RM4 dokumen pra-registrasi menjadi RM3 di naskah. Tidak ada uji yang berubah, dan angka RM3 deskriptif tetap dilaporkan sebagai keluaran sekunder | berkas ini (pertama dicatat 2026-12-01); naskah Subbab 1.2 dan 3.3.6 |

Catatan:
- Baris 2 dan 12 (S-L5): pada 2026-11-10 pemilik melaporkan bahwa pembimbing sudah menyetujui **topik dan judul**. Persetujuan itu
  datang sesudah data *campaign* ada, jadi D1, D15, dan D17 tetap tercatat apa adanya (Part 24 §24.26).
- Nomor D di Part 24 tidak sama dengan nomor baris naskah. Satu baris naskah dapat mencakup beberapa nomor D (baris 3, 12, 15).
