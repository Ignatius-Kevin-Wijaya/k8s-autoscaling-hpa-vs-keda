# Thesis Blueprint — Part 21: Catatan gerbang Kampanye 2 (K2) dan log gerbang 3 (kind)

> Dibuat 2026-10-21 sebagai berkas catatan gerbang yang diwajibkan protokol eksperimen (`~/.claude/CLAUDE.md`,
> "Enforcement") untuk desain K2 di [Part 19](19-k1-diperbaiki-v0.md) v0.8.2. Tanpa catatan ini setiap gerbang dianggap
> terbuka. Isinya: status ketujuh gerbang (21.0), log gerbang 3 di kind (21.1–21.9), dan cara menjalankan perkakas
> (21.4). **Semua angka dari kind adalah indikatif dan bukan data tesis**: CPU laptop (Intel i7-13700HX di WSL 2), satu
> mesin untuk semua *pool*, dan kubelet melihat CPU *host*. Angka keputusan (C_SLO, λ_runtuh, c_tolak, W, r, b) tetap
> diukur di *ladder* GKE (19.3.3).
>
> Label sama dengan Part 19: **B** berbasis, **B-konv** konvensi bernama, **B-rumus** aturan berbasis dengan angka dari
> pengukuran, **DEC** keputusan pemilik, **BB** belum berbasis; **[F]** fakta, **[H]** hitungan, **[P]** pendapat.

## 21.0 Status gerbang

| Gerbang | Status | Tanggal | Bukti / yang tersisa |
|---|---|---|---|
| 1 Lembar konstruk | TERBUKA | — | butuh *ladder* dan cek GKE (19.12.2 cek 6–20); bukti indikatif kind di 21.5 dan 21.7 |
| 2 Register parameter | TERBUKA | — | angka dari *ladder* GKE; entri versi baru di 21.3 menunggu dicatat di register |
| 3 Pengembangan lokal (kind) | **C1–C8 terpenuhi (2026-10-22)** — lihat 21.0.1; status formal tetap TERBUKA sampai gerbang 1–2 lolos | 2026-10-21/22 | dicatat **lolos** setelah gerbang 1–2 lolos (19.12.3 B); bila versi GKE terpilih di gerbang 1 memakai minor selain 1.35, cek 1–6 diulang di kind |
| 4 Pilot *cloud* + uji coba analisis | TERBUKA | — | akun GCP dibuat setelah gerbang 3 (19.6) |
| 5 Pembekuan pra-registrasi | TERBUKA | — | — |
| 6 Tinjauan *red team* | TERBUKA | — | keputusan pemilik 2026-10-19 "tidak ada tinjauan sebelum gerbang 6" diubah pemilik 2026-10-22: satu tinjauan independen atas Part 19 v0.8.2 + hasil gerbang 3 (`19-review-redteam-k1-diperbaiki-v0.8.2-gerbang3.md`); itu **bukan** gerbang 6, yang tetap dijalankan atas rencana beku bersama data pilot |
| 7 Daftar periksa peluncuran | TERBUKA | — | — |

### 21.0.1 Kriteria lolos gerbang 3 (19.12.3 C)

| # | Kriteria | Status | Bukti |
|---|---|---|---|
| C1 | *Runner* menjalankan satu blok penuh tanpa campur tangan | **terpenuhi 2026-10-21**: sesi KIND1 blok 1 (*shipping spike*, 5 *run*, 1.023–1.035 s per *run*) dan blok 2 (*auth spike*, 5 *run* + 1 *run* ulang DQ3 otomatis di akhir blok); sesi KIND2 blok 1 (*shipping gradual*, 5 *run*) setelah keputusan F19 | `run-kind1.log`, `run-kind2.log`, `plan-kind1.json`, `plan.json` |
| C2 | Ekspor per *run* lengkap | **terpenuhi 2026-10-21**: data mentah k6 + md5 + `gzip -t` + *log* k6 sendiri (F16); 33 deret Prometheus termasuk ketiga aturan perekaman, KSM (Ready, `ready_time`, *restart*, HPA), *steal* dan CPU per *node*, `node_cpu_info`; `pod-`, `hpa-`, `scaledobject-` dan `sut-pods.jsonl`; `versions.json` (Kubernetes, *node*, Helm, *digest* setiap *image*, *build* Prometheus, grup aturan dan intervalnya); `cpu-info.json` (model CPU, *thread* per inti, per *node*); posisi, *seed* rencana, tunda acak, dan semua waktu langkah di `metadata.json` | `runs/*/` |
| C3 | DQ1–DQ7 otomatis, masing-masing dengan uji negatif | **terpenuhi 2026-10-22**: DQ dihitung otomatis setelah setiap *run*; uji negatif unit untuk ketujuh aturan (13 uji) dan injeksi *live* untuk DQ2, DQ3, DQ4, DQ5, DQ7 (setiap injeksi menggagalkan tepat aturan yang dituju); DQ1 dan DQ6 hanya unit (alasan di 21.8) | 21.8 |
| C4 | Cek 1–6 di 19.12.2 lolos | **terpenuhi 2026-10-21** (dengan perbaikan F9; cek 4 dan F19 terverifikasi di KIND2) | 21.5, 21.6.1 |
| C5 | Analisis menghasilkan semua tabel dan gambar BAB 4 dari data kind | **terpenuhi 2026-10-22**: Tabel 4.1–4.12 dan Gambar 4.1–4.4 dari 21 *run* blok kind (empat strata), termasuk tingkat putusan pada δ_min, ½ × dan 2 × δ_min, estimasi S/E, bacaan *auth*, dan putusan Hipotesis 1–2; skrip simulasi cek 13–16 ada (C6) | 21.9.3 |
| C6 | Skrip cek ukuran uji/cakupan dan skrip aturan b ada di repositori | **terpenuhi 2026-10-21** | `scripts/k2/k2_sim.py` (21.9.2) |
| C7 | Semua di-*commit* | **terpenuhi 2026-10-22** atas permintaan pemilik: Part 19 v0.8.2, Part 21, indeks, `scripts/k2/`, `infrastructure/k2/`, *bulkhead* + uji, `.gitignore`; data kind tidak di-*commit* (keputusan pemilik) | *commit* "feat(k2): …gate-3…" |
| C8 | *Manifest* dan skrip disesuaikan untuk GKE | **terpenuhi 2026-10-21** (uji kering; `prepull.sh` diuji sungguhan di kind) | 21.10 |

## 21.1 Lingkungan kind (2026-10-21)

| Butir | Nilai | Catatan |
|---|---|---|
| Mesin | laptop Windows 11, Intel Core i7-13700HX (8 *P-core* + 8 *E-core*, 24 *thread*), RAM 15,7 GB | WSL menampilkan 12 inti × 2 *thread* dan menyembunyikan pembagian P/E [F, `lscpu`] |
| WSL | Ubuntu 24.04.4 LTS, kernel 6.6.87.2-microsoft-standard-WSL2, batas memori ±7,6 GB (bawaan, `.wslconfig` tidak diubah) | WSL mati sendiri bila tidak ada proses yang menempel, sehingga *container* kind ikut berhenti; dijaga dengan satu proses `sleep infinity` (bukan perubahan konfigurasi) |
| Klaster | kind `k2`: 1 *control plane* + 4 *worker* (`infra`, `sut`, `load`, `deps`), Kubernetes v1.35.8 | label `k2-pool=<pool>` dan *taint* `k2-pool=<pool>:NoSchedule` (kecuali `infra`), sama dengan GKE (21.6 F3) |
| CPU per *node* | `docker update --cpuset-cpus`: `sut` 0–7, `load` 8–9, `deps` 10–11, `infra` 12–15, *control plane* 16–23 | **BB** (meniru 8/2/2/4 vCPU; *thread* fisik di balik vCPU WSL tidak diketahui); kubelet tetap melaporkan 24 CPU, jadi *allocatable* tidak meniru GKE |
| Memori terpakai | ±2,4 GB saat diam, ±3–3,5 GB saat *run* | cukup tanpa mengubah `.wslconfig` |

