# Data kampanye topik A (sesi S1), salinan terbit

Data tesis topik A: kampanye sesi S1 di Amazon EKS, ap-south-1, 2026-11-01 15:08 sampai 2026-11-03 00:20 UTC.
Rancangannya dibekukan di *tag* `topik-a-prereg-v0.7` (Part 23 v0.7). Lognya ada di
`thesis_blueprint/24-catatan-gerbang-topik-a.md` §24.24.

- `kampanye-S1/`: 101 *run* (`runs/`), `plan.json`, `k2-state.json`, `k2-config.json` (konfigurasi yang dipakai, T_CPU sesi
  246m), catatan gerbang 1 klaster, dan log VM (`vm-logs/`).
- `kampanye-S1-r09/`: cek awal sesi. Isinya *ladder* R09 + SR-1 dan cek pemicu MF-1, ditambah salinan putaran 1
  *ladder* 2026-10-30 yang dibutuhkan `calibrate`. Bukan data uji.

## Asal dan perubahan (aturan I-18, Part 24 §24.13.7)

- **Sumber:** salinan lokal yang diverifikasi 2026-11-03.
  - Arsip VM `kampanye-S1-results.tgz` SHA-256 `df08336e0cb1cae0b3f616f9666accf4798805f153bd732e20a9dfa91ac4341b`.
  - 5.565 berkas cocok dengan manifest SHA-256 buatan VM (Part 24 §24.24.4).
- **Perubahan sebelum terbit:**
  - folder `private/` (identitas akun, *plan*, ARN) tidak ikut;
  - ID akun AWS diganti `<AWS_ACCOUNT_ID>`, IP keluar pemilik diganti `<OWNER_IP>`, dan angka kredit di log diganti
    `credits <X> USD`;
  - `k6-results.json.gz` tidak berubah (tidak memuat semua itu).
- **Jejak:** `masking-changes.json` mendaftar setiap berkas yang berubah beserta SHA-256 asli dan SHA-256 terbitnya.
  `MANIFEST-published.sha256` mendaftar SHA-256 semua berkas terbit.
- **Kepekaan analisis:** ID akun hanya muncul di URL *image* ECR. Analisis tidak membacanya, jadi masking tidak mengubah
  hasil.

Analisis konfirmatori: `k2_analysis.py report experiment-results-topik-a/kampanye-S1`, persis seperti aturan beku Part 23
§23.6.

Keluarannya ada di `kampanye-S1/analysis/` (`tables.md`, `results.json`, `cache/`). Itu hasil analisis pada salinan ini, dan
identik *byte* demi *byte* dengan hasil dari data asli (Part 24 §24.25). Manifest di atas hanya mencakup data, tidak
termasuk `analysis/`.

## Keluaran untuk naskah skripsi (ditambahkan 2026-12-01)

- `kampanye-S1/analysis/skripsi/lembar-angka-hasil.md` dan `derived.json` memuat semua angka BAB 4–5 naskah, termasuk data per blok dan pemeriksaan
  eksploratori bertanggal 2026-11-03 dan 2026-11-04. Pemeriksaan eksploratori bukan bagian analisis beku dan tidak mengubah
  putusan.
  - Dibuat dengan `scripts/thesis_topik_a_outputs.py --out <folder>` dari `kampanye-S1/analysis/results.json` dan berkas mentah setiap *run*
    (±3 menit, memerlukan numpy dan scipy).
  - Dijalankan ulang 2026-12-01: hasilnya identik dengan lembar yang dipakai naskah.
- Gambar BAB 4 dibuat dengan `scripts/thesis_topik_a_figures.py --out <folder>`.
- `DEVIASI.md`: daftar deviasi bertanggal dengan nomor naskah (Subbab 3.3.6) dan sumbernya di Part 23 dan Part 24.