## 21.2 Perkakas yang dipasang (disetujui pemilik 2026-10-21)

| Perkakas | Versi | Sumber dan verifikasi |
|---|---|---|
| Docker Engine (docker-ce, cli, containerd.io, buildx) | 29.9.2; containerd.io 2.4.2; buildx 0.38.1 | repo apt resmi `download.docker.com` (kunci 9DC8 5822 9FC7 DD38 854A E2D8 8D81 803C 0EBF CD88) |
| kind | v0.33.0 | rilis GitHub, sha256 cocok |
| kubectl | v1.35.9 | `dl.k8s.io` (`stable-1.35.txt`), sha256 cocok |
| helm | v4.3.0 | `get.helm.sh`, sha256 cocok |
| scipy (di `tools/python312`, Windows) | 1.16.3 | PyPI *wheel*; hanya untuk uji silang statistik (21.9.1) |

*Image* yang ditarik: `kindest/node:v1.35.8@sha256:07b2…`, Prometheus `quay.io/prometheus/prometheus:v3.13.4` dan *image*
bawaan *chart* (KSM, node-exporter, *configmap-reload*, *prometheus-adapter* v0.12.0, KEDA 2.20.2),
`grafana/k6:0.46.0`, `postgres:15-alpine`, `python:3.11-slim`. *Image* layanan dibangun dari salinan kerja.

## 21.3 Versi yang dikunci dan dasarnya (masukan register gerbang 2)

| Komponen | Nilai | Dasar | Alternatif | Sensitivitas | "Dari mana?" |
|---|---|---|---|---|---|
| Minor Kubernetes | 1.35 | **DEC** (2026-10-21): didukung standar GKE sampai 2027-04-11 [F, jadwal rilis GKE, dicek 2026-10-21] dan di rentang uji KEDA 2.20/2.21 [F, keda.sh] | 1.34 (dukungan berakhir 2027-01-25), 1.36 (di luar rentang KEDA 2.20) | rendah (semua kontras di dalam satu versi); versi GKE persis dipilih di gerbang 1 dan cek kind diulang bila minornya lain | versi GKE yang masih didukung sepanjang kampanye dan penulisan, dan yang diuji KEDA |
| *Node image* kind | v1.35.8@sha256:07b2… | **B**: *image* yang diterbitkan rilis kind v0.33.0 untuk 1.35 | — | tidak ada (kind saja) | catatan rilis kind |
| KEDA | 2.20.2 (*chart* 2.20.2) | **DEC**: *patch* kedua garis 2.20, rentang uji 1.33–1.35 [F] | 2.21.0 (rilis .0, umur 4 minggu) | rendah–sedang (perilaku 1→N didelegasikan ke HPA; sumber kueri di 21.6 F5) | rilis terbaru yang sudah di-*patch* dan mendukung minor terpilih |
| Prometheus | v3.13.4 (*chart* `prometheus` 29.36.0) | **B-konv**: garis LTS 3.13 (didukung sampai 2027-07-31) [F, prometheus.io *release cycle*]; K1 juga memakai rilis LTS (2.45.0) | 3.15.0 (bukan LTS); 2.45.0 (EOL 2024-07-31) | rendah (aturan perekaman sama untuk ketiga sinyal) | garis LTS yang masih didukung, sama seperti K1 |
| *Chart* `prometheus` | 29.36.0 (KSM 8.6.0 = KSM 2.20.0; node-exporter 4.59.0) | **DEC**: *chart* terbaru yang berumur ≥ 14 hari | 29.37.0 (7 hari) | rendah | aturan "terbaru yang berumur ≥ 14 hari" |
| *prometheus-adapter* | *chart* 5.3.0 = v0.12.0 | **DEC**: rilis terbaru | 5.2.x (versi aplikasi sama) | rendah | rilis terbaru |
| k6, postgres, python | 0.46.0; 15-alpine; 3.11-slim | **B-konv**: kontinuitas K1 (R30; *manifest* K1; Dockerfile) | — | rendah | sama dengan K1 |
| Resolusi laju k6 | 0,1 req/s (`timeUnit` 10 s, laju × 10) | **DEC** (implementasi): λ0 = 0,2 × C_SLO jarang bulat; K1 memakai `timeUnit` 1 s dan laju bulat | `timeUnit` 1 s dengan pembulatan ke 1 req/s | rendah (k6 tetap menyebar iterasi rata di dalam satuan waktu) | agar λ0, λp, L\* dapat dipakai tanpa pembulatan ke bilangan bulat |

Aturan umum "terbaru yang berumur ≥ 14 hari" (DEC, 2026-10-21): rilis yang sangat baru belum sempat memperoleh *patch*
perbaikan; angka 14 hari adalah konvensi kerja, bukan sumber.

## 21.4 Isi repositori K2 dan cara menjalankan

| Berkas | Isi |
|---|---|
| `backend/services/shipping-rate-service/internal/service/bulkhead.py` | *bulkhead* W slot (`BULKHEAD_SLOTS`, 0 = mati = perilaku K1), *gauge* `bulkhead_slots`, `bulkhead_slots_in_use`, `bulkhead_waiting`; dipakai di `shipping_handler.py` |
| `backend/services/shipping-rate-service/tests/test_bulkhead.py` | 5 uji: mati = tanpa efek, ≤ W berjalan, slot dilepas saat galat, penunggu yang batal tidak memegang slot, K menghitung yang berjalan + menunggu |
| `infrastructure/k2/versions.env` | semua versi terkunci (21.3) |
| `infrastructure/k2/kind/kind-config.yaml` | klaster kind empat *pool* |
| `infrastructure/k2/helm/*.yaml` | nilai Helm Prometheus (*scrape*, aturan perekaman), *adapter* (dua metrik), KEDA |
| `infrastructure/k2/base/*.yaml` | *namespace*, *auth-db*, *carrier-mock* × 5, Service |
| `infrastructure/k2/templates/*.yaml` | *Deployment* per *run* (B1, B2, dan dasar H2p/H3/K1), H2p, H3, K1 — tanpa `behavior`, M = 100 |
| `infrastructure/k2/load/k6-k2.yaml` | k6 K2 (salinan K1 + laju 0,1 req/s, pola `spike-tail`, `steps`, penempatan `load`) |
| `scripts/k2/kind-up.sh`, `install-stack.sh`, `create-secrets.sh` | klaster kind; *stack* (sama untuk kind dan GKE); *secret* acak (tidak pernah masuk repo) |
| `scripts/k2/k2_runner.py`, `k2lib.py` | *runner*: `plan`, `run`, `single`, `ladder`; *watcher* 5 s; ekspor; injeksi cacat untuk uji negatif |
| `scripts/k2/k2_dq.py`, `k2_raw.py` | DQ1–DQ7 dan aturan henti sesi (stdlib); data mentah k6 dan keluaran primer |
| `scripts/k2/k2_checks.py` | cek kind 1–6 (19.12.2) |
| `scripts/k2/k2_stats.py`, `k2_analysis.py`, `k2_sim.py` | statistik beku (19.4.8); analisis *ladder*, kalibrasi indikatif, laporan BAB 4; simulasi cek 13–16 dan pengambil data K1 |
| `scripts/k2/tests/` | uji unit dan uji negatif (`run_tests.py` menjalankannya tanpa pytest) |
| `scripts/k2/gke/*.sh` | skrip GKE, *dry-run* secara bawaan (21.10) |

Urutan pakai (kind): `scripts/k2/kind-up.sh` → `k2_runner.py DIR ladder …` → `k2_analysis.py ladder|calibrate DIR` →
isi `DIR/k2-config.json` → `k2_checks.py DIR arrival|eprime|h2p|static` → `k2_runner.py DIR plan …` → `… run` →
`k2_analysis.py report DIR`. Uji: `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py`.

## 21.5 Cek 1–6 di kind (19.12.2)

Semua hasil di `experiment-results-k2-kind/checks/` (*JSON* per cek). Indikatif: CPU laptop, satu mesin.

| # | Cek | Hasil | Tanggal | Bukti |
|---|---|---|---|---|
| 1 | Kueri kedatangan dan penyaring *handler* | **lolos** kedua layanan: laju terekam = laju k6, selisih maks 0,04% (*shipping*, 5 langkah 0,5–3 × C termasuk *shedding* 2/3 permintaan) dan 0,04% (*auth*, 0,5–2 × C); *handler* yang terlihat hanya `/auth/login`, `/auth/me` atau `/shipping/quotes` ditambah `/metrics`, `/ready`, `/health`, dan ketiganya tidak masuk deret kedatangan | 2026-10-21 | `check1-arrival-{ship,auth}.json`; juga setiap langkah *ladder* (2–200 req/s) |
| 2 | *Recording rule* sama untuk H2p, H3, K1 | **lolos**: satu grup `k2-autoscaling-signals`, interval 15 s, memuat `k2:http_requests_arrived:rate1m` dan `k2:container_cpu_usage_cores:rate1m_ready`; *adapter* membaca keduanya, KEDA membaca deret kedatangan yang sama; interval dan grup juga tercatat per *run* (`versions.json`, `prom_rule_group_*`) | 2026-10-21 | `check2-5-6-static.json` |
| 3 | (e′) H3 vs K1 per ronde | **lolos** kedua layanan: *shipping* 124/124 bacaan dalam satu evaluasi (95 identik, 29 tertinggal tepat satu evaluasi, lihat F5); *auth* 125/125 identik | 2026-10-21 | `check3-eprime-{ship,auth}.json` |
| 4 | (g) *Adapter* CPU H2p dan penyaring Ready | **lolos** kedua layanan setelah penyaring ditambah (F9): nilai *adapter* = deret Prometheus di dalam resolusi API 1 milisatuan (451 dan 267 pasangan); *pod* baru masuk deret H2p 63–91 s setelah Ready (≥ 60 s) | 2026-10-21 | `check4-h2p-{ship,auth}.json` |
| 5 | Memori *adapter* | **lolos** di kind: memori maksimum 28,3 MiB (*limit* 512 MiB) di semua ekspor, tanpa *restart*; diulang di klaster (DQ5) | 2026-10-21 (diulang setelah blok) | `check2-5-6-static.json` |
| 6 | HPA tanpa `tolerance`/`behavior` (termasuk buatan KEDA) | **lolos** di kind: tidak ada `behavior` (jadi tidak ada `tolerance`) di H2p, H3, dan HPA buatan KEDA (`keda-hpa-…-k1`) pada setiap *snapshot watcher*; API server tidak mengisi `behavior` bila objek tidak memuatnya; diulang di gerbang 1 pada versi GKE | 2026-10-21 (diulang setelah blok) | `check2-5-6-static.json` |

Pembacaan rasio pemicu pada 1,1 × L\* (masukan cek 7 di *ladder* GKE, hanya indikatif): *auth* H3 1,100, H2p 1,114 (di
dalam 1,10 ± 0,03). *Shipping* H3 1,100, H2p 1,82, tetapi cek ini berjalan bersamaan dengan cek *auth* di *node* `sut`
yang sama, dan CPU per permintaan *shipping* naik ±60% (0,098 → 0,155 *core* pada 22 req/s) dibanding *ladder* yang
berjalan sendiri. Ini artefak penjadwalan paralel di kind, tetapi juga bukti indikatif bahwa titik pemicu CPU bergeser
karena persaingan di dalam *node* (alasan langkah N-*pod* dan aturan ukuran `sut`, 19.3.1). Di kampanye hanya satu
layanan yang ada di `sut` (F8).

## 21.6 Fakta yang ditemukan di kind dan dokumentasi (2026-10-21)

| # | Fakta | Jenis | Tindakan | Status |
|---|---|---|---|---|
| F1 | *Job pre-auth* gagal karena *ConfigMap* skrip k6 belum diterapkan | *bug runner* | `apply_k6_configmaps()` di awal *pre-auth* | diperbaiki |
| F2 | WSL mati sendiri saat tidak ada proses, sehingga *container* kind berhenti dan *apiserver* menolak koneksi | lingkungan | proses `sleep infinity` sebagai penjaga; `.wslconfig` tidak diubah | diatasi |
| F3 | GKE: *pool* bawaan tidak dapat dinamai (tidak ada *flag*); labelnya selalu `cloud.google.com/gke-nodepool=default-pool` [F, referensi gcloud] | platform | semua *pool* diberi `--node-labels k2-pool=<pool>` dan *manifest* memilih `k2-pool`; *taint* `k2-pool=<pool>:NoSchedule` | diterapkan (Part 19 §19.3.8) |
| F4 | GKE: *auto-repair node* aktif secara bawaan untuk `UBUNTU_CONTAINERD` [F, referensi gcloud] | platform | **diputuskan 2026-10-22: dimatikan** (`--no-enable-autorepair`; DEC, pemilik mendelegasikan opsi yang direkomendasikan): sejalan dengan `--no-enable-autoupgrade`; *node* rusak = *run* gagal DQ dan sesi berhenti, bukan VM baru diam-diam | diputuskan (Part 19 §19.3.8) |
| F5 | KEDA 2.20.2 mengirim `time=time.Now().UTC().Format(time.RFC3339)` (resolusi detik) tanpa *cache* [F, `pkg/scalers/prometheus_scaler.go`]: bila kueri jatuh < 1 s setelah evaluasi aturan, K1 membaca nilai satu evaluasi sebelumnya; terlihat di cek 3 *shipping* (29 dari 124 *poll*, pada fase yang sama setiap 15 s) | mekanisme | masuk paket "mekanisme" E di lembar konstruk (jalur API); tidak disamakan | dicatat |
| F6 | *ClusterRole chart* Prometheus memberi `nodes/metrics`, bukan `nodes/proxy`, sehingga *scrape* cAdvisor lewat proksi API seperti K1 ditolak (403) | implementasi | *scrape* langsung ke kubelet `:10250/metrics/cadvisor` (bentuk bawaan *chart*); isi metrik sama | diperbaiki |
| F7 | `auth-db` memakai `emptyDir` (inventaris 19.3.8 hanya memuat PVC Prometheus); setelah `auth-db` dibuat ulang, tabel baru muncul lagi saat *auth-service* mulai (`create_all`), sehingga *pre-auth* ke *pod* lama gagal | implementasi | *runner* me-*restart* *pod auth* lama lalu mencoba sekali lagi (*login-first* mendaftarkan ulang). Alternatif: PVC 5 GiB seperti K1 (biaya kecil, mengubah inventaris) | **diputuskan 2026-10-22: tetap `emptyDir` + percobaan ulang** (inventaris 19.3.8 tidak berubah; DEC, didelegasikan) |
| F8 | Urutan Part 19 §19.3.10 "hapus *Deployment* lama, *pre-auth*" tidak dapat dijalankan apa adanya karena *pre-auth* membutuhkan *pod auth*; di K1 layanan lain juga di-*reset* | teks desain | *pre-auth* ke *pod* lama tepat sebelum dihapus (*run* pertama: B1 pemanasan); layanan lain keluar dari `sut` setiap *reset* | diterapkan (Part 19 §19.3.10) |
| F9 | Penyaring H2p `min_over_time(kube_pod_status_ready{condition="true"}[1m]) == 1` meloloskan *pod* baru 53–59 s setelah Ready (deret KSM *pod* baru lebih muda dari 1 menit) | teks desain | ditambah `time() − kube_pod_status_ready_time ≥ 60` (metrik KSM 2.20 berstatus EXPERIMENTAL [F, dokumentasi KSM]); hasilnya 63–91 s | diterapkan (Part 19 §19.3.1) |
| F10 | b_perlu pada r = 3,0 = 11 (daya 0,803 pada 400.000 ulangan, tiga *seed*), bukan 12 | hitungan | tabel 19.3.7 dikoreksi; skrip aturan b memakai 200.000 ulangan | diterapkan |
| F11 | Ukuran uji maksimum S *shipping spike* 0,0297–0,0300 pada 200.000 ulangan (kriteria ≤ 0,03; margin ≈ 0); 0,029 di 19.4.8 berasal dari 20.000 ulangan | hitungan | keputusan tetap (Wilcoxon); pilot makin penting untuk bentuk sebaran | dicatat (Part 19 §19.4.8) |
| F12 | CPU per permintaan *auth* di kind ±4,9 ms (C_SLO 80 req/s pada 500m) vs ±40 ms di AKS K1 (C_SLO 6–8 req/s); CPU dasar 10m vs 52–64m. *Login* K1 pada beban rendah ±22 ms (median), konsisten dengan *bcrypt rounds* 6 seperti kode sekarang, jadi bukan *hash* lama; penyebab selisih belum diketahui [BD] | indikatif | angka keputusan dari *ladder* GKE; bila *auth* di GKE juga murah, C_SLO, λp, dan VU k6 jauh lebih besar dari K1 (cek ukuran `load` dan `sut` di *ladder*) | terbuka (gerbang 1–2) |
| F13 | *Auth* satu *pod* (500m, K = 22) mengalami keruntuhan *goodput* metastabil pada 150 req/s (99% gagal) sementara penghitung, *scrape*, dan *probe* masih bekerja; penghitung baru buta pada 200 req/s. Definisi λ_runtuh 19.3.3 (buta) memberi 200, sehingga λp = 0,8 × λ_runtuh dapat melewati titik runtuh *goodput* | konstruk | dicatat untuk lembar konstruk | **dibuka ulang 2026-10-22 (Part 19 v0.8.3, tinjauan independen K-1 b):** λ_runtuh = min(buta, runtuh *goodput*, transien B1); keputusan "aturan tetap" sebelumnya diganti; bukti mekanisme di 21.12 |
| F14 | *Shipping* W = 10: CPU pada C 115m ≪ 500m; saat kelebihan beban CPU datar 130–190m sementara laju kedatangan naik; penghitung tepat sampai 75 req/s (3 × C) | indikatif | premis "dibatasi slot" terindikasi | dicatat |
| F15 | Templat k6 K2 belum punya env `STEPS`; pembersihan *Job* k6 menghapus *Job* layanan lain; *thread watcher* tidak berhenti bila *run* gagal di tengah; dua ABORT berturut-turut tidak menghentikan sesi | *bug* | diperbaiki | diperbaiki |
| F16 | Di bawah kelebihan beban, peringatan "Request Failed" k6 membuat kubelet me-*rotate* *log container*, sehingga baris `SCENARIO_START` (t0 semua analisis) hilang dari `kubectl logs` | implementasi | k6 menulis *log* ke `/results/k6.log` (`--log-output=file=`, didukung k6 0.46.0) yang diambil bersama data mentah; *fallback* t0 = mulai permintaan pertama (iterasi pertama *arrival-rate* berada di t = 0 skenario) | diperbaiki |
| F17 | Kueri ekspor `up` memakai label `job="ecommerce-services"`, padahal *relabel* menjadikan `job` = nama aplikasi | *bug* ekspor | `up{job="<layanan>"}` | diperbaiki |
| F18 | Custom Metrics API mengembalikan *quantity* milisatuan ("1m"), jadi resolusi bacaan H2p/H3 = 0,001 | platform | dicatat; berlaku sama untuk H2p dan H3 | dicatat |
| F19 | **Kebutaan awal jalur *adapter* yang berkorelasi dengan perlakuan.** Selama *reset* tidak ada deret layanan sama sekali, sehingga *relist prometheus-adapter* (`--metrics-relist-interval=1m`, bawaan *chart* 5.3.0 [F, nilai *chart* dan argumen *pod*]) menghapus nama metrik dari Custom Metrics API; HPA baru menerima 404 sampai *relist* berikutnya setelah deret muncul lagi. Terukur di blok kind 2026-10-21: H3 *shipping* 3 × 404 (±45 s), H2p *shipping* 5 × 404 (±75 s), H2p *auth* 6 × 404 (±90 s); deret H2p sendiri baru ada 61–69 s setelah Ready (penyaring F9 + evaluasi), dan `ScalingActive=True` baru 96–111 s setelah Ready, sedangkan k6 mulai ±96 s setelah Ready → *run* H2p *auth spike* gagal DQ3 (tidak aktif 11 s pertama pemanasan); K1 tidak terdampak (KEDA bertanya langsung ke Prometheus). Turunan `STABILIZE_WAIT` 90 s (≥ 60 + 15 s, 19.3.10) tidak memuat penyaring Ready 60 s maupun *relist*. Setelah nama metrik terdaftar, *pod* baru saat *scale-up* langsung terbaca (cek 3) | teks desain (bertentangan dengan turunan 19.3.10) | **keputusan pemilik**, opsi: (A) *relist* 15 s (= interval *scrape*; dokumentasi *adapter*: tidak lebih kecil dari interval *scrape*) **dan** `STABILIZE_WAIT` 120 s (B-rumus: 60 s penyaring + 15 s evaluasi + 15 s *relist* + 15 s *sync* HPA = 105 s, dibulatkan ke kelipatan 15 s berikutnya; +30 s per *run*); (B) DQ3 dibaca "`ScalingActive=True` saat *onset*" (tanpa biaya; H2p buta sebagian pemanasan, saat λ0 di bawah pemicu); (C) hanya `STABILIZE_WAIT` 150 s dengan *relist* 1 m (+60 s per *run*). Rekomendasi: (A) — menutup penyebabnya, biaya ±10 menit per 20 *run*. *Relist* juga masuk register sebagai parameter jalur *adapter* | **diputuskan pemilik 2026-10-21: (A)**; diterapkan di `prometheus-adapter-values.yaml` dan konfigurasi sesi; diverifikasi di sesi KIND2 (21.6.1) |
| F20 | **Asimetri saat penghitung buta.** KEDA Prometheus *scaler*: `ignoreNullValues` bawaan `true` ("empty value lists from Prometheus are ignored" [F, dokumentasi KEDA 2.20]) → bila deret kedatangan kosong (*pod* runtuh, *scrape* gagal), K1 membaca **0**; jalur *adapter* (H3) membaca "tanpa metrik" (*pod missing*). Terlihat di kind: K1 *auth spike* membaca 9,6 → 16 → 26,8 req/s lalu 0 selama lonjakan dan tidak pernah menskalakan (fraksi buruk 0,996), sedangkan H3 sempat membaca sebelum buta dan naik ke 3 *pod* | mekanisme / konfigurasi | aturan r (λp ≤ 0,8 × λ_runtuh) seharusnya mencegah keadaan buta; bila tetap terjadi, perlakuannya berbeda per jalur. Opsi untuk pemilik: `ignoreNullValues: "false"` eksplisit di ScaledObject (buta → galat di kedua jalur), atau dibiarkan bawaan dan ditulis sebagai bagian paket "mekanisme". Rekomendasi: eksplisit `false` (kesetaraan perlakuan saat buta; tidak mengubah apa pun selama tidak buta) | **diputuskan 2026-10-22: `ignoreNullValues: "false"`** di `templates/k1.yaml` (DEC, didelegasikan); diverifikasi di kind (21.6.2) |
| F21 | **K belum dikonvergensikan di kind.** *Ladder* kind memakai K putaran 1 = nilai K1 (22), sedangkan konfigurasi blok memakai K = C_SLO × SLO = 80 tanpa putaran konfirmasi. Dengan K = 80, *auth* B2 (2 *pod*, 76 req/s per *pod* < C_SLO 80) tetap runtuh metastabil (fraksi buruk 0,945, 74% gagal), dan satu *pod* pada λp = 152 menjadi buta lebih cepat (F20). Keruntuhan itu dipicu lonjakan: B2 *auth* yang sama pada pola *gradual* memberi fraksi buruk 0,000 | prosedur kind (bukan desain) | menunjukkan mengapa putaran konfirmasi dan kriteria terima K (19.3.3: *goodput* bertahan ≥ C_SLO di atas C_SLO pada K final) diperlukan; data *auth spike* kind karena itu degeneratif dan hanya menguji *pipeline* | dicatat |
| F23 | **Efek samping opsi (A) F19.** `--metrics-max-age` *prometheus-adapter* bawaannya sama dengan interval *relist* [F, `cmd/adapter/adapter.go` v0.12.0]; dengan *relist* 15 s jendela penemuan deret = interval evaluasi aturan (15 s), sehingga pada fase *timer* yang tidak beruntung setiap *relist* tidak melihat sampel dan metrik "not found" terus-menerus. Terlihat di uji negatif B (2026-10-22, setelah *adapter* di-*restart* oleh uji A): H3 tidak aktif dari k6 t = 25 s sampai 690 s padahal deretnya ada di Prometheus; di semua *run* KIND2 tidak terjadi (fase lain) | implementasi (A) | `extraArguments: [--metrics-max-age=1m]` (B-rumus: harus > interval evaluasi 15 s; 1 menit = jendela efektif sebelum (A)); *relist* tetap 15 s, jadi penemuan setelah *reset* tetap ≤ 15 s; DEC didelegasikan 2026-10-22; diverifikasi (21.6.2) | diterapkan |
| F24 | DQ4 hanya mengizinkan *pod* milik *DaemonSet*; di GKE `kube-proxy` berjalan sebagai *static (mirror) pod* yang pemiliknya *Node*, sehingga akan salah ditandai sebagai *pod* asing | *bug* DQ (ditemukan saat menyiapkan GKE, bukan terlihat di kind) | DQ4 menerima pemilik `DaemonSet` atau `Node` untuk awalan nama yang diizinkan; uji DQ tetap lolos | diperbaiki |
| F25 | `helm list` melaporkan `app_version` bawaan *chart* (Prometheus v3.15.0), padahal *image* yang berjalan v3.13.4 (ditimpa lewat `server.image.tag`) | pencatatan versi | versi komponen dibaca dari *image* dan *digest* setiap *pod* dan dari `prometheus_build_info` (`versions.json`), bukan dari `helm list`; relevan untuk daftar periksa gerbang 7 | dicatat |
| F26 | Perbaikan implementasi kecil: `run-campaign-vm.sh` menganggap rencana selesai sebelum *run* ulang (`-a2`) di blok terakhir dijalankan; `report` diam-diam memakai r = 2,0 bila r kosong; kunci blok di analisis tidak memuat sesi (nomor blok berulang di setiap sesi); *seed* rencana tidak ada di metadata per *run*; cek 5 menghitung *restart adapter* yang sengaja disuntikkan | *bug* | *loop* memakai kode keluar *runner* (0 selesai, 3 berhenti); `report` berhenti dengan galat bila r kosong, dan `testable` kosong di GKE berarti "tidak dapat diuji" sampai diisi; kunci = sesi + blok; `plan_seed` di setiap *run*; cek 5 melewati *run* injeksi | diperbaiki |
| F22 | `pctl` analisis K2 memakai `np.percentile` langsung pada larik berisi +∞ (kegagalan), yang menghasilkan `nan` bila ≥ 2 nilai teratas tak hingga, sehingga p95 dan O1 (*bin* 10 s) salah bila kegagalan ≥ 5% | *bug* analisis | diganti aturan K1 (*sentinel*: persentil yang masuk ke kegagalan = +∞), uji regresi ditambah, *cache* keluaran diberi versi | diperbaiki |

### 21.6.1 Verifikasi keputusan F19 (A) di sesi KIND2

Kovariat baru per *run*: saat HPA pertama kali `ScalingActive=True`, dihitung dari mulai k6 (negatif = sudah aktif sebelum
pemanasan; `k2_analysis.py`, Tabel 4.12).

| Sesi | *Relist adapter* / STABILIZE | K1 | H3 | H2p |
|---|---|---|---|---|
| KIND1 (*spike*) | 1 menit / 90 s | −77,8; −91,5 s | −36,7; −45,4 s | −3,9; **+11,4 (gagal DQ3)**; −7,4 s |
| KIND2 (*gradual*) | 15 s / 120 s | −104,3; −113,8 s | −92,8; −95,3 s | −45,7; −50,5 s |

Dengan (A), jalur *adapter* sudah aktif jauh sebelum pemanasan; selisih urutan K1 < H3 < H2p tetap ada (penyaring Ready
H2p 60 s adalah bagian konstruk, 19.3.1), tetapi tidak lagi masuk ke jendela k6.

### 21.6.2 Verifikasi keputusan 2026-10-22 (F20, F23)

| *Run* tunggal | Konfigurasi | Tujuan | Hasil |
|---|---|---|---|
| `dqneg-c` | H3 *shipping spike*, M = 2 | DQ7 *live* + `metrics-max-age` 1m | hanya DQ7 gagal; 0 *snapshot* HPA nonaktif |
| `dqneg-d` | H3 *shipping spike*, λ0 = 30 | DQ3 *live* + skenario uji B yang sebelumnya kehilangan metrik | hanya DQ3 gagal (penskalaan sebelum *onset*); 0 *snapshot* nonaktif |
| `verify-f20` | K1 *shipping spike*, `ignoreNullValues: "false"` | ScaledObject diterima, K1 tetap menskalakan normal | DQ lolos, naik ke 3 *pod*, fraksi buruk 0,101 (KIND1: 0,077) |

Catatan: `useCachedMetrics: false` tidak muncul di objek ScaledObject yang dibaca kembali (nilai `false` = bawaan, tidak
disimpan), sehingga bukti nilainya adalah *manifest* dan dokumentasi KEDA.

## 21.7 Angka indikatif dari *ladder* kind (BUKAN angka keputusan)

*Ladder* satu *pod*, langkah 2 menit, jeda 30 s, 30 s pertama tiap langkah dibuang; `CARRIER_DELAY_SCALE` 0,55. K pada
*ladder* = nilai K1 (22 *auth*, 48 *shipping*) sebagai putaran pertama; putaran konfirmasi K tidak dijalankan di kind.

| Besaran | *Shipping* (W = 10) | *Auth* | Aturan |
|---|---|---|---|
| p95 bawaan pada laju rendah | 507–511 ms (2 req/s) | 15–19 ms | target *shipping* 0,5 × SLO = 500 ms (19.3.5) |
| C_SLO (1 *pod*, 500m) | 25 req/s | 80 req/s | p95 ≤ 1.000 ms, *error* ≤ 1% |
| Plato *goodput* 500m / 1000m | 25,7 / 25,7 | 91,9 / 176,3 | — |
| Rasio plato 1000m / 500m (cek c) | **1,00 → dibatasi slot** | **1,92 → dibatasi CPU** | ≥ 1,5 = dibatasi CPU (19.3.5 c) |
| CPU pada C | 115m | 392m | — |
| λ_runtuh (penghitung/*scrape*/*probe* buta) | > 60 (tidak tercapai; batas bawah) | 200 (runtuh *goodput* 150, F13) | 19.3.3 |
| r = ⌊0,8 × min(λ_runtuh / C)⌋ ke 0,1 | 1,9 (dibatasi batas bawah *shipping*) | | 19.3.3 |
| L\* = 0,8 × C; T_CPU = CPU(1,1 L\*) / 1,1 | 20 req/s; 89m | 64 req/s; 322m | 19.3.1 |
| λ0 = 0,2 × C; λp = r × C; K = C × SLO | 5,0; 47,5; 25 | 16,0; 152; 80 | 19.3.3 |
| Syarat informativitas min(⌈r/f⌉, 4) vs min(⌈CPU₁(λp)/T_CPU⌉, 4) | 3 vs 2 → informatif | 3 vs 2 → informatif | 19.3.3 |
| δ_min(r) | 0,017 | | 19.3.7 |

Angka ini dipakai hanya untuk mengonfigurasi blok kind (`experiment-results-k2-kind/k2-config.json`); B2 N = 2 = ⌈r⌉
adalah DEC kind karena langkah N-*pod* tidak dijalankan di kind.

## 21.8 DQ1–DQ7 otomatis dan uji negatifnya

`scripts/k2/k2_dq.py` dijalankan *runner* setelah setiap *run* (`dq.json`); aturannya persis 19.3.11. Uji negatif ada
dua lapis: (1) uji unit dengan direktori *run* sintetis, satu cacat per aturan, yang harus menggagalkan tepat aturannya
sendiri (`scripts/k2/tests/test_k2_dq.py`, 13 uji, semua lolos); (2) injeksi cacat di klaster kind lewat
`k2_runner.py single --inject …` (hanya untuk uji, tidak tersedia di `run`).

| DQ | Cacat yang disuntikkan (uji unit) | Injeksi *live* di kind | Hasil |
|---|---|---|---|
| DQ1 | data mentah terpotong; *exit code* k6 ≠ 0 | — (unit saja: merusak berkas di dalam *container* k6 sama dengan uji unit, dan *pod* k6 yang dihentikan membuat *run* ABORT, yang juga diulang) | tertangkap (unit) |
| DQ2 | 3 `dropped_iterations` | `vu_factor=0.02` (VU terlalu sedikit) | **tertangkap** (uji A: 17.027 iterasi hilang) |
| DQ3 | penskalaan sebelum *onset*; `ScalingActive=False` sebelum *onset* | `base_rate=30` (> L\* = 20) pada H3 | **tertangkap** (uji D: replika 2 dan *desired* 2 sebelum *onset*); juga tertangkap secara alami di KIND1 (H2p *auth*, F19) dan di uji B (`ScalingActive=False`, F23) |
| DQ4 | *pod* asing di `sut`; *pod* uji di luar `sut` | *pod* tidur ber-*toleration* `sut` pada k6 t ≈ 240 s | **tertangkap** (uji A: `default/k2-dq4-foreign`) |
| DQ5 | *restart* Prometheus; KEDA dibuat ulang (UID baru) | `rollout restart` *prometheus-adapter* pada k6 t ≈ 240 s | **tertangkap** (uji A: *pod adapter* lama hilang, baru muncul) |
| DQ6 | satu *pod* Ready ≥ 60 s dengan 10% laju *pod* lain | — (unit saja; *connection pinning* tidak dapat dibuat sengaja dengan `noConnectionReuse`) | tertangkap (unit); di semua *run* kind porsi minimum per *pod* ≥ 0,98 |
| DQ7 | `ScalingLimited/TooManyReplicas`; *pod* uji `PodScheduled=False` | M = 2 pada H3 | **tertangkap** (uji C: 110 *snapshot* `TooManyReplicas`, hanya DQ7 yang gagal) |
| bukan eksklusi | `ScalingLimited/ScaleUpLimit` tidak menggagalkan DQ apa pun | — | lolos (uji unit) |

Aturan henti sesi (19.3.11) juga diuji unit: DQ yang sama gagal dua kali berturut-turut, DQ7, dan sesi bersih; model CPU
per *node* dibandingkan dengan `cpu-reference.json` (dibuat dari *run* pertama sesi); pergeseran B2 memakai median B2
sebelumnya dan σ = max(SD B2 K1, SD B2 sebelumnya) dengan SD B2 K1 dari pengambil data K1 (21.9.2).

## 21.9 Analisis dan skrip simulasi

### 21.9.1 Statistik beku dan ujinya

`scripts/k2/k2_stats.py` mengimplementasikan persis 19.4.8: Wilcoxon *signed-rank* eksak (selisih nol dibuang,
*midrank* untuk ikatan; distribusi nol eksak lewat pemrograman dinamis atas *midrank* ganda, setara enumerasi 2ⁿ
pembalikan tanda untuk n berapa pun), estimasi Hodges–Lehmann dengan interval eksak 95%, uji tanda eksak dengan
interval statistik urutan (uji sekunder *gradual*), lima tingkat putusan pada δ_min, ½ × dan 2 × δ_min, bacaan *auth*,
bacaan Hipotesis 2 (S vs |E|), putusan Hipotesis 1 dan 2, dan A12. Uji (`tests/test_k2_stats.py`, 9 uji, lolos):
p eksak sama dengan `scipy.stats.wilcoxon(method="exact")` (n = 6–15, selisih < 10⁻¹²), sama dengan enumerasi penuh
saat ada ikatan dan nol, aturan p minimum (n = 5 tidak dapat diputuskan, n = 6 → p = 1/64), interval HL n = 10 =
rata-rata Walsh ke-9 dan ke-47 (Hollander & Wolfe), uji tanda = `scipy.stats.binomtest`, cakupan HL ±0,95.
`tests/test_k2_analysis.py` menjalankan seluruh laporan pada kampanye sintetis b = 10 dengan efek yang diketahui (S
*shipping* = +0,05 → "didukung (bermakna)"; S *auth* = 0 → "kompetitif"; Hipotesis 1 dan 2 "didukung"; *gradual* memakai
uji tanda) dan memeriksa semua tabel dan gambar.

### 21.9.2 Skrip simulasi (kriteria C6)

| Cek 19.12.2 | Perintah | Hasil 2026-10-21 |
|---|---|---|
| pengambil data K1 | `k2_sim.py k1-proxy` | mereproduksi Part 19: SD selisih berpasangan H2 − H3 *spike* 0,0238 (*shipping*) / 0,0333 (*auth*); tak berpasangan 0,0312 / 0,0353; fraksi buruk B2 *auth spike* 0,041, *gradual* 0,030; SD B2 per strata untuk aturan pergeseran B2 |
| 13–14 ukuran uji dan cakupan | `k2_sim.py sizecov --reps 200000` | lihat F11: S *shipping spike* maks 0,0297–0,0300 (≤ 0,03), S *shipping gradual* 0,033–0,034 (> 0,03 → uji tanda, sesuai keputusan 2026-10-20), cakupan minimum 0,938 (≥ 0,93) |
| 15 bacaan palsu "sinyal > mekanisme" | `k2_sim.py falsepos` | ≤ 0,4% pada b = 10 untuk S = \|E\| ∈ {0; 0,01; 0,02; 0,03; 0,05} (dilaporkan, bukan kriteria) |
| 16 aturan b | `k2_sim.py power [--r …] [--b-max N \| --budget A F c h] [--b-calendar N]` | tabel daya 19.3.7 direproduksi (r = 1,8/2,0/2,5/4,0 → b_perlu 22/18/13/10; r = 3,0 → 11, F10); b = min(max(10, b_perlu), b_max), efek terkecil yang terdeteksi dihitung bila b dibatasi b_max; angka anggaran privat hanya lewat baris perintah, tidak pernah ditulis ke repo |

### 21.9.3 Draf tabel dan gambar BAB 4 dari data kind (kriteria C5)

Keluaran di `experiment-results-k2-kind/analysis/` (`tables.md`, `results.json`, `figures/`), semuanya berlabel "DATA KIND -
BUKAN DATA TESIS". Data: 21 *run* blok (KIND1: *shipping spike*, *auth spike* + 1 *run* ulang; KIND2: *shipping gradual*,
*auth gradual*), 1.023–1.086 s per *run*; 6 *run* tunggal untuk uji negatif dan verifikasi tidak masuk laporan.

| Keluaran | Isi | Catatan kind |
|---|---|---|
| Tabel 4.1 | inventaris *run* dan DQ per sel | satu *run* ulang (H2p *auth spike*, DQ3) |
| Tabel 4.2 | fraksi permintaan buruk per konfigurasi dan strata | n = 1 per sel |
| Tabel 4.3–4.4 | uji konfirmatori (Wilcoxon eksak) dan sekunder (uji tanda) S *shipping*, dengan tingkat pada δ_min, ½ ×, 2 × | n = 1 → "tidak dapat diputuskan" (aturan p minimum, benar) |
| Tabel 4.5 | bacaan S *auth* | "tidak dapat disimpulkan" (interval tak hingga) |
| Tabel 4.6–4.7 | Hipotesis 2 (S vs \|E\|) dan putusan Hipotesis 1–2 | "tidak tegas" / "tidak dapat disimpulkan" |
| Tabel 4.8 | O1 gagal/lambat, p95, replika-detik, CPU-detik, *pod* baru pertama, replika maks, `ScaleUpLimit` | contoh mekanisme: H2p *shipping spike* naik ke 6 *pod* (CPU memuat biaya menolak), H3/K1 ke 3 = ⌈λp/L\*⌉ |
| Tabel 4.9 | RQ3 deskriptif: *autoscaler* − B2 | — |
| Tabel 4.10 | sensitivitas: percobaan pertama, SLO 1.500 ms, korelasi residu *lag*-1, Mann–Whitney/A12 | — |
| Tabel 4.11–4.12 | *run* ulang per sel/DQ; kovariat per *run* (fase HPA, `ScalingActive` sejak mulai k6, tunda, k6, dependensi, *steal*) | — |
| Gambar 4.1 | fraksi buruk per konfigurasi (titik = blok, garis = median) | — |
| Gambar 4.2 | S dan E per strata dengan HL, interval 95%, garis δ_min, ½ ×, 2 × | — |
| Gambar 4.3 | replika per konfigurasi (*small multiples*) per strata | — |
| Gambar 4.4 | sinyal yang dibaca HPA di sekitar *onset* (CPU H2p vs laju H3) | — |

Data *auth spike* kind degeneratif (B1, B2, K1 ≥ 0,94 buruk) karena K belum dikonvergensikan (F21) dan K1 membaca 0 saat
penghitung buta (F20, sebelum `ignoreNullValues: "false"`); data ini hanya menguji *pipeline*. Palet gambar: slot 1–5
palet referensi *dataviz* (validator: lolos, kontras < 3:1 untuk tiga slot ditebus dengan bentuk penanda per konfigurasi,
label langsung, dan tabel).

## 21.10 *Manifest* dan skrip untuk GKE (kriteria C8)

- *Image* dari Artifact Registry dengan *digest*: `scripts/k2/gke/build-push.sh` membangun ketiga *image* dengan *tag* hash
  isi yang sama dengan kind, mendorongnya, lalu menulis `images.env` berisi `…@sha256:…`; *manifest* memakai
  `IfNotPresent` dan `scripts/k2/gke/prepull.sh` menarik semua *image* ke semua *node* lalu menghapus *DaemonSet*-nya
  (**diuji sungguhan di kind 2026-10-21**: 5 *node*, termasuk `sut` ber-*taint*).
- Label dan *toleration pool*: `k2-pool=<pool>` lewat `--node-labels`, *taint* `k2-pool=<pool>:NoSchedule` (F3); *manifest*
  dan nilai Helm yang sama dipakai di kind.
- KEDA dan *stack* metrik lewat Helm dengan versi terkunci: `scripts/k2/install-stack.sh` (sama untuk kind dan GKE).
- Klaster: `scripts/k2/gke/create-cluster.sh` (zonal, `--release-channel None`, versi statis, `--no-enable-autoupgrade`,
  `--no-enable-managed-prometheus`, `--logging SYSTEM --monitoring SYSTEM`, `--min-cpu-platform "AMD Milan"`,
  `--image-type UBUNTU_CONTAINERD`, `--num-nodes 1` per *pool*, disk *boot* bawaan); `scale-pools.sh up|down`;
  `runner-vm.sh create|bootstrap|copy` (e2-micro, pd-standard 20 GB); `run-campaign-vm.sh` (*resume*, arsip, turunkan
  *pool* ke 0).
- Konfigurasi sesi: `infrastructure/k2/k2-config.gke.example.json` (semua angka *ladder* `null`; daftar DaemonSet DQ4
  [BD] untuk gerbang 1).
- Tanpa perintah `az` di skrip K2 (diperiksa dengan `grep`). Semua skrip GKE *dry-run* secara bawaan (`K2_GKE_APPLY=1`
  untuk menjalankan); uji kering 2026-10-21: sintaks lolos dan perintah yang dicetak sesuai 19.3.8.

## 21.11 Yang tersisa sebelum gerbang 3 dicatat lolos, dan masukan untuk gerbang 1–2

1. **C7 — *commit*** — dilakukan 2026-10-22 atas permintaan pemilik (sebelumnya 2026-10-21: "jangan commit dulu"). Yang di-*commit*: Part 19 v0.8.2 dengan
   catatan gerbang 3, Part 21, indeks `thesis_blueprint.md`, `scripts/k2/`, `infrastructure/k2/`, *bulkhead* + uji di
   `shipping-rate-service`, dan baris `.gitignore` untuk `scripts/k2/gke/gke.env`. Data kind
   (`experiment-results-k2-kind/`, ±1 GB dengan data mentah) bukan data tesis; usulan: tidak di-*commit* (atau hanya
   `analysis/`, `checks/*.json`, dan berkas konfigurasi sesi); **keputusan pemilik 2026-10-22: data kind tidak di-*commit***.
2. **Gerbang 1–2 dulu** (19.12.3 B). Masukan dari kind untuk lembar konstruk dan register: rasio cek (c) indikatif
   (*auth* 1,92, *shipping* 1,00), cek 1–6, F5 (KEDA terlambat ≤ 1 evaluasi), F12 (CPU *auth* kind ≪ AKS; penyebab [BD]),
   F13 (runtuh *goodput* sebelum buta), F18 (resolusi milisatuan), F21 (putaran konfirmasi K wajib), parameter baru jalur
   *adapter* (*relist* 15 s, `metrics-max-age` 1 m, F19/F23) dan `ignoreNullValues` (F20), resolusi laju k6 0,1 req/s,
   daftar DaemonSet DQ4 GKE [BD].
3. **Klaster kind** `k2` dihapus 2026-10-22 atas permintaan pemilik (`kind delete cluster --name k2`); penjaga WSL
   dihentikan. Dibuat ulang 2026-10-22 untuk verifikasi v0.8.3 (21.12). Untuk mengulang cek di kind (misalnya bila minor GKE ≠ 1.35): `scripts/k2/kind-up.sh` lalu urutan 21.4.
   *Image* Docker (`kindest/node`, *image* layanan) masih ada di WSL.


## 21.12 Perbaikan v0.8.3 dan verifikasi di kind (2026-10-22)

Tindak lanjut tinjauan independen atas Part 19 v0.8.2 dan hasil gerbang 3
([19-review-redteam-k1-diperbaiki-v0.8.2-gerbang3.md](19-review-redteam-k1-diperbaiki-v0.8.2-gerbang3.md), skor 6/10).
Keputusan pemilik 2026-10-22: opsi yang direkomendasikan untuk K-1 (a, b, d, e), K-2 (a, b, c), M-3, serta M-4 dan M-5.
Pemetaan lengkap: Part 19 §19.14. **Semua angka di bawah indikatif, bukan data tesis.**

**Kode dan uji.** `k2_stats.py` (bacaan besaran, arah S, aturan kalimat S_R, urutan putusan Hipotesis 1), `k2_analysis.py`
(`calibrate` baru dengan aturan semua ulangan, putaran K dan penjaga K final, dua sesi, sensor 6 × C_SLO, λ_runtuh tiga
batas, CPU₁(λp) interpolasi, g(N), keterulangan CPU; `pilot-rules`; S_R, kovariat baru; blok terputus dikeluarkan),
`k2_replay.py` (baru), `k2_dq.py` (DQ8, DQ9, *scope* henti, B2 = penanda), `k2_runner.py` (`transient`, `TRUNCATE
sessions`, versi awal, *thread executor*, blok terputus dan *carry-over*, acuan CPU dari *ladder*), `auth-service`
(`ASYNC_EXECUTOR_THREADS`), `scripts/k2/gke/` (jendela pemeliharaan, `--hpa-profile`, `maintenance-exclusion.sh` baru,
*bootstrap* VM, urutan *up* → *pre-pull* → *run*). `run_tests.py`: **35/35 lolos** (2026-10-22). Skrip GKE hanya diuji
kering; tidak ada perintah *cloud*.

**Verifikasi di kind** (klaster dibuat ulang 2026-10-22 dari kode baru, DIR `experiment-results-k2-kind/v083`; *image
auth* baru `k2-local/auth-service:479b36bcfa76`; konfigurasi sesi = konfigurasi kind gerbang 3: *auth* K = 80, λp = 152;
*shipping* K = 25, λp = 47,5, B2 N = 2):

| Fitur | Hasil | Status |
|---|---|---|
| `TRUNCATE sessions` saat *reset* (m-1) | jumlah baris sebelum *reset* tercatat (120 = *login pre-auth* pada DB baru) | berfungsi |
| *Thread executor* (m-2) | `os.cpu_count()` 24 di kind, `ASYNC_EXECUTOR_THREADS` = 12 terpasang dan tercatat | berfungsi |
| DQ8 versi awal = akhir (M-6) | v1.35.8 / v1.35.8 di kedua *run*; lolos | berfungsi |
| DQ9 tanpa `Pulling` (m-4) | tidak ada *event* `Pulling` (*image* sudah dimuat ke *node*); lolos | berfungsi |
| Transien B1 *auth* λ0 16 → λp 152, K = 80 (K-1 a) | fraksi buruk 0,983 (gagal 0,946, lambat 0,036, *shed* 0, `dropped_iterations` 0); *goodput* setelah 60 s 0,84 req/s ≪ C_SLO 80 → **gagal**, jadi pada aturan v0.8.3 152 menjadi batas (iii) λ_runtuh; antrean *accept* *pod* naik ke **810** koneksi (467 → 775 → ±760 selama tahan, kembali 0 setelah beban turun), `ListenOverflows` 0 (di bawah *backlog* 2048) | **K-1 terkonfirmasi dengan bukti langsung**: antrean tersembunyi berada di *backlog* TCP, di luar K |
| Transien B2 *shipping* N = 2, λ0 5 → λp 47,5, K = 25 (K-1 d) | fraksi buruk 0,0165 (lambat 0,0156, *shed* 0,0009), *goodput* setelah 60 s 45,3 req/s, antrean *accept* maks 1 | berfungsi; lantai belum terukur di kind (tidak ada *ladder* N *pod*), tetapi fraksi buruk < δ_min 0,0169 sehingga lolos untuk lantai berapa pun ≥ 0; tidak ada antrean tersembunyi pada layanan yang dibatasi slot |

**Fakta baru.**

| # | Fakta | Jenis | Tindakan | Status |
|---|---|---|---|---|
| F27 | *node-exporter* (`hostNetwork: true`, `--path.procfs=/host/proc`) membaca tabel TCP *namespace* jaringan *node*: di kind ia melihat *listener node* (mis. 10249) tetapi tidak melihat *socket* LISTEN :8006 milik *pod shipping*, sedangkan di dalam *pod* *socket* itu ada [F, kind 2026-10-22]. Jadi *collector* netstat *node-exporter* yang diusulkan tinjauan K-1 a tidak dapat membuktikan antrean *pod* | konstruk pengukuran | antrean *accept* dan `TcpExt` dibaca per *pod* lewat `kubectl exec … cat /proc/net/tcp* /proc/net/netstat` tiap ±6–7 s, hanya di langkah transien (tidak di kampanye) | diterapkan |
| F28 | Emulasi HPA `k2_replay.py` dengan deret satu *pod* terukur mereproduksi lintasan kind *shipping spike* 0–120 s setelah *onset*: H2p 1 → 2 → 3 berjarak 15 s, H3 langkah kedua 30–60 s kemudian (nyata: H2p +41/+56 s, H3 +53/+83 s). Dengan kurva *ladder* K = 48 saja urutannya terbalik (H2p 53 s, H3 43 s), karena CPU satu *pod* pada *run* (K = 25) ±2,8 × T_CPU, jauh di atas kurva *ladder* | validasi model | kurva harus dari K final (M-1 b) dan deret satu *pod* dari transien B1 | diterapkan |
| F29 | Kode HPA `groupPods`: *pod* berfase *Pending* **diabaikan**, *pod* *Running* belum Ready tanpa metrik dihitung 0 saat *scale-up*; di kind H2p tetap naik 2 → 3 dengan *pod* baru belum Ready karena rasio *pod* lama ±2,8 [F, kode `replica_calculator.go` dan data kind] | konstruk | dimodelkan di `k2_replay.py` (*pod Pending* ±2 s) | diterapkan |
| F30 | Analisis ulang data gerbang 3 dengan kode v0.8.3 (m-11): `calibrate` menolak menghitung λ_runtuh dan r karena K tidak konvergen (*ladder* K = 48 / 22, aturan memberi K = 25 / 80; putaran berikutnya diperlukan), sesuai F21; laporan dibuat dengan r = 1,9 dari konfigurasi sesi kind; tabel memuat S_R, arah S, dan kovariat baru | analisis | `experiment-results-k2-kind/analysis/` diperbarui (tidak di-*commit*) | selesai |
| F31 | Setelah WSL dimulai ulang, klaster kind hilang (`docker ps -a` kosong) walau *image* tetap ada; `kind-up.sh` membangunnya lagi dalam ±8 menit | lingkungan | penjaga `sleep infinity` dijalankan sebelum klaster dibuat | dicatat |

**Yang masih terbuka dari tinjauan** (tidak dapat diselesaikan tanpa *cloud*, dijadwalkan): kesegaran periode HPA dan
profil HPA di GKE (m-5), kapasitas VM e2-micro (m-3, hari pertama gerbang 4), `os.cpu_count()` di *pod* GKE (m-2,
gerbang 1), keterulangan CPU per permintaan antar-sesi (K-2 c, *ladder*), dan langkah transien di GKE (K-1 a). Tinjauan
ini bukan gerbang 6.
