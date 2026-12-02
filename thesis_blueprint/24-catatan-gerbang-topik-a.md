# Thesis Blueprint — Part 24: Catatan gerbang topik A (S-L1, S-L2) dan log kind

> Dibuat 2026-10-27/28 sebagai catatan gerbang bertanggal untuk desain topik A
> ([Part 23](23-topik-a-shedding-sinyal-v0.md) v0.5.1), meniru [Part 21](21-catatan-gerbang-k2.md). Isinya: perubahan kode
> §23.12 butir 4 (S-L1) dan hasil ujinya, *image* terkunci (R56), cek ulang kind §23.12 butir 5 (S-L2, bagian gerbang 3),
> angka kind indikatif, fakta baru, serta celah dan kontradiksi spesifikasi yang ditemukan.
>
> **Semua angka kind adalah indikatif dan bukan data tesis**: CPU laptop (Intel i7-13700HX di WSL 2), satu mesin untuk
> semua *pool*, kubelet melihat CPU *host* (Part 21 §21.1), dan pada *boot* WSL 2026-10-27/28 jam monotonik WSL tertinggal
> ±8% dari jam Windows (F-T1). Angka keputusan (C_SLO, K, P, L\*, T_CPU, λp, r, δ, b_perlu, rasio jenuh) tetap diukur di
> *ladder* GKE (Part 23 §23.8). Tidak ada perintah *cloud*, tidak ada biaya, tidak ada *push* *image*, tidak ada *commit*.
> Lingkup Part 23 tidak diubah (§23.1.1): semua yang di bawah adalah implementasi, pengisian angka dari aturan tertulis,
> atau fakta; tafsiran dan celah dicatat di 24.9 untuk dikonfirmasi pemilik.
>
> Label sama dengan Part 21/23: **B**, **B-konv**, **B-rumus**, **DEC**, **BB**; **[F]** fakta, **[H]** hitungan, **[P]**
> pendapat, **[BD]** belum diverifikasi.
>
> **2026-10-29: platform *cloud* topik A pindah dari GKE ke Amazon EKS** (keputusan pemilik; Part 23 v0.5.3 §23.1.2;
> catatan di 24.13). Di 24.0–24.12, "GKE" yang berarti platform *cloud* dibaca "EKS". Butir yang khusus GKE
> (`gke-metrics-agent`, profil HPA, Artifact Registry) tetap sebagai riwayat. S-L1 dan S-L2 tidak dibuka ulang (24.13.2).
>
> **2026-10-30: *ladder* EKS dijalankan sampai langkah 2b, lalu dihentikan pemilik** setelah kredit akun ternyata gugur.
> Klaster dihapus, dan pekerjaan berlanjut sebagai P1. Log, angka, dan deviasinya ada di 24.14.
>
> **2026-10-31: langkah 2–6 dijalankan di klaster baru pada akun AWS baru** (kredit berlaku). λp = 67,5 (r = 1,5) setelah
> R04, b_perlu = 36, cek 17/pemicu/6 lolos; CPU per permintaan *pod* ±40% lebih tinggi daripada 10-30 dengan sebab yang
> belum diketahui. Klaster dihapus. Log di 24.16; usulan gerbang 1–2 belum dicentang.
>
> **2026-11-01:** gerbang 1 lolos sesudah pemeriksaan ganda; register diisi angka *ladder* dan diperiksa ulang (gerbang 2
> menunggu b_max dan keputusan saran tinjauan); cek gerbang 3 tanpa klaster lolos (24.19).

## 24.0 Status syarat mulai *ladder* yang dikerjakan di sini

| # | Syarat (Part 23 §23.1.1) | Status | Tanggal | Bukti |
|---|---|---|---|---|
| S-L1 | Perubahan kode §23.12 butir 4 selesai, termasuk *image* terkunci; uji unit dan uji negatif lolos | **terpenuhi** | 2026-10-28 | 24.1–24.3: `run_tests.py` 55/55, uji layanan di *image* 17/17, regresi keluaran K2 identik; *image* `sha256:59e3d5a9…`, basis `python:3.11-slim@sha256:b7a9e5f6…`, `pip freeze` = `constraints.txt` |
| S-L2 | Cek ulang kind §23.12 butir 5 lolos dengan *image* yang sama dengan GKE | **terpenuhi** | 2026-10-28 | 24.5–24.7: ketujuh butir cek lolos dengan bukti; satu cacat kueri (F-T12) ditemukan dan diperbaiki di tengah sesi, lalu kedua konfigurasi dilayani-* lolos DQ dengan aturan baru |

Yang **tidak** termasuk S-L1/S-L2 dan tetap terbuka: S-L3–S-L6 (Part 23 §23.1.1) dan *digest registry* *image* (baru ada setelah
*push* di gerbang 1/7). Semua tafsiran dan celah 24.9 **sudah diputuskan pemilik 2026-10-28** (24.12). Status formal gerbang 3 topik A tetap TERBUKA sampai gerbang 1–2 lolos, seperti aturan Part 21 §21.0.

## 24.1 S-L1: perubahan kode §23.12 butir 4 (2026-10-27)

Semua perubahan adalah implementasi teks Part 23 v0.5.1; tidak ada konfigurasi, hipotesis, sinyal, atau aturan baru
(§23.1.1 butir 1). Pilihan implementasi yang menafsirkan teks ditandai **I-n** dan celah spesifikasi **G-n** (24.9).

| Butir §23.12 butir 4 | Implementasi | Uji |
|---|---|---|
| Penghitung `http_requests_received_total` di `AdmissionControlMiddleware`: naik untuk setiap permintaan HTTP non-*exempt* sebelum cek K dan juga saat K = 0 | `internal/middleware/admission_control.py`: dihitung tepat setelah cek `scope["type"] == "http"` dan pengecualian `EXEMPT_PREFIXES` (`/metrics`, `/health`, `/ready`), sebelum `max_inflight <= 0` dan sebelum cek K. Deret K2 (`http_requests_total`, `http_requests_shed_total`, `http_requests_inflight`) tidak berubah; jalur kode untuk K = 0 dan *exempt* sama dengan sebelumnya | `tests/test_admission_control.py`: jumlah sama untuk K = 0 dan K > 0 di bawah K; yang ditolak terhitung (diterima = dilayani + ditolak); `/metrics`, `/health`, `/ready` tidak terhitung, `/`, `/docs`, `/openapi.json`, `/shipping/quotes` terhitung; pesan *lifespan* tidak terhitung. `tests/test_metrics_port.py::test_received_counter_on_the_full_app`: pada aplikasi lengkap, `/`, `/docs`, `/openapi.json` dan 403 *gateway* terhitung (+4), *probe* dan `/metrics` tidak |
| `METRICS_PORT` (bawaan 0 = mati); bila > 0, `prometheus_client.start_http_server` saat *startup* | `app/metrics_server.py` (`start_metrics_server`, registri `REGISTRY` yang sama dengan Instrumentator) dipasang di `app/main.py` lewat `add_event_handler("startup", …)` | `tests/test_metrics_port.py`: nilai 0 (dan < 0) tidak membuka *thread* atau port LISTEN apa pun (dibandingkan dengan `/proc/net/tcp*`); bawaan *image* = 0; server *thread* adalah *daemon* dan melayani himpunan *metric family* yang sama dengan `/metrics` Instrumentator, dengan nilai `http_requests_received_total` yang sama |
| *Image* terkunci (R56) | `Dockerfile`: `FROM python:3.11-slim@sha256:b7a9e5f6…`; `constraints.txt` = `pip freeze` *image* K2 gerbang 3; `pip install -r requirements.txt -c constraints.txt`. `kind-up.sh` memeriksa `pip freeze` *image* baru = `constraints.txt` (gagal bila beda) dan menyimpan `pip-freeze-shipping-rate-service.txt`; `gke/build-push.sh` memberi *tag* dan mendorong *image* lokal yang sama (bukan *build* ulang) dan mencatat `_LOCAL_ID` | 24.2 |
| Prometheus, laju-mati-T: *relabel* `k2-metrics=thread` | `helm/prometheus-values.yaml`, job `ecommerce-services`: *pod* berlabel `k2-metrics=thread` di-*scrape* di port anotasi `k2-metrics-port`; *pod* lain tetap di port layanan; satu `containerPort` per *pod*, jadi satu target | kind 24.6 butir 1 |
| Aturan `k2:http_requests_received:rate1m` (grup `k2-autoscaling-signals`, 15 s) dan metrik *adapter* `k2_http_requests_received_per_second`; `k2:http_requests_served:rate1m` dipindah ke grup sinyal dengan metrik *adapter* `k2_http_requests_served_per_second`; aturan dan metrik K2 tetap | `helm/prometheus-values.yaml`, `helm/prometheus-adapter-values.yaml` (empat metrik). Aturan laju selesai diberi `or 0 × penghitung diterima` untuk *pod* yang belum menyelesaikan permintaan (F-T12, G-9) | kind: grup dan metrik terlihat (`checks/static-topik-a.json`); regresi K2 (24.3) |
| Templat `cpu.yaml` (Resource `AverageValue`, tanpa `behavior`), `h2p.yaml` apa adanya, varian H3 diterima/selesai, templat cek pemicu multi-metrik min = maks = 1 | `templates/cpu.yaml`, `h3-received.yaml`, `h3-served.yaml`, `trigger-check.yaml`; `deployment-shipping-rate-service.yaml` mendapat label `k2-metrics`, anotasi `k2-metrics-port`, env `METRICS_PORT` | `test_k2_topik_a.py` (render per konfigurasi); `kubectl apply --dry-run=server` keempat templat di kind (diterima) |
| `k2_runner.py`: delapan konfigurasi blok penuh (mati = 0, hidup = K), laju-mati-T (label + `METRICS_PORT`), dilayani-hidup, dilayani-mati; `make_plan` blok penuh, H3, λp2 (λp per blok), dilayani-mati di 3 blok penuh ber-*seed* | `k2lib.TOPIK_A`, `TOPIK_A_BLOCKS`; `config_max_inflight`, `deployment_yaml`, `autoscaler_yaml`, `autoscaler_objects(design)`; `make_plan_topik_a` + `served_off_blocks` (undian `campaign_seed` atas nomor blok penuh 1–10, sekali sebelum kampanye); subperintah `plan-topik-a`; *ladder* `--metrics-thread`, `--sample-accept-queue`; `transient --config b1-mati|b1-hidup`; `single --peak-rate`; ekspor topik A (deret diterima, penghitung mentah, `scrape_duration_seconds`); *watcher* tanpa ScaledObject bila tanpa KEDA. Perbaikan kecil: `max_inflight` 0 kini dicatat 0 di `metadata.json` (sebelumnya `0 or K`) | `test_k2_topik_a.py`: K per konfigurasi, port dan label, isi blok, penempatan dilayani-mati, keterulangan *seed*, blok terputus diulang utuh, λp2 per *run* |
| `k2_analysis.py`: RM1 Holm {H1, H1c, H2} dengan p_H1 = maks(p_H1a, p_TOST,H1b); RM2; RM4 bersyarat; `decision_level` dengan α langkah Holm; bacaan H1b empat tingkat dengan interval 1 − 2α; putusan H1; catatan lantai; δ_min(r); ½ × dan 2 × δ; kalimat 23.6; HL H3 per jenis blok; tabel deskriptif 23.5.6 A–B dengan R51 | modul baru `scripts/k2/k2_topik_a.py`; `k2_analysis.py` hanya meneruskan `ladder`/`calibrate`/`report` ke modul itu bila `"design": "topik-a"`; `k2_stats.decision_level(…, alpha)` (bawaan 0,025 = perilaku K2) | `test_k2_topik_a.py`: Holm (urutan, berhenti di langkah pertama yang gagal), TOST eksak, bacaan H1b (setara, terbantah, membantu kecil, tidak dapat disimpulkan; interval 97,5% pada α 0,0125), `decision_level` pada α Holm (n = 6 tidak dapat diputuskan pada 0,0083, n = 7 dapat), tiga skenario dengan jawaban diketahui (keduanya runtuh; *endpoint* terpisah menolong; laju membantu tanpa *shedding*), RM4 rasio ≥ 1, R51 (searah 0,125; campuran), laporan ujung ke ujung pada kampanye sintetis 10 + 7 + 3 blok |
| `run_outcomes`: status tiga komponen, dua T_cukup, komposisi, O1, *error rate*, *goodput*, replika-detik, g(N), umur *pod* saat *onset*, transisi Ready | `k2_topik_a.run_outcomes` (memanggil `k2_analysis.run_outcomes` K2 lalu menambah keluaran 23.5.5) | `test_run_outcomes_mechanism_outputs` (T_cukup tercapai/disensor, tak tersedia, buta, `up` = 0, NotReady, transisi, komposisi) |
| `calibrate`: P, ½ × P, λ_runtuh_hidup, λ_buta_mati, margin λp 1,25 (R03) dan R04, kriteria terima K (R11), C_SLO sampel gabungan (R08), toleransi pemicu per jalur (R18), r, δ, b_perlu, rasio jenuh 0,7 / 0,8 / 0,9 × C | `k2_topik_a.calibrate`, `pooled_rates`, `c_slo_pooled`, `plateau`, `first_bad`, `trigger_tolerances` | `test_calibrate_rules_on_synthetic_ladders`, `test_c_slo_pooled_sample_rule` |
| `transient_rows`: syarat R03 dengan jendela R59 | `k2_analysis.transient_rows(…, design)` + `k2_topik_a.transient_extras` (`up`, Ready, penghitung diterima / laju k6 pada k6 t 190–540 s) | lewat `calibrate` (uji di atas) dan kind 24.5 |
| `k2_checks.py`: cek pemicu multi-metrik | `trigger` (satu HPA, min = maks = 1, 3 ulangan pada 1,1 × L\*), ditambah `received` (penghitung, hitungan persis) dan `static-a` (grup aturan, metrik *adapter*, tanpa `behavior`, satu target per *pod*, `up` laju-mati-T vs laju-mati) | kind 24.6 |
| `k2_dq.py`: DQ6 hanya konfigurasi hidup dan membaca deret diterima; DQ5 tanpa KEDA dan *auth-db*; DQ7 untuk batas eksplisit R58; uji negatif | `evaluate_run` memilih aturan menurut `design`; `dq6(…, export, evaluate)`, `dq5(…, design)`, `dq7(…, explicit_limit)` (kunci konfigurasi `max_replicas_explicit_limit`) | `test_k2_topik_a.py`: DQ6 gagal hanya pada konfigurasi hidup dengan porsi rendah, konfigurasi mati melaporkan porsi sebagai keluaran; DQ5 tanpa KEDA/*auth-db*, *restart* Prometheus tetap gagal; DQ7 `TooManyReplicas` = keluaran hanya dengan batas eksplisit, *Pending* tetap gagal; DQ3 untuk HPA topik A; kegagalan setelah *onset* bukan eksklusi |
| *Stack* kind/GKE | `install-stack.sh`/`kind-up.sh`/`gke/build-push.sh`/`gke/prepull.sh` dengan `K2_DESIGN=topik-a`: tanpa *image auth*, KEDA, *auth-db*; *metrics-server* hanya di kind (24.4); contoh konfigurasi `infrastructure/k2/k2-config.topik-a.gke.example.json` | `bash -n` kelima skrip; uji kering `build-push.sh` mencetak `docker tag` *image* kind (bukan `docker build`) |

## 24.2 *Image* terkunci (R56)

| Butir | Nilai | Dasar |
|---|---|---|
| *Base image* | `python:3.11-slim@sha256:b7a9e5f6a93d6d4a31f129bbd4bdee69efccb6ded0fb230d78aafaf37af98377` (dibuat 2026-10-21, Python 3.11.17, Debian trixie, glibc 2.41) | **B-konv (kontinuitas K2)**: keempat lapisnya identik dengan basis *image* K2 gerbang 3 `k2-local/shipping-rate-service:bb7b6357d63c` (dibandingkan `RootFS.Layers`, 2026-10-27) [F] |
| *Constraints* | `backend/services/shipping-rate-service/constraints.txt` = `pip freeze` *image* K2 gerbang 3 (26 paket) | **B-konv**: *runtime* yang sudah lolos gerbang 3 K2; *rebuild* bebas akan mengambil versi terbaru dan berbeda antara kind dan GKE (alternatif yang ditolak R56) |
| `pip freeze` *image* baru | sama persis dengan `constraints.txt`: annotated-types 0.8.0, anyio 4.15.1, certifi 2026.10.19, click 8.5.0, fastapi 0.109.0, h11 0.16.0, httpcore 1.0.9, httptools 0.9.0, httpx 0.26.0, idna 3.20, packaging 26.3, prometheus-fastapi-instrumentator 6.1.0, prometheus_client 0.26.0, pydantic 2.5.3, pydantic-settings 2.1.0, pydantic_core 2.14.6, python-dotenv 1.2.4, python-multipart 0.0.6, PyYAML 6.0.1, sniffio 1.3.1, starlette 0.35.1, typing_extensions 4.16.0, uvicorn 0.27.0, uvloop 0.23.0, watchfiles 1.3.0, websockets 17.3; pip 24.0 | diperiksa otomatis oleh `kind-up.sh`; salinan di `experiment-results-topik-a-kind/pip-freeze-shipping-rate-service.txt` [F] |
| *Image* | `k2-local/shipping-rate-service:783d7d3a9b33`, ID `sha256:59e3d5a9d54bbba20a4a936944d1f03a875ed3e28c028e90dc36f670c1da606a` (Docker 29.9.2, *containerd image store*: ID = *digest* indeks lokal) | satu *build*, dimuat ke kind (dua klaster, 24.5) dan dipakai `gke/build-push.sh` apa adanya; *digest registry* baru ada setelah *push* di gerbang 1/7 dan dibandingkan dengan ID ini [BD sampai *push*] |
| Uji di dalam *image* | `scripts/k2/test-service-image.sh`: **17/17 lolos** (2026-10-27): `test_admission_control.py` 8, `test_bulkhead.py` 5, `test_metrics_port.py` 4 | uji berjalan pada himpunan dependensi yang sama dengan eksperimen |
| *Carrier-mock* | `k2-local/carrier-mock-service:f3eddd884d48` (ID `sha256:3a5fd451…`), *image* K2 tanpa perubahan | R56 hanya mengunci *image* layanan uji; dependensi *carrier-mock* tidak dikunci (catatan, G-12) |

## 24.3 Hasil uji dan regresi K2

| Uji | Hasil | Tanggal |
|---|---|---|
| `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py` | **55/55 lolos** = 35 uji K2 lama (tetap lolos) + 20 uji baru `test_k2_topik_a.py`; setelah keputusan 24.12 **57/57** (+ DQ5 jalur metrik CPU-mati, + kalimat baru) | 2026-10-27, diulang 2026-10-28 dengan kode final |
| Uji layanan di *image* terkunci (`scripts/k2/test-service-image.sh`) | **17/17 lolos** (4 uji baru penghitung, 4 uji baru `METRICS_PORT`/aplikasi lengkap) | 2026-10-27 |
| Uji layanan tanpa dependensi (penerjemah Windows) | 13/13 lolos (`test_admission_control.py`, `test_bulkhead.py`) | 2026-10-27 |
| **Regresi keluaran K2**: `k2_analysis.py ladder`, `calibrate`, `report` dengan kode HEAD (f384712) dan kode baru pada salinan data kind K2 gerbang 3 (`runs/`, `ladders/`, `v083/transients/`) | `ladders.json`, `ladders.md`, `calibration.json`, `tables.md`, `results.json` dan *stdout* ketiga perintah **identik** | 2026-10-27, diulang 2026-10-28 dengan kode final |
| Render objek K2 | HPA `h2p`/`h3` K2 identik dengan render templat lama; *Deployment shipping* K2 mendapat label `k2-metrics: service`, anotasi `k2-metrics-port: "0"` dan env `METRICS_PORT=0` (mati), tanpa perubahan perilaku | 2026-10-27 |

Perubahan yang menyentuh K2 dan tetap tertulis (bukan perubahan perilaku): aturan `k2:http_requests_served:rate1m` kini di
grup sinyal dan bernilai 0 (bukan tanpa deret) sebelum penyelesaian pertama sebuah *pod* (deret diagnostik di K2) (diminta §23.12; cek 2 K2 tetap lolos karena grup sinyal tetap memuat aturan K2); *adapter* melayani dua metrik
tambahan; `k2_stats.decision_level` mendapat parameter `alpha` dengan bawaan 0,025.

## 24.4 Perbedaan khusus kind: *metrics-server*

CPU-mati memakai metrik Resource `cpu`, jadi kind membutuhkan Metrics API; GKE menyediakannya sendiri (Part 23 §23.5.4,
R21). Di kind dipasang lewat `kind-up.sh` hanya dengan `K2_DESIGN=topik-a`:

| Butir | Nilai | Dasar |
|---|---|---|
| Versi | *chart* `metrics-server/metrics-server` 3.14.0 = metrics-server v0.9.0 (`registry.k8s.io/metrics-server/metrics-server:v0.9.0@sha256:d9862115e7c7881280d3d75ca26bda8ffc0fc213315979575bf23ce9826205c0`) | **DEC (aturan "terbaru yang berumur ≥ 14 hari", Part 21 §21.3)**: 3.14.0 diterbitkan 2026-08-19 (`index.yaml` *chart*, dibaca 2026-10-27) dan terbaru; matriks kompatibilitas README v0.9.0: 0.9.x mendukung Kubernetes 1.34+ (kind 1.35.8) [F] |
| Argumen | bawaan *chart* (`--metric-resolution=15s`, `--kubelet-use-node-status-port`, `--kubelet-preferred-address-types=InternalIP,ExternalIP,Hostname`) + `--kubelet-insecure-tls` | bawaan *chart* [F]; `--kubelet-insecure-tls` karena kubelet kind memakai sertifikat swa-tanda; README: "*for testing purposes only*" — tidak pernah dipakai di GKE |
| Penempatan | *pool* `infra`, *namespace* `kube-system` | di luar `sut` (DQ4) |
| Akibat | jalur CPU-mati di kind = kubelet → metrics-server 15 s; di GKE jalurnya bisa `gke-metrics-agent` (profil Performance HPA) dengan kesegaran lain (cek 17 di *ladder* GKE). Kesegaran dan perilaku CPU-mati di kind karena itu tidak mewakili GKE | dicatat sebagai perbedaan kind (bukan data tesis) |

## 24.5 S-L2: log kind (2026-10-27/28)

**Lingkungan** sama dengan Part 21 §21.1 (laptop i7-13700HX, WSL 2 Ubuntu 24.04, kernel 6.6.87.2), dengan versi terkunci
Part 21 §21.3: kind v0.33.0, *node image* `kindest/node:v1.35.8@sha256:07b2…`, kubectl v1.35.9, helm v4.3.0, Docker 29.9.2,
Prometheus v3.13.4 (*chart* 29.36.0, KSM 2.20.0), *prometheus-adapter* v0.12.0 (*chart* 5.3.0), k6 0.46.0, ditambah
*metrics-server* v0.9.0 (24.4). Tanpa KEDA dan tanpa *auth-db* (Part 23 §23.10). Penjaga WSL `sleep infinity` seperti F2.
Konfigurasi sesi: `experiment-results-topik-a-kind/k2-config.json` (`"design": "topik-a"`, skala *carrier* 1,0,
`bulkhead_slots` 0, `metrics_port` 9464, SLO 1.000 ms, *request*/*limit* 250m/500m, langkah per *run* Part 19 §19.3.10).

| Waktu (UTC) | Langkah | Hasil |
|---|---|---|
| 2026-10-26 20:12–20:20 | `K2_DESIGN=topik-a kind-up.sh` (klaster 1) | *image* terkunci dibangun, `pip freeze` = *constraints*, *metrics-server* + *stack* terpasang |
| 20:23–20:56 | *Ladder* putaran 1, K = 0, *grid* {0,2 … 2,1} × C_pred 50 = 10 … 105 req/s | C₁ = 50; runtuh pada 55 (24.5.1) |
| 2026-10-27 18:58 | WSL berhenti saat sesi kerja sebelumnya berakhir; setelah WSL menyala, kube-proxy, KSM, dan *adapter* gagal ("*too many open files*", `fs.inotify.max_user_instances` 128) | klaster 1 dihapus dan dibuat ulang (klaster 2, *image* sama, `images-session1.env` = `images.env`); sysctl tidak diubah (F-T2) |
| 19:06–19:15 | Putaran 1b, laju-mati-T (`--metrics-thread --sample-accept-queue`), 75 dan 105 req/s | *scrape* port terpisah bertahan; penghitung diterima kurang (F-T4) |
| 19:15–20:32 | Putaran 2, K = ⌈C₁ × SLO⌉ = 50: {10, 20, 30} + {40, 45, 50, 55, 60} × 3 + {75, 100, 105, 125, 150, 200, 250, 300} (dua pemanggilan) | C_SLO = 45, P = 39,6, λ_runtuh_hidup = 150 |
| 20:33–21:12 | Transien B1-mati dan B1-hidup pada λp = 2,1 × C = 94,5 | B1-mati runtuh; B1-hidup satu *scrape* gagal → R03 gagal (F-T5) |
| 21:12–21:31 | Cek pemicu multi-metrik (`k2_checks.py trigger`) | keempat `currentMetrics` terlapor (24.6 butir 4) |
| 21:31–22:10 | Transien pada λp = 1,8 × C = 81 (R04) | keduanya memenuhi R03 → λp = 81, r = 1,8 |
| 2026-10-27 22:11 – 2026-10-28 02:24 | Rencana `plan-topik-a --session KINDA --full 1 --h3 1 --lp2 1 --served-off-count 1 --full-total 1 --lp2-configs laju-mati --seed 20261028` lalu `run` | 13 *run* (12 rencana + 1 ulangan DQ3); aturan laju selesai diperbaiki ±23:31 (F-T12); 24.6–24.7 |
| 02:24–02:30 | `k2_checks.py static-a`, `received`; `k2_analysis.py calibrate`, `report`; `kind delete cluster --name k2` | 24.6 |

### 24.5.1 Angka kind indikatif (BUKAN angka keputusan)

Laju ditulis dalam satuan **nominal k6**; karena F-T1, laju yang benar-benar dikirim dalam waktu jam dinding ±7–9% lebih
rendah (kolom k6 di `analysis/ladders.md`).

| Besaran | Nilai kind | Aturan (Part 23) |
|---|---|---|
| p95 pada laju rendah | 923–932 ms (10–50 req/s, kedua putaran) | (K1 AKS: ±917 ms) R13 |
| C₁ (putaran 1, K = 0) | **50** req/s (langkah tunggal per laju) | R07, R08 |
| λ_buta_mati | **55** req/s (runtuh: 100% gagal, `up` = 0, NotReady, penghitung hilang) | 23.8 definisi |
| K putaran 2 | ⌈50 × 1,0⌉ = **50** | R10, R11 (Q1 = B) |
| C_SLO (putaran 2, sampel gabungan 3 ulangan) | **45** req/s: 45 lolos (p95 925 ms, *error* 0%), 50 gagal (p95 gabungan 1.269 ms, *error* 2,07% dari satu ulangan yang menolak 6,35%) | R08 |
| Konvergensi K | C berubah 50 → 45 = **tepat 10%** → konvergen (≤ 10%), K final = **50**; ⌈C_SLO × SLO⌉ = 45 dilaporkan sebagai K tersirat | R11, I-8 |
| Kriteria terima K | *shed* pada C_SLO = 0% (≤ 1%) dan tidak runtuh sampai λp → **diterima** | R11 |
| Plato P | **39,6** req/s (langkah 60 × 3 dan 75 req/s, putaran 2); ½ × P = **19,8** | 23.8, R45, I-2 |
| λ_runtuh_hidup | **150** req/s (*goodput* 0, `up` = 0); 125 req/s masih di atas ½ × P (25,9) dengan 77% gagal | 23.8, I-3 |
| L\* = 0,8 × C | **36** req/s | R16 |
| T_CPU = CPU(1,1 L\*) / 1,1 | **250m** (kurva K final); 278m pada kurva putaran 1 | R17 |
| λ0 = 0,2 × C | **9,0** req/s | R05 |
| CPU per permintaan pada C | 6,9 ms | indikatif |
| λp | 2,1 × C = 94,5: margin 150 ≥ 1,25 × 94,5 = 118,1 lolos; B1-mati runtuh (*goodput* 0,14); **B1-hidup gagal R03** (`up` minimum 0: satu *scrape* gagal). R04 → 1,8 × C = **81**: margin 150 ≥ 101,3; B1-mati *goodput* 0,006 (runtuh); B1-hidup *goodput* 40,1, `up` = 1, Ready, diterima / k6 = 0,986 → **λp = 81, r = 1,8** | R03, R04, R59, I-10, G-8 |
| δ = δ_min(r) | **0,0159** | R27 |
| b_perlu (SD 0,024) | **22** (daya pada b = 10: 0,449; `k2_sim.b_rule`); b_H3 = min(22, b_max) — b_max dari catatan privat pemilik | R47 |
| N_perlu = ⌈λp / C_SLO⌉ | **2** | 23.5.5 |
| λp2 = 1,5 × C | **67,5**; syarat: λp2 ≥ λ_buta_mati + 0,1 × C (67,5 ≥ 59,5) ✓, B1-hidup tidak runtuh pada langkah 75 = 1,5 × C₁ (*goodput* 38,4) ✓, λp ≥ 1,8 × C (81 ≥ 81) ✓ | R48 |
| **Rasio jenuh P / (1,1 × L\*)** | L\* = 0,7 × C: **1,14**; 0,8 × C: **1,00**; 0,9 × C: **0,89** | 23.8; K1: 0,96–1,01 pada 0,8 × C |
| Fraksi buruk transien pada λp = 81 | B1-mati 0,989; B1-hidup **0,886** (efek perlindungan langsung ±0,10; K1 0,996 → 0,888) | 23.2 |
| Toleransi pemicu (R18, 3 ulangan pada 1,1 × L\*) | diterima 0,034; selesai 0,035; H2p 0,20; Resource 0,20 (rasio 1,008 / 1,008 / 1,006 / 1,154); lihat F-T10 | R18 |
| Putaran 1b, laju-mati-T (K = 0) | 75 req/s: `up` = 1, penghitung diterima 23,5 dari 68,7 req/s k6, antrean *accept* 2.050; 105 req/s: `up` = 1, 21,8 dari 96,2, NotReady | 23.8 butir 1b, gerbang 1 (g) |

Semua angka ini hanya dipakai untuk mengonfigurasi blok kind. Bila GKE mirip kind, R03 yang dibaca harfiah juga akan
menurunkan λp ke 1,8 × C, sehingga δ = 0,0159 dan b_perlu 22 (bukan 17 seperti 23.7) [H, indikatif] — lihat G-8.

## 24.6 S-L2: butir cek §23.12 butir 5 dengan bukti (2026-10-28)

Satu blok penuh (delapan konfigurasi + dilayani-mati), satu blok H3, dan satu *run* pada λp2 dijalankan dari rencana
`plan-topik-a` (sesi KINDA, *seed* 20261028) dengan *image* yang sama dengan GKE (24.2). Semua data di
`experiment-results-topik-a-kind/` (tidak di-*commit*).

| # | Butir §23.12 butir 5 | Hasil | Bukti |
|---|---|---|---|
| 1 | laju-mati-T punya tepat satu target per *pod* (port metrik terpisah), tidak ada deret ganda; `up` port itu dicatat sepanjang *run* dan dibandingkan dengan laju-mati | **lolos**: *pod* *run* laju-mati-T hanya di-*scrape* di 9464 (satu target), satu deret diterima per *pod*; `up` port 9464 = 0 hanya di 3 dari 168 sampel ekspor, sedangkan laju-mati `up` = 0 di 122 dari 167 (blok penuh) dan 108 (λp2) | `checks/static-topik-a.json` (`only_metrics_port`, `one_target_per_pod`, `no_duplicate_series` = true); `runs/kinda-b02f-p7-laju-mati-t/prom_up_services.json` |
| 2 | Laju selesai = laju diterima (≤ 1%) di bawah C; laju selesai tidak memuat *shed* di atas C | **lolos, selisih 0**: hitungan persis di semua langkah di bawah C kedua putaran (selesai = diterima); dengan *shedding* sampai 105 req/s selesai = permintaan k6 non-503 persis, dan di semua langkah diterima = selesai + ditolak (selisih maks 0,31%, pada langkah runtuh 150 req/s) | `checks/received-ship.json` (`pass` = true); F-T8 |
| 3 | Penghitung diterima = laju k6 (≤ 1%) di bawah C pada kedua kondisi; kondisi hidup = dilayani + ditolak | **lolos, selisih 0** (K = 0 dan K = 50); dengan *shedding* diterima = k6 persis sampai 125 req/s | `checks/received-ship.json` |
| 4 | Satu HPA multi-metrik min = maks = 1 melaporkan semua `status.currentMetrics` (R18); bila tidak, cek berurutan | **lolos**: keempat entri (diterima, selesai, H2p, Resource) ada di 51 dari 51 *poll* tunak; `desired` maks 1; cadangan berurutan **tidak diperlukan** | `checks/trigger-check-ship.json`; angka rasio di 24.5.1 (F-T10) |
| 5 | laju-mati, laju-mati-T, dan CPU-mati berperilaku seperti yang dilaporkan status tiga komponen | **lolos**: laju-mati: komponen 1 (tak tersedia 0,94 *snapshot*; `up` = 0 sejak +30 s; `FailedGetPodsMetric`) + komponen 3 (NotReady 197 *pod*-s), tidak menskalakan. laju-mati-T: komponen 1 = 0 (tetap ter-*scrape*), komponen 2 "tersedia tetapi kurang" 0,46 (nilai HPA / laju k6 per *pod* 0,32), NotReady 176 *pod*-s, tidak menskalakan. CPU-mati: metrik tersedia sepanjang *run* walau `up` = 0 di 11% sampel (I-5), naik ke 5 *pod*, T_cukup-Ready 64 s | Tabel 23.5.5 di `analysis/tables.md`; `results.json` |
| 6 | DQ6 tidak dijalankan pada konfigurasi mati, dan DQ lain tidak mengeksklusi kegagalan setelah *onset* | **lolos**: DQ6 dievaluasi hanya pada konfigurasi hidup (porsi minimum 0,979–1,000), dilewati dengan porsi sebagai keluaran pada B1-mati, CPU-mati, laju-mati (×2), laju-mati-T, dilayani-mati; keenam *run* mati lolos DQ1–DQ9 walau setelah *onset* `up` = 0 sampai 0,905, NotReady sampai 220 *pod*-s, metrik tak tersedia sampai 0,94. Satu-satunya kegagalan DQ (DQ3 dilayani-hidup percobaan 1) terjadi sebelum *onset* dan disebabkan cacat kueri F-T12, bukan oleh kegagalan setelah *onset*; ulangan otomatis di akhir blok lolos | `runs/*/dq.json`; 24.7 |
| 7 | Laporan menghasilkan tabel 23.6, 23.7, keluaran 23.5.5, dan tabel deskriptif 23.5.6 | **lolos**: `k2_analysis.py report` → Tabel A.1–A.2, 23.6 (dengan tingkat ½ × dan 2 × δ, kalimat simpulan, catatan lantai, Holm, RM4 bersyarat rasio jenuh), 23.7, 23.5.5 (+ g(N)), 23.5.6 A dan B; dengan n = 1 per sel semua uji "tidak dapat diputuskan" (aturan pasangan minimum 23.6, benar) | `analysis/tables.md`, `analysis/results.json` |
| — | *Image* sama dengan GKE | satu *build* (ID `sha256:59e3d5a9…`) di kedua klaster kind; `gke/build-push.sh` memberi *tag* dan mendorong *image* ini (uji kering); *digest registry* dibandingkan setelah *push* (gerbang 1/7) | 24.2 |

## 24.7 Hasil blok kind (indikatif; n = 1 per sel)

λp = 81 (1,8 × C), λp2 = 67,5, L\* = 36, T_CPU = 250m, K = 50, δ = 0,0159. Durasi per *run* 1.100–1.188 s jam dinding.

| *Run* | Konfigurasi | Fraksi buruk | Replika maks | T_cukup-Ready / -sehat (s) | Status sinyal | DQ |
|---|---|---|---|---|---|---|
| kinda-b01h-p1 | laju-hidup (H3) | 0,176 | 2 | 93 / 133 | buta 0,06 *snapshot* | lolos |
| kinda-b01h-p2 | CPU-hidup (H3) | 0,172 | 2 | 99 / 140 | tersedia | lolos |
| kinda-b02f-p1 | laju-hidup | 0,221 | 2 | 82 / 136 | buta 0,05 | lolos |
| kinda-b02f-p2 | dilayani-hidup | 0,353 | 2 | 125 / 165 | HPA tak aktif sampai k6 t +62 s (F-T12) | **DQ3 gagal** → ulang |
| kinda-b02f-p2-a2 | dilayani-hidup (ulang) | 0,267 | 2 | 127 / 162 | buta 0,14 | lolos |
| kinda-b02f-p3 | laju-mati | 0,991 | 1 | disensor | tak tersedia 0,94, NotReady 197 | lolos |
| kinda-b02f-p4 | CPU-hidup | 0,209 | 3 | 105 / 140 | tersedia | lolos |
| kinda-b02f-p5 | dilayani-mati | 0,989 | 1 | disensor | tak tersedia 0,90 | lolos |
| kinda-b02f-p6 | CPU-mati | 0,176 | 5 | 64 / 108 | tersedia; `up` = 0 0,11 | lolos |
| kinda-b02f-p7 | laju-mati-T | 0,987 | 1 | disensor | tersedia tetapi kurang 0,46 | lolos |
| kinda-b02f-p8 | B1-mati | 0,989 | 1 | disensor | — (tanpa HPA); `up` = 0 0,91 | lolos |
| kinda-b02f-p9 | B1-hidup | 0,889 | 1 | disensor | — (tanpa HPA) | lolos |
| kinda-b03l-p1 | laju-mati pada λp2 = 67,5 | 0,989 | 1 | disensor | tak tersedia 0,93 | lolos |

Selisih di dalam blok penuh (n = 1, hanya ilustrasi *pipeline*): S1a = 0,668; S1b = −0,0025; S1c = 0,0040; S2 = 0,815;
S3 = −0,012 (blok H3: −0,0045); S4a = 0,047; S4b = −0,0025; efek perlindungan langsung B1-mati − B1-hidup = 0,101. Pola
kind mengulang K1: tanpa *shedding* laju (juga dengan *endpoint* terpisah) dan laju selesai tidak menskalakan, CPU
menskalakan (berlebih); dengan *shedding* laju dan CPU setara di kind. Ini **bukan** data tesis dan tidak dibaca sebagai
hasil hipotesis.

## 24.8 Fakta baru (2026-10-27/28)

| # | Fakta | Jenis | Tindakan | Status |
|---|---|---|---|---|
| F-T1 | **Jam WSL tidak sebanding.** Pada kedua *boot* WSL 2026-10-27/28 jam monotonik WSL tertinggal dari jam Windows: dalam 60,67 s waktu Windows, monotonik WSL maju 55,6 s (−8,4%), jam dinding WSL 61,46 s (dan 5,4–6,3 s di depan Windows); *clocksource* `tsc`. Akibat di kind: k6 menjadwalkan dengan jam monotonik, jadi setiap langkah *ladder* 2 menit + 30 s berjarak 161–165 s jam dinding (K2 2026-10-21: tepat 150,0 s); laju yang dikirim ±7–9% di bawah nominal; semua *timer* (*scrape* 15 s, *sync* HPA, *probe*, `RESET`/`STABILIZE_WAIT`) ±9% lebih lama; *onset* k6 jatuh pada jam dinding ±130–138 s, bukan 120 s, sehingga jendela analisis [120, 540) k6 t memuat ±10–18 s pemanasan; lompatan sinkronisasi jam dinding membuat laju k6 per 5 s naik-turun | lingkungan (kind/WSL) | tidak diperbaiki (mengubah *clocksource* = mengubah pengaturan sistem); hitungan penghitung tidak terpengaruh; angka kind ditulis dalam laju nominal; kovariat baru `k6_clock_stretch` (*ladder*) dan `k6_half_ramp_wall_s` (*run*) supaya gejala yang sama terlihat bila terjadi di GKE; segmen langkah cek pemicu dideteksi dari data k6, bukan dari durasi nominal | dicatat; **saran:** sebelum kind berikutnya, cek `wall/monotonic` (24.10); bila tetap ≠ 1, pemilik dapat memilih *clocksource* lain di `.wslconfig` (keputusan pemilik) |
| F-T2 | Setelah WSL menyala ulang, *container* kind hidup lagi tetapi kube-proxy, KSM, *adapter*, dan *local-path-provisioner* gagal dengan "*too many open files*" (`fs.inotify.max_user_instances` = 128) | lingkungan | klaster dibuat ulang dengan `kind-up.sh` (±8 menit, *image* sama) tanpa mengubah sysctl; data putaran 1 dari klaster 1 tetap dipakai (indikatif) | dicatat (pelengkap F31) |
| F-T3 | Tanpa *shedding* satu *pod* runtuh total antara 50 dan 55 req/s (≈ 1,1 × C₁): 100% gagal, `up` = 0, NotReady, deret diterima hilang; transien B1-mati pada 81 dan 94,5 req/s: *goodput* 0,006 / 0,14 req/s, antrean *accept* 2.049–2.050 (*backlog* 2.048 penuh), `ListenOverflows` naik 71.914 / 84.038 | konstruk (indikatif) | bukti gerbang 1 (e, g) dan R03 | dicatat |
| F-T4 | **laju-mati-T: *scrape* bertahan, penghitung tidak.** Dengan metrik di *thread* terpisah, *scrape* port 9464 bertahan saat *pod* runtuh (`up` = 1 di semua 95 sampel; durasi *scrape* maks 0,14 s), tetapi penghitung diterima hanya ±22–23 req/s dari 69–96 req/s k6, karena permintaan menunggu di antrean *accept* kernel yang penuh (2.050) — batasan R15 terlihat langsung. Prediksi 23.4 ("cukup masuk akal … tetap ter-*scrape*") benar untuk *scrape*; HPA laju-mati-T membaca ±22 req/s < 1,1 × L\* = 39,6, jadi komponen 2 status sinyal ("tersedia tetapi kurang") | konstruk (indikatif) | bukti gerbang 1 (g); hasil per *run* di 24.6 butir 5 | dicatat |
| F-T5 | **Dengan *shedding*, antrean *accept* tetap dapat menumpuk sesaat.** Transien B1-hidup pada 94,5 req/s (2,1 × C): antrean *accept* naik periodik ke 345 dan 1.046 walau K = 50 membatasi *in-flight*; satu *scrape* gagal (*timeout* 10 s) di k6 t ±540 s. Pada 81 req/s (1,8 × C) antrean maks 22 dan `up` = 1 | konstruk (indikatif) | λp kind = 1,8 × C lewat R04; G-8 | dicatat |
| F-T6 | Plato kind P = 39,6 req/s (K1 AKS 42–44); fraksi buruk B1-hidup pada 1,8 × C 0,886 (K1 kampanye 0,888); p95 dasar 923–932 ms (K1 ±917 ms) | indikatif | — | dicatat |
| F-T7 | Rasio jenuh pada L\* = 0,8 × C = **1,00** di kind (K1 0,96–1,01): H4a berada tepat di ambang S13 di kedua platform | indikatif | masukan prediksi H4a sebelum pilot (23.8) | dicatat |
| F-T8 | Hitungan persis penghitung (selisih penghitung mentah antarjeda langkah): di bawah C diterima = k6 = selesai **tanpa selisih** pada kedua kondisi; dengan *shedding* sampai 105 req/s diterima = k6, diterima = selesai + ditolak, selesai = permintaan k6 non-503 **tanpa selisih**; mulai 125 req/s penolakan server > 503 yang diterima klien (klien sudah *timeout*), seperti K2 V21 | konstruk | butir S-L2 2–3 | dicatat |
| F-T9 | Pada cek pemicu, bacaan CPU Resource (*metrics-server*) ±15% di atas deret H2p (cAdvisor lewat Prometheus) pada *pod* dan saat yang sama (rasio 1,154 vs 1,006) | indikatif | jalur CPU-mati vs CPU-hidup memang tidak disamakan (23.5.1); diukur ulang di cek pemicu GKE | dicatat |
| F-T10 | Karena F-T1, rasio pemicu laju di kind = 1,008 (bukan 1,10): kesetaraan pemicu tunak (R18) tidak dapat dinilai di kind; yang terverifikasi adalah satu HPA multi-metrik melaporkan keempat `currentMetrics` | indikatif | cek pemicu tetap di *ladder* GKE (23.8 butir 5) | dicatat |
| F-T11 | `metadata.json` *runner* mencatat `max_inflight = run.max_inflight or K`, sehingga K = 0 tercatat K (bug K2 laten, hanya muncul bila `--max-inflight 0`) | *bug* | diperbaiki: 0 dicatat 0 | diperbaiki |
| F-T12 | **Deret laju selesai belum ada sebelum permintaan beban pertama selesai.** `http_requests_total` Instrumentator berlabel *handler*, jadi deret `/shipping/quotes` baru muncul setelah penyelesaian pertama; aturan `k2:http_requests_served:rate1m` lalu tidak punya deret selama pemanasan awal, dan HPA dilayani-hidup `ScalingActive=False/FailedGetPodsMetric` sampai k6 t ±62 s → DQ3 gagal **menurut konstruksinya** (*run* `kinda-b02f-p2-dilayani-hidup`, 2026-10-27 23:28 UTC). Penghitung diterima tidak berlabel (ada sejak 0), dan aturan kedatangan K2 aman karena `or http_requests_shed_total` | *bug* kueri (implementasi) | aturan diperbaiki: `… or 0 * sum by (namespace, job, pod) (http_requests_received_total{…})` (0 untuk *pod* ter-*scrape* yang belum menyelesaikan apa pun; begitu ada penyelesaian, deret *handler* yang dipakai). Diterapkan ke klaster kind 2026-10-27 ±23:31 UTC lewat `helm upgrade` (ConfigMap dimuat ulang `configmap-reload`; UID dan *restart* Prometheus tidak berubah, jadi DQ5 *run* yang sedang berjalan — laju-mati, sinyal diterima — tidak tersentuh). Sesudahnya dilayani-mati aktif sejak k6 t −128 s dan lolos DQ3; *run* ulang dilayani-hidup otomatis di akhir blok | diperbaiki; konfirmasi pemilik G-9 |

## 24.9 Celah, kontradiksi, dan pilihan implementasi yang perlu dikonfirmasi pemilik

Sesuai §23.1.1, tidak ada yang dirancang ulang. Untuk setiap celah dipakai **opsi implementasi paling sempit yang setia
pada teks**. Tidak ada yang mengubah konfigurasi, hipotesis, sinyal, atau uji. **Semua butir di bawah diputuskan pemilik
2026-10-28** (24.12): I-1…I-12 dikonfirmasi apa adanya; G-1, G-2, G-3 diterapkan; G-6, G-9 dipertahankan; G-8 harfiah.

### 24.9.1 Pilihan implementasi atas teks yang dapat ditafsirkan (I-n)

| # | Teks Part 23 | Tafsiran yang diimplementasikan | Alternatif | Akibat |
|---|---|---|---|---|
| I-1 | 23.6: "fungsi `decision_level` K2 dengan α langkah Holm"; Holm untuk {H1, H1c, H2} | tingkat dibaca pada α langkah hipotesis itu (0,0083 / 0,0125 / 0,025 menurut urutan p); **"didukung" hanya bila Holm *step-down* sampai ke hipotesis itu**; bila p ≤ α langkah tetapi hipotesis sebelumnya tidak ditolak, tingkatnya "tidak dapat disimpulkan" dengan catatan "Holm berhenti lebih awal". "Berlawanan" dibaca pada α langkah yang sama | "didukung" dari p ≤ α langkah saja (melanggar *step-down*) | hanya berbeda pada kasus langka (p di antara dua langkah); galat keluarga tetap ≤ 0,025 |
| I-2 | 23.8: "Plato P = median *goodput* langkah kelebihan beban … antara 1,2 × C₁ dan λp kandidat yang tidak runtuh"; "runtuh" = *goodput* < ½ × P | definisi melingkar diselesaikan dua langkah: median semua langkah di rentang, lalu median ulang tanpa langkah < ½ × median pertama | median semua langkah di rentang | sama bila keluaran bimodal (data K1 dan kind) |
| I-3 | 23.8: λ_runtuh_hidup/λ_buta_mati = "laju terendah … yang runtuh atau buta" | "runtuh" hanya dibaca pada langkah kelebihan beban (laju > C putaran itu); di bawah kapasitas *goodput* = laju tawaran, yang < ½ × P pada langkah rendah tanpa ada yang runtuh. "Buta" dibaca di semua langkah | membaca "runtuh" di semua langkah (memberi λ = 10 req/s, tidak bermakna) | tanpa tafsiran ini aturan tidak dapat dipakai |
| I-4 | 23.5.5 T_cukup-sehat: "*pod* Ready yang tidak runtuh (laju selesai per *pod* ≥ ½ × laju diterima per *pod*)" | *pod* yang deret diterima atau selesainya tidak ada (belum ter-*scrape* / *scrape* gagal) **tidak** dihitung sehat | dihitung sehat | konservatif; tanpa *shedding* membuat T_cukup-sehat ≥ T_cukup-Ready |
| I-5 | 23.5.5 komponen 1: "`ScalingActive=False` … atau `up` = 0" | `up` = 0 masuk komponen 1 hanya untuk sinyal laju (diterima/selesai) yang dibaca dari `/metrics`; untuk CPU-mati (Resource) dan CPU-hidup (H2p, cAdvisor) `up` tetap dilaporkan (`up0_fraction`) tetapi tidak membuat metrik "tak tersedia" | `up` = 0 untuk semua konfigurasi | tanpa tafsiran ini CPU-mati tampak buta padahal CPU tetap terbaca |
| I-6 | 23.6 "tidak terbukti: tidak lolos dan batas atas interval < δ" | interval HL pada tingkat 1 − 2α langkah (sama dengan bacaan H1b); untuk RM2/RM4 (α 0,025) = 95%, sama dengan K2 | interval 95% untuk semua | hanya RM1 yang terpengaruh |
| I-7 | 23.6 catatan lantai: "B1-mati dan laju-mati sama-sama ≥ 0,95" | median atas blok penuh | setiap blok | kalimat saja |
| I-8 | R11 konvergensi K | aturan K2 (`k_rounds`): putaran K konvergen bila C_SLO berubah ≤ 10% dari putaran sebelumnya (putaran 1 = K 0); K final = K putaran terakhir; K = ⌈C_SLO × SLO⌉ dilaporkan sebagai `K_implied` | K final = `K_implied` | sama bila C tidak berubah |
| I-9 | 23.8 butir 5 cek pemicu | *Deployment* dengan K (B1-hidup); di 1,1 × L\* = 0,88 × C tidak ada penolakan, jadi K tidak berpengaruh (teks 23.5.1) | K = 0 | tidak ada |
| I-10 | R03 "B1-hidup tidak runtuh … `up` = 1, Ready, penghitung diterima ≥ 95% k6" | pada jendela R59 (k6 t 190–540 s): *goodput* ≥ ½ × P, `up` minimum = 1, semua *pod* Ready di setiap *snapshot*, laju diterima rata-rata / laju k6 ≥ 0,95 | rata-rata `up` | ketat; bacaan `up` dikonfirmasi pemilik 2026-10-28 (G-8) |
| I-11 | 23.12 butir 5 "satu *run* pada λp2" | konfigurasi laju-mati (mekanisme utama), lewat `plan-topik-a --lp2 1 --lp2-configs laju-mati` (opsi gerbang 3 saja; bawaan = enam konfigurasi) | B1-hidup (syarat R48) | hanya cek *pipeline* |
| I-12 | 23.5.3 dilayani-mati "di 3 dari 10 blok penuh, dipilih acak dengan *seed* sebelum kampanye" | `served_off_blocks(campaign_seed, 10, 3)` atas nomor blok penuh 1–10 sekampanye; `plan-topik-a --campaign-seed` sama di setiap sesi, `--full-start` memberi nomor blok pertama sesi itu | undian per sesi | tidak ada |

### 24.9.2 Celah spesifikasi (G-n)

| # | Celah | Opsi sempit yang diimplementasikan | Perlu keputusan pemilik? |
|---|---|---|---|
| G-1 | Tabel kalimat RM4 (23.6) tidak punya baris untuk rasio jenuh < 1 dengan tingkat "berlawanan" atau "tidak dapat diputuskan" | (sebelum keputusan) laporan menulis "tidak ada kalimat tertulis …" | **diputuskan pemilik 2026-10-28:** dua baris kalimat ditambahkan ke Tabel 23.6 RM4 (Part 23 v0.5.2) dan ke `k2_topik_a.SENT_RM4`, `SENT_UNDECIDABLE` |
| G-2 | Tabel kalimat H2 dan RM2 tidak punya baris "tidak dapat diputuskan" (n di bawah batas) | (sebelum keputusan) kalimat "tidak dapat disimpulkan" dipakai | **diputuskan pemilik 2026-10-28:** kalimat sendiri "Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6) …" untuk H1 (bila H1a atau TOST H1b tidak dapat diputuskan), H2, H3, H4a (Part 23 v0.5.2; kode dan uji) |
| G-3 | DQ5 topik A (23.10) = DQ5 K2 tanpa KEDA dan *auth-db*; **jalur metrik CPU-mati** (*metrics-server* di kind; *metrics-server*/`gke-metrics-agent` terkelola di GKE) tidak tercantum, padahal alasan DQ5 adalah "jalur metrik bagian perlakuan" | (sebelum keputusan) persis teks, tidak diperiksa | **diputuskan pemilik 2026-10-28:** **opsi A** — DQ5 topik A memuat *pod* `kube-system` berawalan `metrics-server` dan `gke-metrics-agent` untuk semua *run* (`k2lib.TOPIK_A_METRIC_PATH_*`, `infra_snapshot(design)`, `k2_dq.dq5`); uji negatif `test_dq5_watches_the_cpu_mati_metric_path`; Part 23 §23.10. *Run* kind 2026-10-27/28 dievaluasi sebelum keputusan ini, jadi DQ5 mereka belum memeriksa *metrics-server* (kind indikatif) |
| G-4 | Cek "laju selesai tidak memuat *shed* di atas C" (23.12 butir 5) tidak menyebut cara | hitungan persis: di semua langkah K > 0, diterima = selesai + ditolak (≤ 1%; selesai dan ditolak saling lepas); pada langkah di atas C tanpa *timeout* klien juga selesai = permintaan k6 non-503 (≤ 1%). Setelah klien mulai *timeout* (≥ 125 req/s di kind) sebagian 503 tidak sampai ke klien, jadi perbandingan kedua tidak bermakna di sana | tidak |
| G-5 | 23.12 butir 5 meminta "penghitung diterima = laju k6 (≤ 1%) di bawah C"; rata-rata `rate[1m]` pada langkah 2 menit berderau ±2% di kind | dicek dengan selisih **penghitung mentah** antarjeda langkah (hitungan persis), `k2_checks.py received` | tidak |
| G-6 | R56 mengunci *image* layanan uji saja; *image* *carrier-mock* (yang menentukan latensi dasar) tidak dikunci dependensinya | dipakai *image* K2 apa adanya; satu *build* juga untuk *carrier-mock* lewat `build-push.sh` | **diputuskan pemilik 2026-10-28:** dipertahankan; ID dan `pip freeze` *image* *carrier-mock* dicatat di gerbang 7 |
| G-7 | Cek 17, cek 6 dan cek K′ (23.8 butir 2b, 4, 6) adalah langkah *ladder* GKE dan bukan bagian §23.12 butir 5 | tidak dijalankan di kind; cek 6 (tanpa `behavior`) tetap dibaca dari *run* kind (`static-a`) | tidak |
| G-8 | R03 dan 23.8 butir 3: "B1-hidup tidak boleh runtuh: … `up` = 1, Ready …" tanpa menyebut seberapa ketat. Di kind satu *scrape* gagal (3 sampel ekspor 5 s dari ±70, pada akhir jendela R59) membuat syarat gagal pada 2,1 × C, sehingga R04 menurunkan λp ke 1,8 × C; akibatnya r 2,1 → 1,8, δ 0,0187 → 0,0159, b_perlu 17 → 22 | dibaca harfiah: `up` minimum = 1 di jendela R59 (I-10); R04 diterapkan | **diputuskan pemilik 2026-10-28: tetap harfiah** (tidak ada ambang porsi baru; teks R03 tidak berubah). Dasar: bunyi teks apa adanya, tanpa parameter baru yang belum berbasis pada desain beku (§23.1.1); harga: satu *scrape* gagal dapat memicu R04 (r 2,1 → 1,8, b_perlu 17 → 22, ±US$2 [H]) |
| G-9 | Fallback aturan laju selesai (F-T12) mengubah nilai sinyal hanya sebelum penyelesaian pertama *pod* (absen → 0); juga *pod* baru saat *scale-up* terbaca 0 sampai penyelesaian pertamanya, bukan "tanpa metrik" (HPA menghitung keduanya 0 saat *scale-up*). Laju diterima sudah berperilaku begitu sejak awal | diterapkan (perbaikan kueri, §23.1.1 butir 1) | **diputuskan pemilik 2026-10-28:** dipertahankan |

## 24.10 Cara menjalankan perkakas topik A

Urutan pakai di kind (dari akar repositori, di WSL; penjaga `sleep infinity` dulu):

1. Cek jam: `python3 -c "import time; m=time.monotonic(); r=time.time(); time.sleep(30); print((time.time()-r)/(time.monotonic()-m))"`
   harus ≈ 1,000 (F-T1).
2. `K2_DESIGN=topik-a scripts/k2/kind-up.sh experiment-results-topik-a-kind` (klaster, *image* terkunci + cek `pip freeze`,
   *metrics-server*, *stack* tanpa KEDA/*auth-db*); `scripts/k2/test-service-image.sh` (uji layanan di *image*).
3. `k2-config.json` dengan `"design": "topik-a"` (contoh: `infrastructure/k2/k2-config.topik-a.gke.example.json`).
4. *Ladder*: putaran 1 `k2_runner.py DIR ladder --service shipping-rate-service --rates "<grid × C_pred>" --max-inflight 0`;
   putaran 1b `… --rates "<1,5 dan 2,1 × C_pred>" --max-inflight 0 --metrics-thread --sample-accept-queue`; putaran 2
   `… --max-inflight <K>` (dapat dipecah menjadi beberapa pemanggilan dengan K yang sama).
5. `k2_analysis.py ladder DIR` lalu `calibrate DIR` (`analysis/calibration.json`: C_SLO, K, P, λ, L\*, T_CPU, kandidat λp,
   rasio jenuh, b_perlu, syarat λp2, toleransi pemicu).
6. Transien: `k2_runner.py DIR transient --service shipping-rate-service --config b1-mati|b1-hidup --peak <λp>`; `calibrate`
   lagi memutuskan R03/R04.
7. Cek: `k2_checks.py DIR trigger` (HPA multi-metrik), `received` (penghitung, dari *ladder*), `static-a` (setelah *run*).
8. Isi `k2-config.json` (c_slo, l_star, t_cpu_m, base_rate, peak_rate, peak_rate_2, max_inflight, r), lalu
   `k2_runner.py DIR plan-topik-a --session S --full N --full-start G --h3 N --lp2 N --campaign-seed C` dan `run`.
9. `k2_analysis.py report DIR` → `analysis/tables.md` (Tabel 23.6, 23.7, 23.5.5, 23.5.6 A/B) dan `results.json`.

Uji: `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py` (Windows) dan
`scripts/k2/test-service-image.sh` (WSL). GKE: `K2_DESIGN=topik-a scripts/k2/gke/build-push.sh <DIR>` mendorong *image* kind
yang sama (uji kering secara bawaan).

## 24.11 Masukan untuk gerbang 1–2 dan langkah berikutnya

1. **Keputusan pemilik:** semua butir 24.9 diputuskan 2026-10-28 (24.12); tidak ada keputusan perkakas yang tersisa
   sebelum *ladder* GKE selain S-L3–S-L6. Tidak ada yang mengubah konfigurasi, hipotesis, sinyal, atau uji.
2. **Gerbang 1 (lembar konstruk), bukti indikatif dari kind:** (b) penghitung diterima sama untuk K = 0 dan K > 0 di bawah
   K (unit + hitungan persis kind); (e) "mati" = tanpa *admission control*, *pod* runtuh keluar dari Endpoints (NotReady);
   (f) laju selesai tidak memuat yang ditolak dan sama dengan laju diterima di bawah C (hitungan persis); (g) *scrape*
   laju-mati-T bertahan saat *pod* runtuh, tetapi penghitung kurang karena antrean *accept* (F-T4). (a), (c), (d) butuh
   transien dan pilot GKE.
3. **Gerbang 2 (register):** versi *metrics-server* (kind saja), *constraints* *image*, perilaku fallback aturan laju
   selesai (G-9) ditambahkan ke catatan register saat gerbang 1–2; angka *ladder* dari GKE, bukan dari kind.
4. **Kind berikutnya:** cek rasio jam WSL dulu (24.10 langkah 1); bila ≠ 1, angka waktu dan laju kind tidak sebanding.
5. **Data kind:** `experiment-results-topik-a-kind/` (±312 MB, tidak di-*commit*; berisi `ladders/`, `transients/`,
   `runs/`, `checks/`, `analysis/`, log). Klaster kind `k2` dihapus 2026-10-28 ±02:30 UTC; *image* tetap ada di WSL.
6. **Sejak 2026-10-29 (platform EKS):** langkah berikutnya dan [BD] platform ada di 24.13.6 dan 24.13.9.

## 24.12 Keputusan pemilik 2026-10-28

| Butir | Keputusan | Diterapkan di |
|---|---|---|
| G-8 / I-10 | "Tetap harfiah": R03 "`up` = 1" untuk transien B1-hidup = `up` minimum 1 di jendela R59; tanpa ambang porsi baru. Harga yang diterima: satu *scrape* gagal dapat memicu R04 (di kind r 2,1 → 1,8; b_perlu 17 → 22; ±US$2 [H]) | Part 23 v0.5.2 catatan perubahan (teks R03 tidak berubah); kode tidak berubah |
| G-3 | Opsi A: DQ5 memuat jalur metrik CPU-mati (*metrics-server*, `gke-metrics-agent`) untuk semua *run* | Part 23 §23.10; `k2lib.py`, `k2_runner.py` (`infra_snapshot`), `k2_dq.py`; uji negatif |
| G-1 | Baris kalimat RM4 rasio < 1 untuk "berlawanan" dan "tidak dapat diputuskan" | Part 23 Tabel 23.6 RM4; `k2_topik_a.py` |
| G-2 | Kalimat "tidak dapat diputuskan" sendiri untuk H1, H2, H3, H4a | Part 23 Tabel 23.6; `k2_topik_a.py`; `test_sentences_added_on_2026_10_28` |
| G-6 | Dipertahankan: *carrier-mock* tidak dikunci; satu *build* untuk kind dan GKE; ID dan `pip freeze` dicatat di gerbang 7 | — |
| G-9 | Dipertahankan: fallback `or 0 × penghitung diterima` pada aturan laju selesai | — (sudah di `prometheus-values.yaml`) |
| I-1…I-12 | Dikonfirmasi apa adanya (I-8 tetap aturan K2: K final = K putaran terakhir, walau di kind perubahan C tepat 10%) | — |

Kutipan pemilik: "Tetap harfiah kalau gitu"; "Terapkan semua rekomendasi: G-3 opsi A, G-1 dan G-2 tambah kalimat, G-6 dan
G-9 dipertahankan, semua I-n dikonfirmasi; catat bertanggal di Part 24 (dan Part 23 untuk kalimat 23.6 dan DQ5), sesuaikan
kode dan uji." Uji setelah keputusan: `run_tests.py` **57/57 lolos**; laporan kind dibuat ulang dengan kalimat baru
(`analysis/tables.md`).

## 24.13 Pindah platform ke Amazon EKS (keputusan pemilik 2026-10-29)

### 24.13.1 Keputusan dan lingkup

- **Kutipan pemilik (2026-10-29):** "Ya, pindah ke AWS". Keputusan diambil setelah pemetaan "apa yang berubah bila topik A
  dipindah ke EKS". Alasannya menyangkut akun dan *billing*, jadi ada di catatan privat pemilik.
- **Region (2026-10-29, keputusan kedua):** "Ya, ganti ke Mumbai", setelah perbandingan harga resmi m6a di 18 region
  (24.13.5). Region `ap-south-1` menggantikan us-east-1 di `aws.env.example`, R25, dan biaya. Kuota vCPU diajukan pemilik
  di region ini.
- **Jenis perubahan:** deviasi bertanggal (Part 23 §23.1.1 butir 1; platform = R25), dicatat di Part 23 v0.5.3 §23.1.2.
- **Lingkup:** hanya lapisan platform dan perkakas *cloud*. Tidak ada perintah *cloud*, tidak ada biaya, tidak ada *push*
  *image*, dan tidak ada *commit*. Part 19, 21, dan 22 serta data K1 tidak diubah.

### 24.13.2 S-L1 dan S-L2 tidak dibuka ulang

| Alasan | Bukti |
|---|---|
| Gerbang 3 menguji perkakas, ekspor, dan analisis; semuanya bekerja lewat `kubectl` dan Prometheus, bukan API GKE | kode `scripts/k2/` (tidak ada cabang `platform` di *runner*, DQ, atau analisis) [F] |
| Minor Kubernetes sama: kind *node* v1.35.8; EKS 1.35 dalam dukungan standar, *patch* sekarang 1.35.8 (`eks.23`, 2026-09-16) | `versions.env` `K8S_MINOR=1.35`; dok EKS *platform versions* [F] |
| Jalur CPU-mati di EKS = *chart metrics-server* yang sama dengan kind (24.4), hanya tanpa `--kubelet-insecure-tls` | `helm/metrics-server-eks-values.yaml`; uji `test_metrics_server_on_eks_is_the_kind_chart_without_insecure_tls` |
| *Image* terkunci linux/amd64; m6a = x86_64. Graviton (arm64) sengaja tidak dipakai karena menuntut *build* baru | 24.2; uji kering `aws/build-push.sh` menandai *image* kind `sha256:59e3d5a9…` apa adanya |
| Angka kind memang indikatif; C, K, P, λp, rasio jenuh tetap dari *ladder cloud* | 24.5.1 |

Pemeriksaan ulang setelah perkakas EKS (2026-10-29):
- `run_tests.py` **67/67 lolos** (57 lama + 10 uji baru `test_k2_aws.py`);
- regresi keluaran K2 **identik**: kode HEAD `f384712` vs pohon kerja pada salinan data kind K2 gerbang 3; `ladders.json`,
  `ladders.md`, `calibration.json`, `tables.md`, `results.json` dan *stdout* `ladder`/`calibrate`/`report` sama persis;
- *smoke* kind singkat (24.13.8).

### 24.13.3 Fakta EKS yang diverifikasi (dibaca 2026-10-29)

| Fakta | Dipakai untuk | Sumber |
|---|---|---|
| 1.35 di dukungan standar sampai **2027-03-27**; *extended support* otomatis setelahnya dengan biaya tambahan | versi = `K8S_MINOR`; klaster dihapus sebelum tanggal itu | [EKS *Kubernetes version lifecycle*](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| *Control plane* US$0,10 per klaster per jam; *extended support* US$0,60; tidak ada *free tier* | biaya tetap 24.13.5 | [harga EKS](https://aws.amazon.com/eks/pricing/) |
| EKS memperbarui semua klaster ke *platform version* terbaru minor-nya; "*You cannot change the platform version*"; klaster baru selalu pada versi terbaru | risiko 23.13; DQ8 + log 10 menit (I-14) | [EKS *platform versions*](https://docs.aws.amazon.com/eks/latest/userguide/platform-versions.html) |
| *Managed node group* tidak ikut diperbarui bersama *control plane* | `scale-nodegroups.sh` (*node* baru = *launch template* dan AMI yang sama) | dok *version lifecycle* (FAQ) |
| *metrics-server* "*isn't deployed by default in Amazon EKS clusters*"; dipasang dengan *manifest* hulu tanpa `--kubelet-insecure-tls` | R21: *chart* kind dipasang `install-stack.sh` | [EKS *Metrics Server*](https://docs.aws.amazon.com/eks/latest/userguide/metrics-server.html) |
| HPA = API standar yang hanya butuh sumber metrik | S8, R60 | [EKS *Horizontal Pod Autoscaler*](https://docs.aws.amazon.com/eks/latest/userguide/horizontal-pod-autoscaler.html) |
| eksctl ≥ 0.184.0 (*metrics-server* sejak 0.201.0) memasang *add-on* bawaan vpc-cni, coredns, kube-proxy, metrics-server; `addonsConfig.disableDefaultAddons` mematikannya | daftar *add-on* eksplisit tanpa *metrics-server* | [eksctl *Addons*](https://docs.aws.amazon.com/eks/latest/eksctl/addons.html) |
| NAT *gateway* bawaan `Single`, dapat `Disable`; *node group* bawaan di *subnet* publik; klaster butuh ≥ 2 *subnet* di AZ berbeda; *node group* dapat dibatasi `availabilityZones` | `eksctl-cluster.yaml` | [eksctl *VPC Configuration*](https://docs.aws.amazon.com/eks/latest/eksctl/vpc-configuration.html), [*Subnet Settings*](https://docs.aws.amazon.com/eks/latest/eksctl/vpc-subnet-settings.html), [*EKS managed nodegroups*](https://docs.aws.amazon.com/eks/latest/eksctl/nodegroup-managed.html) |
| `amiFamily: Ubuntu2404` tersedia untuk EKS ≥ 1.31 dan didukung *managed nodegroup* | *node* Ubuntu (kontinuitas K1, P27) | [eksctl *Custom AMI support*](https://docs.aws.amazon.com/eks/latest/eksctl/custom-ami-support.html) |
| m6a: AMD EPYC 7R13, 2 *thread* per *core*; ENI / IP per ENI: large 3/10, xlarge 4/15, 2xlarge 4/15, 4xlarge 8/30 | R25, R58 | [EC2 *General purpose instances*](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html) |
| *max pods* = ENI × (IP per ENI − 1) + 2; *managed node group* tanpa AMI kustom dibatasi 110 (< 30 vCPU) | m6a.2xlarge: 58 [H] ≥ ±28 *pod* CPU-mati | [EKS *Choose an optimal instance type*](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html) |
| Harga On-Demand Linux **ap-south-1**: m6a.large US$0,05555, m6a.xlarge US$0,1111, m6a.2xlarge US$0,2222, m6a.4xlarge US$0,4444, t3.micro US$0,0112 per jam. Pembanding us-east-1: US$0,0864 / 0,1728 / 0,3456 / 0,6912 / 0,0104 | biaya 24.13.5, R25 | daftar harga publik AWS yang dipakai halaman harga EC2 (`b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/<region>/Linux/index.json`, diterbitkan 2026-10-28T18:03:52Z); m6a.2xlarge ap-south-1 US$0,2222 dicek silang di [DoiT](https://www.doit.com/compute/spot/ap-south-1/m6a.2xlarge) dan [DevZero](https://www.devzero.io/instances/aws/m6a.2xlarge) |
| *Control plane* EKS di ap-south-1 US$0,10 per klaster per jam | biaya 24.13.5 | daftar harga AmazonEKS ap-south-1 (`pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEKS/current/ap-south-1/index.json`, terbit 2026-10-27; "*Amazon EKS cluster usage in Asia Pacific (Mumbai)*") |
| IPv4 publik US$0,005 per jam (terpakai atau tidak), sama di semua region komersial; gp3 US$0,0912 per GB-bulan di ap-south-1 (US$0,08 di us-east-1), 3.000 IOPS / 125 MB/s termasuk | biaya 24.13.5 | [harga VPC](https://aws.amazon.com/vpc/pricing/); daftar harga EBS (`…/meteredUnitMaps/ec2/USD/current/ebs.json`, 2026-10-28); [harga EBS](https://aws.amazon.com/ebs/pricing/) |
| `accessConfig.authenticationMode: API_AND_CONFIG_MAP` (bawaan eksctl); *access entry* dengan `arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy`, cakupan `cluster` | *access entry* peran VM *runner* (`runner-vm.sh access`) | [eksctl *EKS Access Entries*](https://docs.aws.amazon.com/eks/latest/eksctl/access-entries.html) |
| *Node auto repair* *managed node group* mati secara bawaan | sama dengan keputusan GKE `--no-enable-autorepair` (Part 21 F4) | [API EKS `NodeRepairConfig`](https://docs.aws.amazon.com/eks/latest/APIReference/API_NodeRepairConfig.html) |

### 24.13.4 Perkakas EKS (`scripts/k2/aws/`, uji kering secara bawaan)

Setiap panggilan `aws`/`eksctl` lewat `run`/`capture`/`record` (`common.sh`). Tanpa `K2_AWS_APPLY=1` hanya dicetak, dan
uji kering tidak memanggil AWS sama sekali, juga tidak untuk membaca. Uji `test_aws_scripts_never_call_aws_in_the_dry_run`
memeriksanya, dengan uji negatif.

| Berkas | Isi |
|---|---|
| `infrastructure/k2/aws/eksctl-cluster.yaml` | templat `ClusterConfig`: 1.35, dua AZ klaster, semua *node group* di satu `NODE_AZ`, NAT `Disable`, OIDC, `API_AND_CONFIG_MAP`, *add-on* eksplisit (vpc-cni, kube-proxy, coredns, aws-ebs-csi-driver), empat *managed node group* (label/*taint* `k2-pool`, 1 *node*, min 0), `amiFamily: Ubuntu2404` |
| `infrastructure/k2/aws/storageclass-gp3.yaml` | StorageClass `k2-gp3` (EBS CSI, gp3, `WaitForFirstConsumer`, `Delete`) untuk PVC Prometheus 10 GiB |
| `infrastructure/k2/helm/metrics-server-eks-values.yaml` | *chart* kind tanpa `--kubelet-insecure-tls`, di `infra` |
| `infrastructure/k2/k2-config.topik-a.aws.example.json` | sama dengan contoh GKE kecuali `platform: eks` dan daftar DaemonSet DQ4 EKS [BD] (uji: hanya tiga kunci itu yang berbeda) |
| `scripts/k2/aws/aws.env.example` | region, AZ, tipe instans, VM *runner*, versi alat; nilai privat `REPLACE_ME` (`aws.env` di `.gitignore`) |
| `common.sh` | `run`, `capture`, `record`, `require_real`, `render_cluster_config` (`k2lib.render`, semua *placeholder* wajib terisi) |
| `create-cluster.sh` | *preflight* baca-saja (versi eksctl, penawaran m6a di `NODE_AZ`, kuota L-1216C47A), `eksctl create cluster`, catatan gerbang 1 (klaster, *node group*, *add-on* ke `<hasil>/private/` karena memuat ID akun; *node*, versi, StorageClass) |
| `build-push.sh` | ECR (tag *immutable*), memberi *tag* dan mendorong *image* kind (tidak membangun ulang), `images.env` dengan *digest* dan `_LOCAL_ID` |
| `scale-nodegroups.sh up|down` | `aws eks update-nodegroup-config` (AWS CLI saja, VM *runner* tidak butuh eksctl) |
| `runner-vm.sh create|access|bootstrap|copy|push|fetch|stop|start|delete` | t3.micro Ubuntu 24.04 (AMI dari parameter SSM Canonical), gp3 20 GB, SSH hanya dari `/32` pemilik, IMDSv2; peran IAM hanya baca klaster dan skala *node group*; *access entry* EKS (sekali per klaster); AWS CLI, kubectl, helm dikunci (kubectl/helm dengan *checksum*), `python3-numpy` untuk analisis di VM (Part 22 butir 21). **2026-10-30:** `push DIR..` dan `fetch NAME LOCAL_PARENT` memindahkan direktori hasil, karena *ladder* dijalankan di VM (24.13.11) |
| `step0-checks.sh` (2026-10-30) | cek [BD] langkah 0 yang butuh klaster, baca-saja: BD-1 (APIService Available, argumen *metrics-server* tanpa `--kubelet-insecure-tls`, `kubectl top nodes`; **titik henti, *exit* 2**), BD-2 (*pod* di *node* `sut`), BD-9 (volume EBS PVC lewat `volumeHandle` PV, lalu kunci *tag*), BD-12 (kebijakan tarik ECR pada peran *node*, ke `<hasil>/private/`) |
| `run-campaign-vm.sh` | sama dengan versi GKE, dengan skala EKS, `gke/prepull.sh` (hanya `kubectl`), dan log versi/*platform version* tiap 10 menit |
| `delete-cluster.sh` | hapus PVC dulu, `eksctl delete cluster`, lalu daftar volume dan *stack* yang tersisa (harus kosong); `--ecr` menghapus repositori |
| `scripts/k2/install-stack.sh` | `K2_PLATFORM=eks`: StorageClass `k2-gp3` dan PVC Prometheus menamainya; topik A: *metrics-server* *chart* kind. Tanpa `K2_PLATFORM`: tidak ada perubahan (uji) |

**Uji kering lokal (WSL, 2026-10-29, tanpa AWS CLI dan eksctl terpasang):** 11 pemanggilan, yaitu `create-cluster`,
`build-push`, `scale` naik/turun, enam subperintah `runner-vm`, dan `delete-cluster --ecr`. Semuanya keluar 0 dan mencetak
73 perintah. `build-push` memberi *tag* `k2-local/shipping-rate-service:783d7d3a9b33` (ID `sha256:59e3d5a9…`) dan
`carrier-mock-service:f3eddd884d48` (ID `sha256:3a5fd451…`) apa adanya. Log dan konfigurasi hasil render ada di
`experiment-results-topik-a-kind/aws-dryrun-2026-10-29/` (tidak di-*commit*). Setelah region diganti, uji kering diulang
dengan hasil sama: 11/11 *exit* 0, 73 perintah, semuanya `ap-south-1` (0 baris us-east-1). `run_tests.py` 67/67.
`bash -n` lolos untuk ketujuh skrip dan `install-stack.sh`.

### 24.13.5 Biaya [H, harga 24.13.3]

**Pemilihan region.** Harga On-Demand empat *node* (m6a.xlarge + m6a.2xlarge + 2 × m6a.large) di 18 region dari daftar
harga resmi (2026-10-28):

| Region | US$ per jam |
|---|---|
| **ap-south-1 (Mumbai)** = ap-south-2 (Hyderabad) | **0,4444** |
| us-east-1 = us-east-2 = us-west-2 | 0,6912 |
| eu-west-1 (Irlandia) = ca-central-1 | 0,7704 |
| eu-west-2 (London) | 0,7992 |
| us-west-1 = eu-west-3 (Paris) | 0,8064 |
| eu-central-1 (Frankfurt) | 0,8280 |
| ap-southeast-1 (Singapura) = ap-southeast-2 (Sydney) | 0,8640 |
| ap-northeast-1 (Tokyo) | 0,8928 |
| sa-east-1 | 1,1016 |

Tidak ada m6a di Jakarta, Malaysia, Seoul, dan Stockholm.

Mumbai dipilih, bukan Hyderabad, karena aktif secara bawaan [P]. Di Mumbai m6a jauh lebih murah daripada m6i
(m6a.large US$0,05555 vs m6i.large US$0,1010), jadi selisihnya khusus AMD dan dicek silang di 24.13.3. CPU-nya sama
(AMD EPYC 7R13), jadi region tidak mengubah perlakuan. Latensi dari Indonesia hanya memengaruhi operator (`kubectl`,
SSH), bukan eksperimen, karena k6 berjalan di dalam klaster.

| Pos (ap-south-1) | Per jam | Catatan |
|---|---|---|
| *Node group* `infra` + `sut` + `load` + `deps` | US$0,4444 | m6a.xlarge + m6a.2xlarge + 2 × m6a.large (us-east-1: US$0,6912) |
| Disk *boot* 4 × 80 GiB gp3 | ±US$0,040 | US$0,0912 per GB-bulan; ukuran bawaan eksctl [BD], dicatat di gerbang 1 |
| IPv4 publik 4 *node* | US$0,020 | tanpa NAT *gateway* (NAT akan menambah biaya per jam dan per GB) |
| **c (per jam klaster dengan *node* menyala)** | **±US$0,504** | us-east-1: ±US$0,746; GKE v0.5.2: US$0,7507 |
| `sut` m6a.4xlarge (bila R58 aturan 2) | +US$0,2222 | c ±US$0,73 |
| *Control plane* EKS | US$0,10 | selama klaster ada, juga dengan *node group* = 0 |
| PVC Prometheus 10 GiB gp3 | ±US$0,001 | |
| VM *runner* menyala (t3.micro US$0,0112 + IPv4 + 20 GiB) | ±US$0,019 | mati: ±US$0,0025 (disk saja) |

| Skenario (ap-south-1) | Pemakaian (51–57 jam klaster) | Biaya tetap | Total | us-east-1 |
|---|---|---|---|---|
| P1 (usulan awal): klaster per tahap, ±61–80 jam keberadaan, *runner* menyala ±48 jam | ±US$26–29 | ±US$8–10 | ±US$34–39 | ±US$46–53 |
| **P2 (dipilih pemilik 2026-10-30, I-13): satu klaster ±3 minggu** (504 jam), *runner* dimatikan di luar kampanye | ±US$26–29 | ±US$53 | **±US$79–82** | ±US$91–96 |

ECR: dua *image* (±0,3 GB) di bawah US$0,1 per bulan [BD harga ECR]. Data keluar ke internet hampir nol, karena ekspor
dibaca lewat API server. P2 dipilih pemilik pada 2026-10-30 (I-13, 24.13.7); batas biayanya tetap disetujui di S-L6. Alarm anggaran dipasang di S-L4
(rincian di catatan privat pemilik). **2026-10-29:** alarm anggaran sudah dipasang pemilik; kredit akun mencukupi P1
maupun P2 (rincian di catatan privat pemilik). **2026-10-30:** BD-11 terjawab, kredit berlaku untuk EKS dan EC2.

### 24.13.6 [BD] yang hanya dapat dicek dengan akun (S-L3/S-L4, cek singkat, bukan data tesis)

| # | Yang dicek | Cara | Bila tidak sesuai |
|---|---|---|---|
| BD-1 | *metrics-server* menerima sertifikat kubelet *node* Ubuntu 24.04 EKS tanpa `--kubelet-insecure-tls` | APIService `v1beta1.metrics.k8s.io` Available; `kubectl top nodes` | **aturan cadangan (keputusan pemilik):** (a) `--kubelet-insecure-tls` seperti kind; tidak mengubah jalur atau irama metrik, hanya verifikasi TLS di klaster uji; [P] usulan; (b) *node* AL2023 (AMI bawaan AWS), mengubah OS *node* dari kontinuitas K1 |
| BD-2 | DaemonSet di `sut` = `aws-node`, `kube-proxy`, `ebs-csi-node`, *node-exporter* | `kubectl get pods -A -o wide` di *node* `sut` | daftar DQ4 di `k2-config.json` disesuaikan di gerbang 1 (implementasi) |
| BD-3 | ukuran dan tipe disk *boot* bawaan *managed node group* | `describe-nodegroup` / *launch template* | biaya diperbarui; nilainya dicatat di gerbang 1 |
| BD-4 | StorageClass bawaan EKS (gp2 bertanda *default* atau tidak) | `kubectl get storageclass` | tidak berpengaruh: PVC menamai `k2-gp3` |
| BD-5 | m6a ditawarkan di `NODE_AZ` (AZ ap-south-1) untuk keempat ukuran; EKS 1.35 dan AMI Ubuntu 24.04 EKS tersedia di ap-south-1 | *preflight* `create-cluster.sh`; `eksctl create cluster` | pilih AZ lain di gerbang 1 |
| BD-6 | kuota vCPU On-Demand Standard di ap-south-1 ≥ 18 (≥ 26 dengan m6a.4xlarge; diajukan 32) | *preflight* / Service Quotas | ajukan kenaikan atau R58 aturan 3 (batas eksplisit). **2026-10-29:** nilai bawaan akun di bawah 18, jadi kenaikan ke 32 diajukan pemilik. **Terjawab 2026-10-29:** kenaikan disetujui; halaman Service Quotas (L-1216C47A, ap-south-1) menunjukkan nilai kuota tingkat akun yang berlaku 32 vCPU, pemakaian 0. Cukup untuk 18 (16 vCPU *node group* + 2 *runner*) maupun 26 (`sut` m6a.4xlarge). *Preflight* `create-cluster.sh` tetap membaca ulang kuota sebelum klaster dibuat |
| BD-11 | kredit akun berlaku untuk EKS dan EC2 (layanan yang tidak tercakup kredit ditagih penuh, dok AWS *Choosing a plan*) | Billing → Credits, daftar layanan yang berlaku | hitung ulang biaya tunai di S-L6 (**terjawab pemilik 2026-10-30: kredit berlaku untuk EKS dan EC2**; rincian di catatan privat). **Gagal 2026-10-30 ±03:50 UTC:** kredit sudah gugur sejak 00:33 UTC karena akun masuk AWS Organizations (24.14.6) |
| BD-7 | versi `eksctl` (≥ 0.201.0) dan AWS CLI, aturan "terbaru ≥ 14 hari" | `eksctl version`, `aws --version` | — (**terjawab 2026-10-30**, lihat catatan BD-7 di bawah tabel) |
| BD-8 | mode kube-proxy dan versi *add-on* | catatan `create-cluster.sh` | dicatat (register) |
| BD-9 | kunci *tag* volume EBS CSI (`ebs.csi.aws.com/cluster`) untuk daftar sisa di `delete-cluster.sh` | volume PVC pertama | ganti filter; hapus manual bila perlu |
| BD-12 (2026-10-30) | peran *node* boleh menarik *image* dari ECR. Dok eksctl *IAM policies* menyebut `AmazonEC2ContainerRegistryPullOnly` di antara "*default node policies*" tetapi tidak menyatakan bahwa eksctl memasangnya tanpa blok `iam`; dok EKS *node IAM role* hanya menyebut kebijakan itu sebagai contoh izin tarik ECR | `step0-checks.sh` (`aws iam list-attached-role-policies`); gejalanya juga terlihat saat *pre-pull* (`ImagePullBackOff`) | tambahkan kebijakan tarik ECR pada peran *node* sebelum langkah 1 (dicatat bertanggal) |
| BD-10 | jenis paket akun mengizinkan m6a dan EKS | catatan privat pemilik | — (**terjawab pemilik 2026-10-29**; rincian di catatan privat; kenaikan kuota BD-6 disetujui 2026-10-29) |

**BD-7, dipasang dan dikunci 2026-10-30** (atas permintaan pemilik "Ya, pasang"; tanpa perintah *cloud*):
- **eksctl 0.231.0**, rilis 2026-10-02. Ini rilis non-*prerelease* terbaru yang berumur ≥ 14 hari; rilis sebelumnya 0.230.0
  (2026-08-14). Diunduh dari rilis GitHub `eksctl-io/eksctl`, `sha256sum` cocok dengan `eksctl_checksums.txt`.
  `pkg/apis/eksctl.io/v1alpha5/types.go` pada *tag* itu memuat `Version1_35 = "1.35"` dan `Ubuntu2404`; *default*-nya
  1.34, jadi versi 1.35 ditulis eksplisit di konfigurasi. Penerimaan akhirnya dicek saat klaster dibuat (BD-5).
- **AWS CLI 2.38.1**, rilis 2026-10-14 (*commit* "Bump version to 2.38.1" di cabang `v2`); tidak ada rilis antara
  2026-10-15 dan 2026-10-16. Tanda tangan `.sig` diverifikasi GPG: "Good signature" dari kunci AWS CLI Team dengan
  sidik jari `FB5D B77F D5C1 18B8 0511 ADA8 A631 0ACC 4672 475C`, sama dengan halaman instalasi AWS CLI.
- Keduanya dipasang tanpa `sudo` di WSL Ubuntu 24.04 (`~/.local/bin`, AWS CLI di `~/.local/aws-cli`). `kubectl` dan
  `helm` sudah ada sejak gerbang 3.
- Versi dikunci di `scripts/k2/aws/aws.env.example`. `create-cluster.sh` menolak berjalan (mode *apply*) bila versi
  terpasang berbeda. Uji `run_tests.py` 68/68. Uji kering `create-cluster.sh` dengan `aws`/`eksctl` tiruan di PATH
  selesai dengan kode keluar 0 dan **nol panggilan**.
- Kredensial AWS di WSL dipasang sendiri oleh pemilik (`aws configure` atau SSO); tidak dicatat di repo.

**Keputusan pemilik 2026-10-30 ("Ya, langkah 0"):** cek [BD] dibagi dua.
- **Sebelum S-L4 dicentang:** BD-7 (versi alat) dan BD-11 (kredit). BD-6 dan BD-10 sudah terjawab.
- **Di langkah 0 *ladder* (23.8), pada klaster P2 yang dipakai *ladder*:** BD-1 sampai BD-5, BD-8, dan BD-9. Tidak ada
  klaster terpisah untuk cek ini; hasilnya bukti register, bukan data tesis.

| Cek di langkah 0 | Bila tidak sesuai |
|---|---|
| BD-5 | **titik henti**: `create-cluster.sh` gagal di *preflight* atau saat pembuatan; pilih AZ lain (gerbang 1), lalu ulang |
| BD-1 | **titik henti sebelum langkah 1**: *node group* ke 0, pemilik memilih aturan cadangan (a) atau (b) di baris BD-1, dicatat bertanggal, lalu langkah 0 diulang dari pemasangan *metrics-server* |
| BD-2 | daftar DQ4 di `k2-config.json` disesuaikan sebelum langkah 1 (perbaikan implementasi) |
| BD-3, BD-8 | dicatat di catatan gerbang 1; biaya disk diperbarui bila berbeda |
| BD-4 | dicatat; tidak berpengaruh karena PVC menamai `k2-gp3` |
| BD-9 | dicek pada volume PVC Prometheus (`step0-checks.sh`); filter `delete-cluster.sh` disesuaikan bila kuncinya lain |
| BD-12 (2026-10-30) | tanpa kebijakan tarik ECR, *pod* tidak dapat menarik *image*: kebijakan ditambahkan sebelum langkah 1 |

### 24.13.7 Pilihan implementasi I-13 … I-18 (dikonfirmasi pemilik 2026-10-30)

| # | Pilihan | Alternatif | Akibat |
|---|---|---|---|
| I-13 | Klaster dibuat dan dihapus per tahap (P1), karena *control plane* EKS ditagih per jam. Versi dicatat per pembuatan. Pergeseran antartahap ditangkap R09 (ukur ulang C_SLO di hari pilot), dan data pilot tidak dipakai uji (R33) | P2: satu klaster dengan *node group* = 0 di antara tahap, seperti rencana GKE | P1 hemat ±US$43–45 (di ap-south-1 dan us-east-1); antartahap *platform version* dapat berbeda (dicatat). **Tambahan 2026-10-29:** di P1, *image* *node* Ubuntu juga dipilih ulang tiap pembuatan klaster, jadi kampanye dapat berjalan di *image* *node* yang berbeda dari *ladder* dan pilot. ID AMI Ubuntu dapat dikunci, tetapi tidak dengan satu kolom. eksctl mewajibkan `overrideBootstrapCommand` untuk Ubuntu dengan `ami:` eksplisit ([eksctl *Custom AMI support*](https://docs.aws.amazon.com/eks/latest/eksctl/custom-ami-support.html)). EKS tidak menggabungkan *user data*, dan *taint* dari API dipasang secara asinkron kecuali diberikan ke kubelet lewat `--register-with-taints` ([EKS *launch templates*](https://docs.aws.amazon.com/eks/latest/userguide/launch-templates.html)). Jadi perintah *bootstrap* (label `k2-pool`, *taint*, *max-pods*) harus ditulis sendiri, padahal dok tidak memberi contoh untuk Ubuntu. Isolasi *pool* (gerbang 7) lalu bergantung pada skrip itu dan perlu cek *cloud* singkat. Karena itu tidak diusulkan. Di P2, *image* *node* tetap karena *managed node group* tidak di-*upgrade* otomatis; *platform version* *control plane* tetap dapat berubah di kedua opsi. P2 sama dengan rencana GKE (satu klaster, *pool* = 0 di antara tahap). Biaya tetap P2 naik ±US$2,5 per hari bila jeda antartahap lebih dari 3 minggu, dan P2 dapat diubah menjadi P1 kapan saja dengan menghapus klaster |
| I-14 | DQ8 dipakai apa adanya (`gitVersion` server dan kubelet per *run*). Log `eks-platform-version.log` tiap 10 menit di VM *runner* memberi waktu perubahan di antara *run*. Perubahan di tengah sesi dicatat bertanggal; *run* yang lolos DQ8 tidak dibuang | aturan henti sesi baru pada perubahan *platform version* (aturan DQ baru, di luar lingkup beku) | tanpa aturan baru; jejak tersedia |
| I-15 | PVC Prometheus menamai StorageClass `k2-gp3` lewat `--set` di `install-stack.sh`; `prometheus-values.yaml` tetap sama di kind, GKE, dan EKS | menandai `k2-gp3` sebagai *default* | tidak bergantung perilaku *default* EKS (BD-4) |
| I-16 | *Node group* di *subnet* publik tanpa NAT; VM *runner* di VPC bawaan, SSH dari `/32` pemilik, IMDSv2 | *subnet* privat + NAT *gateway* | tanpa biaya NAT; tidak menyentuh jalur permintaan di dalam klaster |
| I-17 | *Node* Ubuntu 24.04 (kontinuitas K1, sama dengan alasan P27 GKE) | AL2023 (bawaan AWS) | BD-1 menentukan apakah cadangan diperlukan |
| I-18 | Privasi: catatan yang memuat ID akun (ARN) disimpan di `<hasil>/private/`. `images.env` dan `metadata.json` per *run* memuat alamat registri ECR dengan ID akun, seperti ID *project* di GKE, jadi harus disamarkan sebelum data dipublikasikan | registri tanpa ID akun (tidak ada untuk ECR privat) | tindakan di gerbang 7 / penguncian data |

**Keputusan pemilik 2026-10-30:** "P2, sisanya ya".
- **I-13 = P2**, bukan usulan awal P1. Satu klaster dibuat sebelum *ladder* dan dipakai sampai akhir kampanye. Di antara
  tahap dan sesi, keempat *node group* diturunkan ke 0 (`scale-nodegroups.sh down`) dan VM *runner* dimatikan. Dasarnya
  ada di baris I-13: *image* *node* tetap sama dari *ladder* sampai kampanye tanpa skrip *bootstrap* buatan sendiri, dan
  kredit akun kini mencukupi P2 (rincian di catatan privat pemilik).
- **Syarat:** BD-11 memastikan kredit berlaku untuk EKS (**terpenuhi 2026-10-30**, jawaban pemilik "Ya, berlaku"). Bila
  syarat ini gagal kemudian, atau bila jeda antartahap jauh melewati 3 minggu,
  klaster dihapus dan pekerjaan berlanjut sebagai P1. Peralihan itu dicatat bertanggal, beserta versi *platform* dan
  *image* *node* klaster baru. **2026-10-30: syarat gagal (BD-11, kredit gugur); klaster dihapus atas keputusan pemilik
  "Ya, hapus klaster", jadi pekerjaan berlanjut sebagai P1 (24.14.6 D4).**
- **I-14 sampai I-18** dikonfirmasi seperti tertulis.

### 24.13.8 *Smoke* kind singkat setelah perkakas EKS (2026-10-29)

**Tujuan.** Jalur kind dan K2 tetap utuh dengan kode final (`install-stack.sh` tanpa `K2_PLATFORM`). Ini bukan S-L2 ulang.
Data ada di `experiment-results-topik-a-kind/smoke-2026-10-29/` (tidak di-*commit*). `k2-config.json` sama dengan S-L2.

| Waktu (UTC) | Langkah | Hasil |
|---|---|---|
| 05:10 | cek jam WSL (24.10 langkah 1) | `wall/monotonic` = **1,000**; F-T1 tidak muncul pada *boot* ini |
| 05:10–05:17 | `K2_DESIGN=topik-a kind-up.sh` | lolos; *image* `k2-local/shipping-rate-service:783d7d3a9b33` ID `59e3d5a9d54b` (sama dengan S-L1), `pip freeze` = `constraints.txt` (26 paket), *metrics-server* *chart* 3.14.0, *stack* "done (design topik-a)" |
| 05:17 | `test-service-image.sh` | **17/17 lolos** |
| 05:17 | Metrics API | `v1beta1.metrics.k8s.io` Available=True; `kubectl top nodes` terbaca |
| 05:17–05:35 | `single --config cpu-mati` | DQ1–DQ9 **lolos**. **DQ5 kini memeriksa *pod* `kube-system/metrics-server*`** (14 *pod* diawasi, tanpa *restart* atau pembuatan ulang); ini bukti nyata pertama aturan G-3, karena *run* S-L2 dievaluasi sebelum G-3. DQ8 v1.35.8 / v1.35.8 |
| 05:35–05:52 | `single --config laju-hidup` | DQ1–DQ9 **lolos** |
| 05:52 | `k2_checks.py static-a` | grup sinyal (15 s, empat aturan, *adapter* membaca ketiga deret) **lolos**; tanpa `behavior` **lolos**. `pass` keseluruhan *false* hanya karena tidak ada *run* laju-mati-T di *smoke* ini (bagian itu `null`), jadi tidak dinilai |
| 05:53 | `kind delete cluster --name k2` | dihapus; "No kind clusters found". *Pod* *metrics-server* berjalan 38 menit tanpa *restart* |

Angka per *run* (n = 1, indikatif, tidak dibaca):
- CPU-mati: fraksi buruk 0,303, replika maks 5, T_cukup-Ready 65 s;
- laju-hidup: fraksi buruk 0,131, replika maks 3, buta 0,07 *snapshot*.

Angka ini tidak sebanding dengan 24.7, karena jam WSL berbeda (F-T1) dan n = 1.

### 24.13.9 Urutan pakai di EKS (setelah S-L5 dan S-L6; status di 24.13.10)

1. `cp scripts/k2/aws/aws.env.example scripts/k2/aws/aws.env`, lalu isi nilai privat dan AZ (gerbang 1).
2. `K2_AWS_APPLY=1 scripts/k2/aws/create-cluster.sh <hasil>`: *preflight*, klaster, dan catatan gerbang 1. Dengan P2
   (I-13) langkah ini dijalankan sekali, sebelum *ladder*.
3. `K2_AWS_APPLY=1 scripts/k2/aws/build-push.sh <hasil>`: *image* kind yang sama ke ECR.
4. `K2_DESIGN=topik-a K2_PLATFORM=eks K2_RESULTS_DIR=<hasil> scripts/k2/install-stack.sh <hasil>/images.env`: *stack*,
   StorageClass, *metrics-server*.
5. `K2_DESIGN=topik-a scripts/k2/gke/prepull.sh <hasil>/images.env`, lalu `K2_AWS_APPLY=1 scripts/k2/aws/step0-checks.sh
   <hasil>`: cek [BD] langkah 0 (24.13.6, keputusan pemilik 2026-10-30), dengan titik henti BD-1 sebelum langkah 1.
6. VM *runner* **sebelum *ladder*** (2026-10-30; *ladder* dijalankan di VM seperti Part 22): `K2_AWS_APPLY=1
   scripts/k2/aws/runner-vm.sh create`, lalu `access`, `bootstrap`, `copy`, `push <hasil>...`. *Ladder* mengikuti
   lembar perintah 24.13.11; *run* mengikuti 24.10 langkah 8–9.
7. Kampanye tanpa ditunggui: `runner-vm.sh start` (bila dimatikan), `copy` bila kode berubah, `push <hasil>`; di VM
   `scripts/k2/aws/run-campaign-vm.sh <hasil>`.
8. Akhir tahap (P2, I-13):
   - `K2_AWS_APPLY=1 scripts/k2/aws/scale-nodegroups.sh down` (kampanye: `run-campaign-vm.sh` sudah melakukannya);
     di tahap berikutnya `scale-nodegroups.sh up`, lalu langkah 5 (*pre-pull*) karena *node* baru;
   - `runner-vm.sh stop`.
9. Akhir kampanye, atau saat beralih ke P1:
   - `K2_AWS_APPLY=1 scripts/k2/aws/delete-cluster.sh <hasil>`; daftar volume dan *stack* harus kosong;
   - `runner-vm.sh delete`.

### 24.13.10 Status syarat mulai *ladder* dan persetujuan S-L6 (2026-10-30)

**S-L6 disetujui pemilik 2026-10-30 ("Setuju S-L6")** atas paket yang diajukan pada hari yang sama:

| Pos | Yang disetujui | Dasar |
|---|---|---|
| Langkah | 0–6 Part 23 §23.8, termasuk cek [BD] dengan titik henti di langkah 0 (24.13.6) | Part 23 §23.8 |
| Jam klaster | ±5,2 jam; terburuk ±7,2 jam; **batas lunak 8 jam, batas keras 12 jam** | 23.8 [H] |
| Biaya hari *ladder* (ap-south-1) | ±US$3,1; terburuk ±US$4,4; paling banyak ±US$7,3 di batas keras | c ±US$0,504 + *control plane* US$0,10 per jam (24.13.5) |
| Biaya menganggur (P2) | ±US$2,4 per hari selama klaster ada dengan *node group* = 0 | *control plane* + PVC (24.13.5) |
| Kriteria henti | seketika, Part 22 §22.9 A1–A6 dan A8 | Part 22 |

Status syarat mulai *ladder* (Part 23 §23.1.1):

| Syarat | Status |
|---|---|
| S-L1, S-L2 | tercentang 2026-10-28 |
| S-L3 | tercentang 2026-10-30 (BD-7) |
| S-L4 | tercentang 2026-10-30 (BD-6, BD-7, BD-10, BD-11; alarm anggaran) |
| S-L5 | **terbuka**: persetujuan prinsip pembimbing (bahan Part 23 §23.3.4). **Deviasi bertanggal 2026-10-30:** pemilik memilih mulai *ladder* tanpa S-L5 ("Belum, mulai saja"; Part 23 §23.1.1 butir 5) |
| S-L6 | tercentang 2026-10-30 |

**Deviasi S-L5 (2026-10-30).** Ditanya apakah pembimbing sudah menyetujui judul, rumusan masalah, dan hipotesis, pemilik
menjawab "Belum, mulai saja". Pilihan itu diajukan dengan akibatnya: risiko yang diterima adalah desain ditolak setelah
*ladder*, sehingga waktu kalender, biaya hari *ladder* (±US$3,1, paling banyak ±US$7,3), dan biaya menganggur klaster P2
terbuang. Angka *ladder* tetap bukti gerbang 1–2, bukan data tesis. Deviasi ini hanya berlaku untuk tahap *ladder*, karena
protokol meminta penerimaan risiko "*for that run*"; untuk pilot, S-L5 ditanyakan lagi.

Langkah operasional pemilik sebelum hari *ladder*, di luar daftar S-L dan tanpa biaya:
- kredensial AWS di WSL;
- `scripts/k2/aws/aws.env` dari contoh, dengan ID akun dan AZ (gerbang 1);
- (2026-10-30) *key pair* EC2 di ap-south-1 untuk VM *runner*, karena *ladder* dijalankan di VM (24.13.11). VM menyala
  selama hari *ladder* menambah ±US$0,02 per jam (t3.micro US$0,0112 + IPv4 US$0,005 + disk), ±US$0,2 sampai batas
  keras 12 jam: di bawah pembulatan paket S-L6, dan bagian dari permintaan pemilik "Ya, kerjakan" 2026-10-30.

**Audit 2026-10-30 (sebelum *ladder*):** register Part 23 tidak memuat BELUM BERBASIS yang belum diterima (R04, R33, R49,
R51 diterima dengan cek kepekaan). Ada tiga label lemah yang tidak memblokir *ladder*, tetapi harus diberi dasar sebelum
gerbang 2:
- R17: toleransi HPA 0,1 di EKS [P], karena EKS tidak mendokumentasikan *flag* *controller*. Kepekaannya tinggi untuk H3,
  tetapi toleransi itu berlaku sama untuk kedua sinyal.
- R43: `cpu-initialization-period` 5 menit dan `initial-readiness-delay` 30 s di EKS [P]. Kepekaannya tinggi untuk H2;
  bukti di EKS baru datang dari *run* CPU-mati pilot (gerbang 1 c).
- R30: rujukan Schuirmann 1987 dan Berger 1982 belum dicek di sumber asli.

### 24.13.11 Lembar perintah *ladder* EKS (2026-10-30)

Dasar:
- langkah, isi, dan menit: Part 23 §23.8;
- cara: Part 22 §22.6–22.7, yaitu *ladder* dijalankan di VM *runner*, direktori terpisah untuk *ladder* yang bukan
  putaran K, analisis di VM untuk keputusan antarlangkah, lalu diulang di laptop dengan `tools/python312` untuk angka
  resmi (Part 22 butir 21);
- perintah perkakas topik A: 24.10.

Angka hari ini adalah bukti gerbang 1–2, bukan data tesis. Direktori hasil memuat ID akun (`images.env`, `private/`), jadi
tidak di-*commit* sampai disamarkan (I-18; `.gitignore`).

**Laptop (WSL, dari akar repositori), langkah 0:**

| # | Perintah | Catatan |
|---|---|---|
| 0.1 | `P=experiment-results-topik-a-eks; D=$P/ladder; K=$P/ladder-k2b; mkdir -p $D $K`; `cp infrastructure/k2/k2-config.topik-a.aws.example.json $D/k2-config.json` (isi `data_label`) | |
| 0.2 | `K2_AWS_APPLY=1 scripts/k2/aws/create-cluster.sh $D` | cek versi alat dan BD-5 (titik henti); jam klaster dihitung dari sini (batas lunak 8 jam, batas keras 12 jam) |
| 0.3 | `K2_AWS_APPLY=1 scripts/k2/aws/build-push.sh $D` | *image* kind yang sama (ID `59e3d5a9…`); *digest* ECR dicatat |
| 0.4 | `K2_DESIGN=topik-a K2_PLATFORM=eks K2_RESULTS_DIR=$D scripts/k2/install-stack.sh $D/images.env` | |
| 0.5 | `K2_DESIGN=topik-a scripts/k2/gke/prepull.sh $D/images.env` | `ImagePullBackOff` di sini = BD-12 |
| 0.6 | `K2_AWS_APPLY=1 scripts/k2/aws/step0-checks.sh $D` | *exit* 2 = titik henti BD-1; BD-2 → `dq4_allowed_daemonsets` di `$D/k2-config.json` |
| 0.7 | `cp $D/k2-config.json $D/images.env $K/`; `K2_AWS_APPLY=1 scripts/k2/aws/runner-vm.sh create`, lalu `access`, `bootstrap`, `copy`, `push $D $K` | di VM: `~/e-commerce/ladder` dan `~/e-commerce/ladder-k2b` |

**VM (`ssh -i $RUNNER_KEY_FILE ubuntu@<ip>`, `cd ~/e-commerce`), langkah 1–6.** Perintah panjang dijalankan di `tmux`
atau dengan `nohup`, supaya putusnya SSH tidak menghentikannya. Singkatan: `R="python3 scripts/k2/k2_runner.py"`,
`A="python3 scripts/k2/k2_analysis.py"`, `C="python3 scripts/k2/k2_checks.py"`, `S=shipping-rate-service`.

| # | Perintah | Catatan |
|---|---|---|
| 1 | `$R ladder ladder --service $S --rates "10,20,30,40,45,50,55,60,65,75,105" --max-inflight 0 --session L1`; `$A ladder ladder && $A calibrate ladder` | *grid* × C_pred 50; C₁ dari `ladder/analysis/calibration.json` |
| 1b | `$R ladder ladder --service $S --rates "75,105" --max-inflight 0 --metrics-thread --sample-accept-queue --session L1` | laju-mati-T, bukti gerbang 1 (g) |
| 2 | K = ⌈C₁ × 1,0 s⌉; `$R ladder ladder --service $S --rates "<{0,2; 0,4; 0,6} × C₁ sekali, {0,8 … 1,2} × C₁ tiga kali, {1,5; 2; 2,1; 2,5; 3; 4; 5; 6} × C₁>" --max-inflight <K> --session L1` (boleh dipecah dengan K yang sama); `$A ladder ladder && $A calibrate ladder` | putaran 3 bila K belum konvergen (kontinjensi +65 menit) |
| 2b | `$R ladder-k2b ladder --service $S --rates "<2,1 C₁>,<2,1 C₁>,<2,1 C₁>" --max-inflight <K′ = ⌈P × 1,0 s⌉> --session KPRIME`; `$A ladder ladder-k2b` | **direktori terpisah**: di `ladder/` *ladder* ini akan dibaca `calibrate` sebagai putaran K; fraksi lambat = `fraction_bad` − `error_pct`/100 |
| — | isi `ladder/k2-config.json`: `c_slo`, `l_star`, `t_cpu_m`, `base_rate`, `max_inflight` dari `calibration.json` | seperti 24.10 langkah 8 |
| 3 | `$R ladder transient --service $S --config b1-mati --peak <λp>`, lalu `--config b1-hidup`; `$A calibrate ladder` | R03/R04; lalu isi `peak_rate`, `peak_rate_2`, `r` |
| 4 | `$C ladder fresh` | cek 17, deskriptif (`checks/fresh-check-ship.json`) |
| 5 | `$C ladder trigger`, lalu `$C ladder received` | R18; penghitung dari *ladder* |
| 6 | `$C ladder behavior` | cek 6 (`checks/behavior-topik-a.json`) |

**Akhir hari (laptop):**
1. `K2_AWS_APPLY=1 scripts/k2/aws/runner-vm.sh fetch ladder $P` dan `fetch ladder-k2b $P`.
2. `K2_AWS_APPLY=1 scripts/k2/aws/scale-nodegroups.sh down`, lalu `runner-vm.sh stop`.
3. Angka resmi: `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/k2_analysis.py ladder $D`, lalu `calibrate $D`,
   `ladder $K`, dan `k2_checks.py $D trigger|fresh --reuse`.

**Henti:** seketika menurut Part 22 §22.9 A1–A6 dan A8; titik henti BD-1 dan BD-5; batas lunak 8 jam (pemilik memutuskan
lanjut atau berhenti) dan batas keras 12 jam (`scale-nodegroups.sh down`).

### 24.13.12 Uji kind langkah 2b, 4, dan 6 (2026-10-30; DATA KIND, BUKAN DATA TESIS)

**Tujuan:** perintah dan berkas keluaran langkah yang belum pernah berjalan di kind (G-7) bekerja sebelum klaster
berbayar ("*no debugging on paid clusters*", gerbang 3 protokol). Angkanya tidak dibaca: rasio jam WSL 0,88 (F-T1
muncul lagi) dan regangan jam k6 1,07, jadi waktu dan laju kind tidak sebanding.

Pengaturan:
- `K2_DESIGN=topik-a kind-up.sh` ke `experiment-results-topik-a-kind/ladder-tools-2026-10-30/`, dengan `k2-config.json`
  *smoke* 2026-10-29 (angka kind S-L2);
- *image* sama dengan S-L1 (`783d7d3a9b33`);
- bagian *live* di WSL, analisis numpy di Windows dengan `--reuse`, karena Python WSL tidak punya numpy (pola S-L2;
  di VM *runner* numpy dipasang `bootstrap`).

| Langkah | Perintah | Hasil |
|---|---|---|
| 2b cek K′ | `k2_runner.py <D>-k2b ladder --rates "105,105,105" --max-inflight 40 --session KPRIME`; `k2_analysis.py ladder <D>-k2b` | **jalan**, di direktori terpisah; tiga ulangan pada 2,1 × C₁: *goodput* 46,6–49,0 req/s, *shed* 50,8–51,2%, fraksi lambat (`fraction_bad` − `error_pct`/100) 0,021–0,025, p95 *ok* 994–1.001 ms (indikatif) |
| 4 cek 17 | `k2_checks.py <D> fresh` (WSL), lalu `--reuse` (Windows) | **jalan**: 133 *poll*, keduanya `currentMetrics` (Resource CPU dan laju diterima) ada di 133 dari 133, `desired` maks 1, kondisi akhir `ScalingActive` True `ValidMetricFound`; 3 tepi langkah ditemukan dari data k6; selang perubahan nilai HPA median 15 s untuk kedua jalur; *timestamp* Metrics API median 18 s; jeda sampai setengah jalan CPU Resource 30–38 s, laju diterima 38–66 s (indikatif). *Event* HPA: `FailedGetResourceMetric`, `FailedGetPodsMetric`, `FailedComputeMetricsReplicas` masing-masing sekali, yaitu saat HPA baru dipasang sebelum metrik *pod* tersedia |
| 6 cek 6 | `k2_checks.py <D> behavior` | **lolos**: keempat templat (`cpu`, `h2p`, `h3-received`, `h3-served`) tanpa `behavior` dan tanpa toleransi pada objek hasil `--dry-run=server`; sesudahnya `kubectl get hpa` kosong (tidak ada objek dibuat) |

Perubahan kecil dari uji ini: `window` Metrics API diringkas sebagai statistik detik, bukan daftar nilai. Uji
`run_tests.py` 73/73. Klaster kind dihapus ("No kind clusters found"). Data (±11 MB) ada di
`experiment-results-topik-a-kind/ladder-tools-2026-10-30{,-k2b}/` (tidak di-*commit*).

## 24.14 Log *ladder* EKS 2026-10-30 (BUKTI GERBANG 1–2, BUKAN DATA TESIS)

**Ringkasan.**
- *Ladder* Part 23 §23.8 dijalankan di EKS 1.35, ap-south-1, menurut lembar perintah 24.13.11.
- Langkah 0, 1, 1b, 2, dan 2b selesai. K konvergen di putaran pertama dengan *shedding*.
- R04 menurunkan kandidat λp dari 2,1 × C ke 1,8 × C, karena margin λ_runtuh_hidup gagal.
- Transien langkah 3 terputus, dan langkah 4–6 tidak dijalankan. Pukul ±04:00 UTC pemilik menghentikan hari *ladder*,
  setelah ternyata kredit Free Tier akun sudah gugur sebelum klaster dibuat (24.14.6).
- Klaster lalu dihapus atas keputusan pemilik (peralihan P2 → P1, 24.14.6).

Angka di bawah adalah keluaran `k2_analysis.py` dan `k2_checks.py` di laptop (`tools/python312`), dan sama dengan
hitungan di VM. Datanya ada di `experiment-results-topik-a-eks/ladder/` dan `…/ladder-k2b/` (±101 MB). Direktori ini
tidak di-*commit*, karena memuat ID akun (I-18).

### 24.14.1 Linimasa (UTC)

| Waktu | Kejadian |
|---|---|
| 00:33:22 | AWS Organization terbentuk saat pemilik mengaktifkan IAM Identity Center untuk profil SSO CLI `k2` (CloudTrail `CreateOrganization`). Inilah sebab kredit gugur (24.14.6) |
| 00:57–01:03 | Persiapan: *key pair* `k2-runner`; cek kuota (32 vCPU), AZ, dan sisa sumber daya (tidak ada); `aws.env`; uji kering 13 pemanggilan (76 perintah) rc 0. Pemilik: "Go" |
| 01:04:04 | Langkah 0.2 `create-cluster.sh`; jam klaster mulai dihitung. *Preflight* BD-5 lolos |
| 01:21:49 | Klaster siap (±18 menit) |
| 01:22:48–01:23:33 | 0.3 `build-push.sh` |
| 01:23:49–01:27:26 | 0.4 `install-stack.sh` |
| 01:27:35–01:28:27 | 0.5 *pre-pull* |
| 01:28:50 | 0.6 `step0-checks.sh` rc 0, tanpa titik henti |
| 01:29:13–01:43:43 | 0.7 VM *runner* (`create`, `access`, `bootstrap`, `copy`, `push`), termasuk gangguan SSH 01:31–01:38 (D2) |
| 01:44:40–02:15:33 | Langkah 1 (`ship_n1_20261030T014438`) |
| 02:15:36–02:24:00 | Langkah 1b (`ship_n1_20261030T021534`) |
| 02:25:40–03:38 | Langkah 2 (`ship_n1_20261030T022540`, `…T031423`), lalu `ladder` dan `calibrate` di VM |
| 03:40:43 | `ladder/k2-config.json` diisi dari `calibration.json`: c_slo, l_star, t_cpu_m, base_rate, max_inflight |
| 03:40:53–03:51 | Langkah 2b (`ladder-k2b/ladders/ship_n1_20261030T034053`) |
| 03:52:01 | Langkah 3: B1-mati pada 90 req/s dimulai (`transient-ship-b1-mati-spike-p90-035201`) |
| ±03:50 | Pemilik melihat kredit "*Expired*" di Billing; dicek dengan API (24.14.6) |
| 04:00:16–04:00:44 | Hari *ladder* dihentikan atas permintaan pemilik: sesi tmux diputus dan *job* k6 dihapus |
| 04:01–04:03 | `runner-vm.sh fetch` untuk `ladder`, `ladder-k2b`, dan log VM (`ladder/vm-logs/`) |
| 04:03–04:05:46 | `scale-nodegroups.sh down` (keempat *node group* = 0) dan `runner-vm.sh stop` |
| ≤04:14:09 | *Node* terakhir (`infra`) *terminated*; tiga *node* lain sudah *terminated* ±04:08 |
| 04:10:23–04:16:07 | `delete-cluster.sh` atas keputusan pemilik "Ya, hapus klaster" (`ladder/delete-cluster.log`) |

### 24.14.2 Versi dan platform (gerbang 1; BD-3, BD-8)

- **EKS:**
  - EKS 1.35, *platform version* eks.27;
  - `upgradePolicy.supportType` EXTENDED, bawaan dan tidak diminta;
  - server v1.35.9-eks-577a51e dan kubelet v1.35.8, sama di awal setiap *ladder* (A3 lolos).
- **Node:**
  - AMI ami-039098a23ec4192f1 (Ubuntu2404, EKS 1.35; `amiType` CUSTOM lewat eksctl);
  - Ubuntu 24.04.5 LTS, kernel 7.0.0-1014-aws, containerd 2.2.1;
  - `nodeRepairConfig` tidak aktif.
- ***Add-on*:** vpc-cni v1.22.4-eksbuild.10, kube-proxy v1.35.3-eksbuild.62 (mode iptables), coredns
  v1.13.2-eksbuild.62, dan aws-ebs-csi-driver v1.67.2-eksbuild.1 (IRSA, kebijakan rekomendasi eksctl).
- ***Stack*:**
  - *chart* prometheus 29.36.0 dengan *image* v3.13.4 (appVersion *chart* v3.15.0 ditimpa `versions.env`);
  - config-reloader v0.94.1;
  - prometheus-adapter 5.3.0 / v0.12.0;
  - metrics-server *chart* 3.14.0 / v0.9.0 dengan `--metric-resolution=15s`, `--kubelet-use-node-status-port`, dan
    `--kubelet-preferred-address-types=InternalIP,ExternalIP,Hostname`, tanpa `--kubelet-insecure-tls`.
- ***Image*:**
  - shipping-rate-service `sha256:59e3d5a9…606a` dan carrier-mock-service `sha256:3a5fd451…8c10`;
  - *digest* ECR sama dengan ID lokal, repositori IMMUTABLE;
  - `CARRIER_DELAY_SCALE` 1,0.
- ***Allocatable*:** `sut` 7.910m / 58 *pod*; `infra` 3.920m / 58; `load` dan `deps` 1.930m / 29.
- **CPU:** semua *node* AMD EPYC 7R13 (Milan), 2 *thread* per *core* (A2 lolos).
- **Alat:** eksctl 0.231.0; AWS CLI 2.38.1 di laptop dan VM; kubectl v1.35.9; helm v4.3.0; Python 3.12.3 dengan numpy
  1.26.4 di VM; tmux 3.4.
- **VM *runner*:** t3.micro di ap-south-1a, AMI Ubuntu 24.04 ami-0fc5120b2d80d4749 (parameter SSM Canonical).

### 24.14.3 Hasil [BD] langkah 0

| BD | Hasil |
|---|---|
| BD-1 | lolos: APIService `v1beta1.metrics.k8s.io` Available dan `kubectl top nodes` jalan, tanpa `--kubelet-insecure-tls`; aturan cadangan tidak dipakai |
| BD-2 | DaemonSet di `sut`: `aws-node`, `ebs-csi-node`, `kube-proxy`, `prometheus-node-exporter`. Sama dengan daftar DQ4 contoh, jadi tidak ada perubahan |
| BD-3 | disk *boot* 80 GiB gp3, 3.000 IOPS, 125 MB/s, tanpa enkripsi; IMDSv2 *hop limit* 2. Sama dengan asumsi biaya 24.13.5 |
| BD-4 | StorageClass gp2 tidak bertanda *default*; tidak berpengaruh, karena PVC menamai `k2-gp3` |
| BD-5 | lolos: keempat ukuran m6a ditawarkan di ap-south-1a; EKS 1.35 dan AMI Ubuntu 24.04 tersedia |
| BD-8 | kube-proxy mode iptables; versi *add-on* di 24.14.2 |
| BD-9 | volume PVC bertanda `ebs.csi.aws.com/cluster=true`. Volume itu dihapus *driver* EBS CSI saat PVC dihapus (langkah pertama `delete-cluster.sh`), dan daftar sisa berfilter *tag* ini kosong setelah klaster dihapus; filternya cocok |
| BD-11 | **gagal**: kredit akun gugur sebelum *ladder* (24.14.6) |
| BD-12 | lolos: peran tiap *node group* memuat `AmazonEC2ContainerRegistryPullOnly`, `AmazonEKSWorkerNodePolicy`, dan `AmazonSSMManagedInstanceCore`; *pre-pull* dari ECR jalan |

### 24.14.4 Angka *ladder* (keluaran `calibrate` di laptop)

| Angka | Nilai | Aturan / catatan |
|---|---|---|
| C₁ (putaran 1, K = 0) | 50 req/s | p95 915–924 ms dan *error* 0 pada 10–50 req/s; runtuh total pada 55 req/s |
| K | 50 = ⌈50 × 1 s⌉ | R10. Konvergen di putaran 2 (C berubah 0%), jadi tanpa putaran 3 (R11) |
| C_SLO (putaran 2, K = 50) | 50 req/s | sampel gabungan 3 ulangan (R08); p95 925–929 ms pada 50 req/s |
| Kriteria terima K (R11) | **diterima** | *shed* pada C_SLO 0,0%; tidak ada langkah runtuh sampai kandidat λp |
| P | 43,89 req/s | median *goodput* 6 langkah (60 ×3, 75, 100, 105 req/s): 42,70–44,78 |
| ½ × P | 21,94 req/s | ambang runtuh (R45) |
| λ_buta_mati | 55 req/s (runtuh) | putaran 1 |
| λ_runtuh_hidup | 125 req/s (buta) | *goodput* masih 43,42, tetapi penghitung diterima hanya 105,55 dari 125 req/s k6 (< 95%). Pada 150 req/s `up` 0 dan *goodput* 0; pada 200–300 req/s juga tidak Ready |
| L\* | 40 req/s | R16 (0,8 × C_SLO) |
| T_CPU | 232m | R17; sama dengan nilai dari putaran 1 |
| λ0 | 10 req/s | R05 |
| CPU per permintaan pada C | 6,11 ms | |
| Rasio jenuh P / (1,1 × L\*) | 1,140 / **0,997** / 0,887 untuk L\* = 0,7 / 0,8 / 0,9 × C | 23.8; rasio pada 0,8 × C ditulis bersama prediksi H4a sebelum pilot |
| Kandidat λp | 2,1 × C = 105: margin **gagal** (1,25 × 105 = 131,25 > 125), jadi R04 berlaku. 1,8 × C = 90: margin lolos (1,25 × 90 = 112,5 ≤ 125) | R03/R04. Baris kepekaan R04 sudah menyebut kemungkinan ini, yaitu "bila λ_runtuh_hidup < 2,6 × C"; di sini 2,5 × C |
| λp, r | **belum**: syarat transien R03 pada 90 req/s belum diuji | langkah 3 terputus |
| δ, b_perlu, N_perlu | **belum**, karena butuh r. Bila R03 lolos pada r = 1,8: b_perlu = 22, bukan 17 (Part 23 §23.7) [H, belum keluaran `calibrate`] | ±5 blok H3 tambahan ≈ ±US$2,3 [H, 23.7] |
| λp2 (R48) | **belum** dari `calibrate`. Fakta langkah: 75 req/s runtuh tanpa *shedding* (putaran 1) dan tidak runtuh dengan *shedding* (*goodput* 43,24, putaran 2); 75 ≥ λ_buta_mati + 0,1 × C = 60; syarat λp ≥ 1,8 × C bergantung pada λp | |
| Toleransi pemicu (R18), kesegaran jalur Resource (R21, cek 17), cek 6 (R19) | **belum**: langkah 4–6 tidak dijalankan | |

**Langkah 1b (laju-mati-T), bukti gerbang 1 (g):**
- Pada 75 dan 105 req/s *goodput* 0 dan 0,44.
- `up` port metrik minimum 1,00, jadi *scrape* bertahan, padahal Ready minimum 0.
- Penghitung diterima hanya 25,4 dan 26,5 req/s dari 75 dan 105 req/s k6, jadi langkahnya buta.
- Antrean *accept* maksimum 2.049, yaitu *backlog* 2.048 + 1. Polanya sama dengan F-T4 di kind.

**Langkah 2b (cek K′, deskriptif):**
- K′ = ⌈43,89 × 1 s⌉ = 44 pada 105 req/s, 3 ulangan.
- *Goodput* 48,51–48,90 req/s, *shed* 53,4–53,8%, fraksi lambat (`fraction_bad` − `error_pct`/100) 0,098–0,104, dan
  p95 *ok* 1.096–1.101 ms. Tidak ada langkah yang buta.
- Pembanding K = 50 pada 105 req/s (putaran 2): *goodput* 42,83, fraksi lambat 0,354, p95 *ok* 1.384 ms.
- Akibat R10 yang sudah ditulis di Part 23 terlihat di sini: waktu tinggal ≈ K / P > SLO. Angka ini deskriptif; tidak ada
  yang diputuskan darinya.

**Cek `received` (langkah 5, dari data *ladder*, dijalankan di laptop tanpa klaster):** lolos.
- Di bawah C, penghitung diterima = laju k6 (selisih maksimum 0,0), baik dengan maupun tanpa *shedding*.
- Di bawah C, laju selesai = laju diterima (0,0).
- Dengan *shedding*, diterima = selesai + *shed* (selisih maksimum 0,13%).
- Di atas C, laju selesai = laju k6 yang tidak di-*shed* (0,0).

**Transien B1-mati 90 req/s:** terputus di fase beban, ±8 menit setelah mulai. Berkasnya disimpan tanpa keluaran k6
(`ladder/transients/transient-ship-b1-mati-spike-p90-035201/`). `calibrate` tidak membacanya (`transients` kosong), dan
transien ini tidak dipakai.

**Kriteria henti (Part 22 §22.9):**
- A1 tidak terjadi.
- A2 dan A3 lolos.
- A4 lolos: tanpa `dropped_iterations`; `vus_max` 788 di putaran 1, 450 dan 2.250 di putaran 2.
- A5 lolos: `prom_restarts` 0 di keempat *ladder*.
- A6: pemindaian semua *region* ±03:55 hanya menemukan 5 EC2 *ladder*, tanpa sisa RDS, Aurora, atau Lambda.
- A8 tidak terjadi selama langkah. Gangguan SSH terjadi sebelum langkah 1.

### 24.14.5 Jam klaster dan biaya [H, tarif 24.13.5]

- **Jam:**
  - *node*: 01:04:04 sampai ≤04:14, paling lama ±3,2 jam. Ini batas atas, karena *node group* baru dibuat ±10 menit setelah
    01:04;
  - *control plane*: 01:04 sampai 04:16:04, ±3,2 jam;
  - semuanya di bawah batas lunak 8 jam.
- **Biaya:**
  - *node* ±3,1–3,2 jam × US$0,504 ≈ US$1,6;
  - *control plane* ±3,2 jam × US$0,10 ≈ US$0,32;
  - VM *runner* ±2,6 jam menyala ≈ US$0,05;
  - total **±US$1,9–2,0**, di bawah perkiraan S-L6 (±US$3,1) karena hari dihentikan lebih awal.
  Semuanya ditagih tunai, karena kredit sudah gugur (24.14.6). Tagihan sebenarnya dibaca di Billing setelah ±24 jam.
- **Sisa setelah hari ini:** VM *runner* mati (disk 20 GiB, ±US$0,06 per hari) dan *image* ECR (< US$0,1 per bulan).

### 24.14.6 Deviasi dan keputusan pemilik (bertanggal)

| # | Waktu (UTC) | Deviasi | Kata pemilik | Akibat |
|---|---|---|---|---|
| D1 | 2026-10-30, sebelum langkah 0 | S-L5 dilewati | "Belum, mulai saja" | 24.13.10 |
| D2 | 2026-10-30 01:38:33–01:38:39 | Port 22 SG VM *runner* dibuka ke 0.0.0.0/0 selama 6 s untuk membaca IP asal SSH pemilik (`$SSH_CLIENT`), lalu dikunci ke /32 itu. SG kini memuat tiga /32 pemilik, bukan satu (I-16), karena jaringan pemilik keluar lewat beberapa IP: checkip.amazonaws.com memberi dua IP berbeda dalam 30 permintaan, dan IP ke Mumbai berbeda lagi. Kunci *host* diverifikasi dari `get-console-output` sebelum koneksi pertama | "Buka sebentar, kunci /32" | tiga aturan /32 tetap ada selama VM ada |
| D3 | 2026-10-30 ±04:00 | Hari *ladder* dihentikan setelah langkah 2b: langkah 3 terputus, langkah 4–6 tidak dijalankan. Ini bukan titik henti tertulis (bukan A1–A8, BD-1, BD-5, atau batas jam); pemilik berhenti setelah kredit gugur | "matika terlebih dahulu, terus ini gimana?????" | langkah 3–6 dijalankan di hari lain, di klaster baru |
| D4 | 2026-10-30 | BD-11 gagal, jadi peralihan P2 → P1 menurut syarat tertulis 24.13.7 | "Ya, hapus klaster" | klaster dihapus 04:16:04 UTC (`delete-cluster.log`). Langkah 3–6, pilot, dan kampanye memakai klaster baru per tahap; versi *platform* dan *image* *node* klaster baru dicatat; pergeseran C_SLO ditangkap R09 |

**Kredit Free Tier gugur (dasar D3 dan D4).**
- **Yang terlihat:** pukul ±03:50 pemilik melihat semua kredit Free Tier akun berstatus *Expired* di Billing → Credits,
  dengan tanggal kedaluwarsa 2026-10-30.
- **Cek baca-saja:**
  - `aws freetier get-account-plan-state` memberi `accountPlanType` PAID dan sisa kredit 0;
  - CloudTrail mencatat `CreateOrganization` pukul 00:33:22 UTC, enam detik sebelum *instance* IAM Identity Center
    dibuat, yaitu saat pemilik memasang profil SSO CLI untuk *ladder*.
- **Dasar:** menurut [AWS Free Tier Terms](https://aws.amazon.com/free/terms/), akun Free Plan yang masuk AWS
  Organizations dinaikkan ke Paid Plan dan "*will no longer be able to use or earn credits*". Dok Billing
  [*Choosing a plan*](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) menyebut
  bergabung ke Organizations sebagai pemicu kenaikan otomatis. Kedua dokumen tidak menyebut secara eksplisit bahwa
  kredit yang sudah didapat hangus, tetapi API akun dan konsol menunjukkan bahwa itulah yang terjadi.
- **Koreksi 2026-10-30 (diingatkan pemilik):** akun ini sudah berplan **Paid** sebelum *ladder*.
  - Buktinya: tangkapan layar pemilik 2026-10-29 menunjukkan plan Paid, aktif, dengan sisa kredit, dan pemilik
    menyebutnya "*paid plan account*" saat mengajukan kuota.
  - Jadi kalimat Terms di atas, yang tentang akun *Free Plan*, bukan mekanisme yang persis. Yang terjadi: akun **Paid**
    yang masih punya kredit Free Tier membuat Organization, dan kreditnya gugur pada hari yang sama.
  - Dokumentasi yang dibaca 2026-10-30 hanya menyebut bahwa bergabung ke Organizations menghentikan pengumpulan kredit
    (FAQ). Bukti bahwa kredit yang sudah ada ikut gugur pada akun Paid adalah kejadian di akun ini sendiri.
- **Akibat:** seluruh biaya hari *ladder* ditagih tunai, karena Organization terbentuk 31 menit sebelum klaster.
- **Bagaimana ini terjadi:** lembar persiapan menawarkan `aws configure sso` tanpa peringatan ini. `aws login`, opsi lain
  yang ditawarkan, tidak membuat Organization.
- **Status:** atas permintaan pemilik ("Ajukan lah kasusnya"), kasus *Account and billing* (Billing → *Credits &
  Promotions*, *General question*, kontak web, janji respons ≤ 24 jam) diajukan 2026-10-30 04:27 UTC untuk meminta
  pemulihan kredit. Nomor kasus ada di catatan privat pemilik. Sebelum kasus dibuat, asisten AI Support Center menjawab
  otomatis bahwa kredit yang gugur karena masuk Organization "*cannot be reinstated*". Itu bukan keputusan petugas.
  **Jawaban kasus (2026-10-30, juga dibuat AI generatif AWS):** kredit tidak dapat dipulihkan; akun Paid tidak dapat
  diturunkan ke Free, juga bila Organization dihapus; kasus disetel *Pending Customer Action* (tertutup sendiri bila
  tidak dibalas). Saran AWS Educate dan Activate di jawaban itu belum diverifikasi sebagai sumber kredit untuk topik A.
  **Balasan pemilik 2026-10-30 04:45 UTC** ("Ya, kirim"): meminta peninjauan oleh petugas manusia, dan bila kredit tetap
  tidak dapat dipulihkan, *courtesy credit* sekali untuk biaya 2026-10-30 (±US$2). Jawaban belum ada.

### 24.14.7 Temuan implementasi (tanpa perubahan lingkup)

- **E1 `runner-vm.sh create`:** `run-instances` pertama gagal dengan "Invalid IAM Instance Profile name", karena
  *instance profile* baru berumur 3 s (konsistensi akhir IAM). Perintah yang sama berhasil 23 s kemudian. Usul: tunggu
  `aws iam wait instance-profile-exists`, lalu ulangi `run-instances` beberapa kali.
- **E2 SSH ke VM:** `RUNNER_SSH_CIDR` dari checkip tidak cukup bila jaringan pemilik keluar lewat beberapa IP (D2). Usul:
  Session Manager (SSM) tanpa port 22, atau langkah "buka sebentar" yang tertulis.
- **E3 `install-stack.sh`:** komentar kepalanya menyebut `stack-versions.json`, tetapi kodenya tidak menulis berkas itu.
  Versi diambil dari `helm list -A -o json` (`step0/helm-releases.json`).
- **E4 eksctl 0.231.0:** memperingatkan "*Auto Mode will be enabled by default in an upcoming release*". Versi terkunci
  tidak terpengaruh, tetapi sebelum eksctl dinaikkan, Auto Mode harus dimatikan secara eksplisit di
  `eksctl-cluster.yaml`.
- **E5 `upgradePolicy.supportType`:** nilai bawaannya EXTENDED. Untuk klaster P1 yang singkat ini tidak berpengaruh
  selama 1.35 masih dalam *standard support*.
- **E6 `aws.env` laptop:** memuat `AWS_PROFILE=k2`. VM memakai peran *instance*, dan `copy` tidak membawa `aws.env`.
- **E7 kredensial:** untuk akun Free Tier, IAM Identity Center dan Organizations tidak boleh diaktifkan (D3, D4). Padanan
  tanpa Organization: `aws login`, atau kunci IAM *user* yang dipasang pemilik sendiri.
- **E8 teks tempel:** klaim bahwa ap-south-1a tidak menawarkan m6a.xlarge tidak terkonfirmasi;
  `describe-instance-type-offerings` menunjukkan ketiga AZ menawarkan keempat ukuran. NODE_AZ = ap-south-1a menurut
  aturan abjad Part 22 §22.6 #16.
- **E9 penghentian manual:** `tmux send-keys C-c` tidak menghentikan `k2_runner.py` yang sedang menunggu. Yang diperlukan
  adalah `kill-session` dan menghapus *job* k6; kalau tidak, *job* k6 dapat berjalan lagi saat *node group* dinaikkan.

### 24.14.8 Usulan untuk gerbang 1–2 (belum dicentang; keputusan pemilik)

- **Gerbang 1 (lembar konstruk), bukti EKS:**
  - (b) penghitung diterima sama untuk K = 0 dan K > 0 di bawah C: cek `received` lolos dengan hitungan persis. Usul:
    **ditutup untuk EKS**;
  - (e) "mati" = tanpa *admission control*, dan *pod* yang runtuh tidak Ready: pada putaran 1, 55–105 req/s, Ready
    minimum 0. Usul: ditutup. Transien B1-mati tetap diperlukan untuk R03;
  - (f) laju selesai tidak memuat yang ditolak dan sama dengan laju diterima di bawah C: cek `received` lolos. Usul:
    ditutup;
  - (g) *scrape* laju-mati-T bertahan, tetapi penghitung kurang karena antrean *accept* (langkah 1b, sama dengan F-T4).
    Usul: ditutup;
  - (a), (c), (d) tetap terbuka, karena butuh transien dan pilot.
- **[BD] langkah 0:**
  - BD-1, BD-2, BD-3, BD-4, BD-5, BD-8, dan BD-12 terjawab;
  - BD-9: terjawab: *tag* ada di langkah 0, volume PVC terhapus bersama PVC, dan daftar sisa kosong;
  - BD-11 gagal (D4).
- **Gerbang 2 (register):**
  - **Sudah terukur di EKS**, diusulkan masuk register:
    - R05 (λ0);
    - R08, R10, dan R11 (C_SLO, K, terima K);
    - R16 (L\*) dan R17 (T_CPU);
    - R45 (P dan ½ × P);
    - λ_buta_mati dan λ_runtuh_hidup;
    - rasio jenuh (kepekaan R16);
    - K′ (akibat R10, deskriptif).
  - **Masih terbuka:**
    - R03/R04 (λp dan r, dari transien);
    - δ, b_perlu, dan N_perlu;
    - R48 (λp2);
    - R18 (toleransi pemicu), R21 (cek 17), dan R19 (cek 6);
    - R09 di hari pilot.

  Gerbang 2 belum dapat lolos sebelum langkah 3–6 selesai.

### 24.14.9 Langkah berikutnya

1. **Kasus *billing*:** sudah diajukan 2026-10-30 04:27 UTC (24.14.6); tunggu jawaban petugas. Jangan hapus
   Organization atau IAM Identity Center sebelum kasus dijawab, atau selama profil `k2` masih dipakai.
2. **Lanjutan *ladder*** (langkah 3–6) di klaster baru (P1):
   - langkah 0 lembar 24.13.11 (±40 menit);
   - langkah 3 dengan `--peak 90`, lalu `calibrate`, lalu isi `peak_rate`, `peak_rate_2`, dan `r`;
   - langkah 4–6.

   Perkiraannya ±2,2 jam dan ±US$1,4 tunai [H]. Sebelum mulai diperlukan persetujuan biaya dari pemilik, dan keputusan
   apakah C_SLO diukur ulang singkat di klaster baru seperti R09. Angka langkah 1–2 berasal dari klaster yang sudah
   dihapus.
3. **VM *runner* dan repositori ECR** tetap ada: VM dalam keadaan mati, repositori murah. Untuk klaster baru,
   `runner-vm.sh access` harus diulang.

## 24.15 Aturan menjaga kredit AWS (pemilik 2026-10-30)

> Dibuat atas permintaan pemilik ("make sure bikin aturan SUPAYA CREDIT GA ILANG KAYAK SEBELUMNYA") setelah kredit akun
> lama gugur (24.14.6), untuk akun AWS baru pemilik (Free plan, kredit Free Tier aktif). Setiap butir diperiksa di
> dokumentasi resmi AWS pada 2026-10-30; sumbernya di 24.15.5. Butir yang tidak dijawab dokumentasi ditandai **belum
> dicek**. Ini aturan operasional, bukan perubahan lingkup Part 23. Angka kredit dan ID akun tetap di catatan privat.

### 24.15.1 Yang menghanguskan, memutus, atau membatalkan kredit [F]

| Pemicu | Akibat menurut dokumentasi |
|---|---|
| Bergabung ke **AWS Organizations**: membuat, bergabung, atau menerima undangan | Akun Free naik ke Paid dan "*will no longer be able to use or earn credits*" (Free Tier Terms). **Akun Paid juga:** akun lama sudah Paid, dan kreditnya tetap gugur pada hari Organization dibuat (2026-10-30, 24.14.6) |
| Mengaktifkan **IAM Identity Center** dari akun mandiri lewat jalur bawaan | Jalur ini membuat *organization* baru; halaman Identity Center sendiri menulis bahwa pada akun *free tier* akun naik ke Paid dan "*Your free tier credits expire immediately*". `aws configure sso` memerlukan Identity Center |
| **AWS Control Tower** *landing zone* | Naik ke Paid; aktivitas pengumpulan kredit gugur. Nasib kredit yang sudah ada: **belum dicek** |
| AWS Partner Network, kontrak Professional Services, Enterprise Agreement, AWS Skill Builder Team, penetapan HIPAA/SEC | Naik ke Paid otomatis. Akibat pada kredit tidak disebut, jadi diperlakukan seperti Organizations |
| *Quota request templates* (Service Quotas) | Hanya bisa dipakai di dalam AWS Organizations |
| "*Activate advanced features*" (akun pengalaman baru) | Harus *upgrade* dulu, tidak dapat dibatalkan, dan pemilik menjadi administrator *organization*. FAQ menulis kredit tetap terpakai, tetapi ini bertentangan dengan butir Organizations di Terms, jadi dilarang |
| Kredit habis pada Free plan | Akun ditutup atau ditangguhkan; data disimpan 90 hari, lalu dihapus. Tidak ada tagihan |
| Free plan berakhir, 6 bulan setelah akun dibuka | Sama. Tanggalnya: `accountPlanExpirationDate` |
| Kredit kedaluwarsa | 12 bulan menurut Terms (FAQ juga menulis 6 bulan; layar Billing akun baru menunjukkan 12 bulan) |
| Kelayakan | FAQ: tidak berhak atas Free plan atau kreditnya bila "*have an existing AWS account or have previously had one*". Promotional Credit Terms: kredit batal bila akun dibuat semata untuk kredit, dan AWS berhak membatalkan kredit kapan saja. Risiko ini di luar kendali teknis; aturan di bawah tidak dapat mencegahnya |

**Yang tidak menghanguskan:** *upgrade* manual ke Paid. Sisa kredit "*will automatically apply to future AWS bills until
they expire*" (FAQ). *Upgrade* tidak dapat dibatalkan, dan di Paid pemakaian di atas kredit ditagih ke kartu. Mengajukan
kenaikan kuota biasa (bukan lewat *template*) tidak ada di daftar pemicu.

### 24.15.2 Aturan (wajib, mulai 2026-10-30)

1. **Dilarang tanpa keputusan pemilik yang tertulis dan bertanggal:**
   - semua pemicu di 24.15.1: Organizations, IAM Identity Center, `aws configure sso`, Control Tower, *quota request
     templates*, APN, Professional Services, EA, Skill Builder Team, HIPAA/SEC, dan "*Activate advanced features*";
   - `aws freetier upgrade-account-plan` dan tombol "*Upgrade plan*".

   *Upgrade* ke Paid hanya boleh sebagai keputusan sadar pemilik, misalnya bila kredit diperkirakan habis di tengah
   kampanye. Sesudahnya `EXPECTED_PLAN=PAID`.
2. **Kredensial CLI hanya dengan `aws login` atau *access key* IAM user** yang dibuat sendiri oleh pemilik:
   - `aws login` butuh AWS CLI ≥ 2.32.0; versi terkunci 2.38.1 memenuhi;
   - sebagai *root*, tidak perlu izin tambahan;
   - sebagai IAM user, perlu *managed policy* `SignInLocalDevelopmentAccess`;
   - nama profil baru, bukan `k2` (profil SSO akun lama).

   Asisten tidak pernah memegang kredensial.
3. **Sebelum menyarankan atau menjalankan apa pun yang mengubah pengaturan akun, identitas, *billing*, *organization*,
   atau plan,** asisten membaca dokumentasi resmi tentang akibatnya pada plan dan kredit, menunjukkan sumbernya, lalu
   menunggu pemilik. Bila dokumentasi tidak menjawab, asisten menulis "belum dicek".
4. **Setiap hari *cloud* dibuka dengan cek plan.** Perintahnya `aws freetier get-account-plan-state --region us-east-1`,
   dan plan, status, sisa kredit, serta tanggal kedaluwarsa dicatat di log. Skrip melakukannya otomatis (24.15.4). Bila
   cek gagal, tidak ada yang dinyalakan, dan pemilik yang memutuskan.
5. **`MIN_CREDITS_USD` di `aws.env` diisi perkiraan tunai [H] tahap yang akan dimulai.** Tahap tidak dimulai bila sisa
   kredit lebih kecil, atau bila plan berakhir sebelum tahap selesai.
6. **Akhir setiap hari *cloud*:**
   - *node group* di 0 atau klaster dihapus, sesuai rencana;
   - VM *runner* dimatikan;
   - ±24 jam kemudian, kredit terpakai di Billing → Credits dibandingkan dengan perkiraan.
7. **Peringatan *billing* diaktifkan dan alamatnya dicek:** Billing → Preferences → Alert preferences → "*Receive AWS
   Free Tier alerts*". Peringatan ini dikirim pada 85% batas per layanan. Free plan juga mengirim email berkala tentang
   sisa kredit.
8. **Hanya layanan dari *runbook*.** EKS, EC2, EBS, ECR, ELB, CloudShell, Service Quotas, Budgets, CloudFormation, IAM,
   dan Systems Manager ada di daftar Free plan. Tidak memakai Spot, Marketplace, Savings Plans, atau Reserved Instances.

### 24.15.3 Cek dulu: akun baru dibuat lewat jalur pendaftaran yang mana [F]

AWS punya dua jalur pendaftaran.

| | *Sign up for AWS (new)* | *Sign up for AWS (advanced)* |
|---|---|---|
| Masuk | Google, GitHub, Apple, atau Amazon; tanpa *root user* | email dan kata sandi *root* |
| Konsol | menu proyek dan AWS Settings, tanpa pemilih *Region* | ada pemilih *Region* |
| *Region* | **ditetapkan AWS dari negara alamat kontak:** us-east-2, eu-north-1, atau ap-southeast-2 (tabel dok per 2026-08-18; India dan Indonesia di tabel Sydney). "*You cannot modify your AWS Region.*" Mumbai tidak ada | bebas, termasuk ap-south-1 |
| *Organization* | proyek sudah berada di *organization* yang dikelola AWS. SCP Free Tier mengizinkan `eks:*`, `ec2:*`, `iam:*`, dan `servicequotas:*`, serta menolak antara lain `sso:CreateInstance` dan Spot | tidak ada sampai dibuat sendiri, dan membuatnya menghanguskan kredit |

**Akibat untuk topik A.** Bila akun baru memakai jalur *new*, ap-south-1 (R25) tidak dapat dipakai. *Region*-nya
ditetapkan AWS, jadi ini deviasi bertanggal yang menyangkut harga dan R25, dan pemilik yang memutuskan. Langkah kuota
yang diberikan 2026-10-30 (pilih *Region* Mumbai) hanya berlaku untuk jalur *advanced*.

**Jawaban pemilik 2026-10-30:** akun baru dibuat dengan email dan kata sandi, yaitu jalur *advanced*. Jadi ap-south-1
(R25) tetap dapat dipakai, dan langkah kuota L-1216C47A berlaku. Akibatnya juga: tidak ada *organization* sampai dibuat
sendiri, jadi aturan 1 di 24.15.2 berlaku penuh. Bila `aws.env` masih menunjuk akun lama (profil `k2`, plan PAID,
kredit 0), `credit_guard` menolak jalan, karena plan ≠ `EXPECTED_PLAN`.

**Kuota akun baru (BD-6 diulang), 2026-10-30:**
- Pemilik mengajukan kenaikan L-1216C47A di ap-south-1 ke 32 pada 10:57:11 UTC lewat CloudShell. Status `PENDING`
  berubah menjadi `CASE_OPENED`, artinya Service Quotas membuka kasus Support. Dokumentasi tidak menjanjikan waktu.
- Nilai kuota yang berlaku 16 vCPU: nilai bawaan akun ini, bukan 5 seperti tabel dokumentasi EC2. Angka 16 cukup untuk
  keempat *node group* (16 vCPU), tetapi tidak cukup bila VM *runner* t3.micro (2 vCPU) menyala bersamaan, yaitu 18.
  Opsi `sut` m6a.4xlarge (R58) butuh 26.
- t3 masuk kuota yang sama: inferensi dari nama kuota "(A, C, D, H, I, M, R, T, Z)", tidak dinyatakan eksplisit di
  dokumentasi.
- *Ladder* menunggu kasus ini dijawab.
- **2026-10-31: disetujui.** `get-service-quota` di CloudShell memberi nilai berlaku 32 vCPU (pemilik). Cukup untuk 18
  (16 vCPU *node group* + 2 *runner*) maupun 26 (`sut` m6a.4xlarge).

**Plan akun baru, 2026-10-30 (`aws freetier get-account-plan-state` di CloudShell, setelah pengajuan kuota):**
- Hasilnya `accountPlanType` **PAID**, status ACTIVE, dan sisa kredit utuh (angkanya di catatan privat).
- Sebabnya **belum diketahui**:
  - menurut "*Choosing a plan*", plan bisa dipilih saat mendaftar, dan kredit pendaftaran diberikan "*regardless of
    your account plan*";
  - pengajuan kuota dan kasus Support tidak ada di daftar pemicu *upgrade*;
  - FAQ menulis akun baru otomatis masuk Free plan, jadi kedua halaman tidak selaras.
- **Akibatnya:**
  - akun tidak ditutup saat kredit habis, dan pemakaian di atas kredit ditagih ke kartu ("*Pay for charges that exceed
    the credit balance*");
  - tidak ada batas Free plan 6 bulan;
  - plan Paid tidak dapat kembali ke Free.
- **Penyesuaian:**
  - `EXPECTED_PLAN=PAID` di `aws.env` dan `aws.env.example`, sehingga perlindungan utama sekarang lantai
    `MIN_CREDITS_USD` (aturan 5);
  - larangan aturan 1 tetap berlaku penuh. Akun lama juga Paid dan masih punya kredit, lalu kreditnya gugur saat
    Organization dibuat (24.14.6, koreksi). Akun baru berada di keadaan yang sama dengan akun lama sebelum kejadian itu.
- **Tambahan untuk aturan 7 (anjuran, belum dikerjakan):** satu *cost budget* AWS Budgets dengan ambang *Absolute
  value* di bawah sisa kredit dan peringatan email.
  - Dokumentasi membedakan "*Use unblended costs*" (biaya saat pemakaian) dari "*Use net unblended costs*" (sesudah
    kredit). Bahwa *unblended* berarti sebelum kredit adalah inferensi; cek di konsol.
  - Biaya Budgets: belum dicek.
  - *Budget action* jenis SCP tidak dipakai, karena hanya untuk *management account* (Organizations).

### 24.15.4 Pengaman di skrip (2026-10-30, belum di-*commit*)

- **Fungsi:** `credit_guard` di `scripts/k2/aws/common.sh` membaca plan lewat API Free Tier (us-east-1) dan berhenti
  dengan kode 1 kecuali plan = `EXPECTED_PLAN`, status ACTIVE, dan sisa kredit ≥ `MIN_CREDITS_USD`. Kesalahan API juga
  menghentikannya.
- **Dipanggil sebelum** `create-cluster.sh`, `scale-nodegroups.sh up`, dan `runner-vm.sh create|start`. Tidak dipanggil
  pada *down*, *stop*, atau *delete*, jadi tidak pernah menghalangi penghematan.
- **Peran VM *runner*** mendapat `freetier:GetAccountPlanState` (aksi baca, *resource* `*`, Service Authorization
  Reference), karena `run-campaign-vm.sh` menjalankan `scale-nodegroups.sh up` di VM.
- **Pengaturan:**
  - `aws.env.example`: `EXPECTED_PLAN=PAID` (sejak plan akun terbaca PAID, 24.15.3) dan `MIN_CREDITS_USD=1`, yaitu
    lantai di VM: kredit belum habis;
  - `aws.env` pemilik: `MIN_CREDITS_USD=REPLACE_ME`, sehingga skrip menolak jalan sampai diisi.
- **Diuji:**
  - dengan `aws` tiruan, tujuh kasus: FREE dengan kredit cukup, sama dengan batas, kurang, PAID dengan kredit 0 (kasus
    2026-10-30), EXPIRED, kredit `None`, dan kesalahan API. Semua sesuai;
  - uji kering ketiga skrip menampilkan cek ini sebelum perintah yang menyalakan sumber daya;
  - belum diuji terhadap API sungguhan di akun baru. Panggilan yang sama berhasil di akun lama pada 2026-10-30.
- **Batasnya:** skrip tidak dapat menghalangi klik di konsol. Untuk itulah aturan 1–3.

### 24.15.5 Sumber (dibaca 2026-10-30)

- AWS Free Tier Terms, https://aws.amazon.com/free/terms/
- AWS Free Tier FAQs, https://aws.amazon.com/free/free-tier-faqs/
- AWS Promotional Credit Terms, https://aws.amazon.com/awscredits/
- *Choosing a plan*, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html
- *Tracking Free Tier usage*, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/tracking-free-tier-usage.html
- *Enable IAM Identity Center*, https://docs.aws.amazon.com/singlesignon/latest/userguide/enable-identity-center.html
- *Configure SSO* (CLI), https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html
- `aws login`, https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html
- API Free Tier (GetAccountPlanState, UpgradeAccountPlan),
  https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_Operations_AWS_Free_Tier.html
- Aksi IAM Free Tier, https://docs.aws.amazon.com/service-authorization/latest/reference/list_awsfreetier.html
- *Quota request templates*, https://docs.aws.amazon.com/servicequotas/latest/userguide/organization-templates.html
- Pengalaman baru:
  - https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html
  - https://docs.aws.amazon.com/accounts/latest/reference/project-regions.html
  - https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html
  - https://docs.aws.amazon.com/accounts/latest/reference/scps-and-rcps-for-projects.html
  - https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html

## 24.16 Log *ladder* EKS 2026-10-31, akun baru (BUKTI GERBANG 1–2, BUKAN DATA TESIS)

**Ringkasan.**
- Langkah 2–6 Part 23 §23.8 dijalankan di klaster EKS 1.35 baru (ap-south-1) pada akun AWS baru pemilik, yang
  kreditnya berlaku untuk EKS dan EC2 (BD-11, kata pemilik 2026-10-31). Langkah 1 dan 1b tidak diulang: datanya disalin
  dari 2026-10-30 (24.16.8 D9).
- Semua langkah selesai dengan rc 0 dan tanpa titik henti A1–A8.
- K = 50 diterima. **C_SLO = 45 req/s**, sedangkan C₁ = 50 (putaran 1 klaster 10-30). Perubahan tepat 10%, jadi masih
  "konvergen" menurut aturan ≤ 10%.
- Margin λp gagal pada 2,1 × C dan 1,8 × C, jadi R04 menurunkan λp ke **67,5 req/s (r = 1,5)**. Transien B1 pada 67,5
  memenuhi R03. Akibatnya **b_perlu = 36** dan λp2 gugur (syarat λp ≥ 1,8 × C tidak terpenuhi).
- Cek 17, cek pemicu, cek `received`, dan cek 6 lolos.
- Temuan utama: CPU per permintaan *pod* `shipping-rate-service` ±40% lebih tinggi daripada di klaster 10-30, walaupun
  *image*, versi, konfigurasi, dan tipe *node* sama (24.16.6). Penyebabnya belum diketahui.
- Klaster dihapus (P1) dan VM *runner* dimatikan pada akhir hari, sesuai paket yang disetujui pemilik.

Data ada di `experiment-results-topik-a-eks/ladder-2026-10-31/` (±131 MB, tidak di-*commit* karena memuat ID akun,
I-18). Angka di bawah adalah keluaran `k2_analysis.py` dan `k2_checks.py` di laptop (`tools/python312`; `trigger` dan
`fresh` dengan `--reuse`, `received` langsung). Hasilnya identik dengan hitungan di VM, kecuali `trigger_check` di
`calibration.json`, yang baru terisi di laptop karena `calibrate` di VM berjalan sebelum langkah 5. Skrip diagnosa dan
linimasa kerja ada di `analysis/diagnosa/`.

### 24.16.1 Linimasa (UTC)

| Waktu | Kejadian |
|---|---|
| 06:33 | Pemilik menyetujui paket: direktori hasil baru dengan salinan putaran 1 dan 1b; tanpa langkah 2b; SSH /32; langkah 0, 2, 3–6; D1 diterima lagi untuk hari ini; klaster dihapus dan VM dimatikan di akhir hari |
| ±06:38 | Pemilik masuk dengan `aws login` ke profil baru `topik-a` (bukan `k2`) |
| 06:41:12 | Cek baca-saja akun baru: bukan akun lama; plan PAID, ACTIVE, kredit di atas lantai `MIN_CREDITS_USD`; tidak ada Organization (`AWSOrganizationsNotInUseException`) dan tidak ada *instance* IAM Identity Center; kuota 32 vCPU; ketiga AZ menawarkan keempat ukuran m6a dan t3.micro; tidak ada sisa sumber daya |
| ±06:42 | *Key pair* `k2-runner` diimpor dari kunci publik yang sudah ada di laptop (permintaan pemilik); `aws.env` diisi; uji kering rc 0 |
| 06:43:07–06:43:51 | `build-push.sh`: *digest* sama dengan 10-30, repositori IMMUTABLE |
| 06:44–06:44:59 | `runner-vm.sh create`: *credit guard* lolos; E1 terulang (24.16.9), lalu berhasil setelah `aws iam wait instance-profile-exists` |
| ±06:46 | Dua /32 tambahan untuk SSH; kunci *host* diverifikasi dari `get-console-output`; port 22 tidak pernah dibuka ke 0.0.0.0/0 |
| 06:46:14 | `create-cluster.sh` mulai; jam klaster dihitung dari sini. *Credit guard* dan *preflight* BD-5 lolos |
| 06:54–06:57 | *Add-on* vpc-cni, kube-proxy, coredns; 06:57:23 empat *stack* *node group* |
| ±07:00 | `sut`, `load`, `deps` ACTIVE. *Node* `infra` (06:58:24) tidak pernah mendaftar (D5) |
| ±07:21 | Pemilik: "Terminate, biar diganti". *Node* pengganti Ready 07:24:44 |
| 07:23:57 | eksctl berhenti karena batas waktu *waiter* (D6); 07:25:37–07:26:39 *add-on* EBS CSI dan catatan gerbang 1 diselesaikan dengan perintah yang sama |
| 07:2x–07:31:37 | `install-stack.sh`, *pre-pull*, `step0-checks.sh` rc 0 |
| 07:31–07:34:59 | VM *runner*: `access`, `bootstrap`, `push` |
| 07:35:18–08:48:57 | Langkah 2, sesi `L2` (`ship_n1_20261031T073518`, `…T082347`), lalu `ladder` dan `calibrate` |
| 08:50:31 | `k2-config.json` diisi (c_slo, l_star, t_cpu_m, base_rate, max_inflight); langkah 3 B1-mati pada 67,5 req/s |
| 09:09:36–09:30:41 | Langkah 3 B1-hidup pada 67,5 req/s, lalu `calibrate` |
| ±09:15 | Pemilik menyetujui cek CPU per *node* (D8) |
| 09:31:16 | `k2-config.json` diisi peak_rate 67,5 dan r 1,5; langkah 4 (`fresh`) |
| 09:45:52–10:04:43 | Langkah 5 `trigger` |
| 10:04:43–10:05:02 | Langkah 5 `received` dan langkah 6 `behavior` |
| 10:05:49–±10:09:15 | Cek CPU per *node* |
| 10:11:54–10:18:44 | `runner-vm.sh fetch` hasil dan log VM (`vm-logs/`) |
| 10:21:23 | `delete-cluster.sh` mulai; 10:21:40 `runner-vm.sh stop` |
| 10:26:52 | PVC tertahan; `prometheus-server` diturunkan ke 0 (D10); eksctl mulai menghapus *node group* |
| 10:28:39–10:33:40 | Keempat *node* *terminated* |
| 10:39:03 | Klaster terhapus; daftar volume dan *stack* kosong (10:39:05) |
| 10:39:54–10:39:55 | Inventaris akhir: hanya VM *runner* (*stopped*, disk 20 GiB), dua repositori ECR, dan *security group* VM; plan PAID, ACTIVE (angka kredit di catatan privat) |

### 24.16.2 Versi dan platform (gerbang 1)

Semuanya sama dengan 24.14.2. Ini dicek dengan `diff` atas `versions.json`, `metadata.json`, `eksctl-cluster.yaml`,
`images.env`, dan `k2-config.json` (selain angka isian *ladder*):
- EKS 1.35 *platform version* eks.27, `upgradePolicy` EXTENDED; server v1.35.9-eks-577a51e, kubelet v1.35.8 (A3 lolos);
- AMI ami-039098a23ec4192f1, kernel 7.0.0-1014-aws;
- *add-on* vpc-cni v1.22.4-eksbuild.10, kube-proxy v1.35.3-eksbuild.62, coredns v1.13.2-eksbuild.62, aws-ebs-csi-driver
  v1.67.2-eksbuild.1 (dipasang manual, D6);
- *chart* dan *image* *stack* sama; *image* layanan `sha256:59e3d5a9…606a` dan `sha256:3a5fd451…8c10`;
- semua *node* AMD EPYC 7R13 (A2 lolos); *allocatable* sama.

### 24.16.3 Hasil [BD] langkah 0

- BD-1 lolos: Metrics API Available, tanpa `--kubelet-insecure-tls`.
- BD-2: DaemonSet di `sut` sama dengan 10-30 (`aws-node`, `ebs-csi-node`, `kube-proxy`, `prometheus-node-exporter`).
- BD-5 lolos; BD-9 lolos (*tag* `ebs.csi.aws.com/cluster` ada pada volume PVC); BD-12 lolos.
- BD-11 untuk akun baru: kredit berlaku untuk EKS dan EC2 (kata pemilik). Plan dan kredit dicek dengan API sebelum setiap
  perintah yang menyalakan sumber daya; angkanya ada di catatan privat.

### 24.16.4 Angka *ladder* (keluaran `calibrate` di laptop)

| Angka | 2026-10-31 | 2026-10-30 (24.14.4) | Catatan |
|---|---|---|---|
| C₁ (putaran 1, K = 0) | 50 req/s | 50 req/s | salinan data 10-30 (D9) |
| K | 50 | 50 | `--max-inflight 50`; R11 diterima (*shed* pada C_SLO 0,0%, tanpa runtuh sampai λp) |
| C_SLO (putaran 2, K = 50) | **45 req/s** | 50 req/s | pada 50 req/s *shed* 14,0 / 14,9 / 16,0%; perubahan terhadap C₁ tepat 0,10, jadi "konvergen" (≤ 10%) |
| P | 41,82 req/s | 43,89 req/s | median *goodput* langkah 60 ×3 dan 75 req/s (40,92–42,38) |
| ½ × P | 20,91 req/s | 21,94 req/s | |
| λ_buta_mati | 55 req/s | 55 req/s | putaran 1 (salinan) |
| λ_runtuh_hidup | **100 req/s** (runtuh) | 125 req/s (buta) | pada 100 req/s *goodput* 2,62 dan `up` 0 |
| L\* | 36 req/s | 40 req/s | R16 |
| T_CPU | **304m** | 232m | R17; dari putaran 1 (K = 0, data 10-30): 211m |
| λ0 | 9,0 req/s | 10 req/s | R05 |
| CPU per permintaan pada C | 8,25 ms | 6,11 ms | |
| Rasio jenuh P / (1,1 × L\*) | 1,207 / **1,056** / 0,939 | 1,140 / 0,997 / 0,887 | L\* = 0,7 / 0,8 / 0,9 × C |
| Kandidat λp | 2,1 × C = 94,5: margin gagal (118,1 > 100); 1,8 × C = 81: margin gagal (101,25 > 100); **1,5 × C = 67,5: margin lolos** (84,4 ≤ 100) | 105 gagal, 90 lolos | R03/R04 |
| λp, r | **67,5 req/s, r = 1,5** | belum | transien R03 lolos (24.16.5) |
| δ, b_perlu, N_perlu | **δ = 0,0119; b_perlu = 36** (daya 0,279 pada b = 10); N_perlu = 2 | belum | `k2_sim.b_rule`, SD 0,024; sama dengan angka Part 23 §23.7 untuk r = 1,5 |
| λp2 (R48) | **gugur**: λp2 = 1,5 × C = 67,5; di atas λ_buta_mati + 0,1 × C: ya; B1-hidup bertahan pada langkah 1,5 × C₁: ya; **λp ≥ 1,8 × C: tidak** | belum | `peak_rate_2` tidak diisi |

Langkah 2b (K′) tidak dijalankan hari ini (keputusan pemilik "Tanpa 2b"), jadi angka K′ tetap dari 24.14.4.

**Kriteria henti:**
- A1 tidak terjadi; A2 dan A3 lolos.
- A4 lolos: tanpa `dropped_iterations`, dan laju k6 sama dengan laju target di setiap langkah.
- A5 lolos: `prom_restarts` 0 dan tidak ada *restart* *pod*.
- A6 lolos pada 10:07: 5 instans (4 *node* dan VM); volume 4 × 80 GiB, 20 GiB, dan PVC 10 GiB; tanpa NAT, *load
  balancer*, atau EIP; tidak ada instans di *region* lain.
- A8 tidak terjadi.

### 24.16.5 Langkah 3–6

**Langkah 3, transien B1 (*spike* 720 s) pada 67,5 req/s:**

| Transien | *Goodput* k6 t 190–540 s | `up` min | Ready | Diterima / k6 | Antrean *accept* maks | Fraksi buruk | Syarat R03 |
|---|---|---|---|---|---|---|---|
| B1-mati (`…b1-mati-spike-p67p5-085031`) | 0,009 req/s | 0 | tidak | — (buta) | 2.050; *listen overflow* 39.503 | 0,991 | runtuh: ya |
| B1-hidup (`…b1-hidup-spike-p67p5-090936`) | 40,31 req/s | 1 | semua | 0,999 (67,44 / 67,5) | 11; tanpa *overflow* | 0,947 | bertahan: ya |

Efek perlindungan langsung *shedding* pada transien ini 0,991 → 0,947 fraksi buruk (deskriptif, n = 1; K1: 0,996 →
0,888).

**Langkah 4, cek 17** (`fresh`, satu HPA `fresh-check`, 134 *poll*):
- kedua entri `currentMetrics` terlapor di 134 dari 134 *poll*; HPA tidak pernah menaikkan replika;
- selang pergantian nilai: Resource CPU median 15,0 s (15,0–30,7), laju diterima median 15,0 s (15,0–90,0), Metrics
  API median 15,0 s; `window` Metrics API median 16,3 s;
- jeda setengah tepi: Resource 22,8 / 22,8 / 38,2 s, laju diterima 37,8 / 37,8 / 38,2 s;
- *event* HPA: `FailedGetResourceMetric` 2 dan `FailedComputeMetricsReplicas` 2. Dugaannya muncul di awal, sebelum metrik
  pertama tersedia [BD, waktu *event* belum dicek].

Jadi di EKS jalur CPU Resource segar tiap ±15 s, sedangkan di AKS (K1) ±61 s. Ini bukti untuk R21.

**Langkah 5, cek pemicu pada 39,6 req/s (1,1 × L\*), 3 ulangan.** Keempat `currentMetrics` terlapor di 41 dari 41 *poll*,
jadi cadangan berurutan tidak diperlukan.

| Jalur | Rasio metrik/target | Rerata | SD | Toleransi R18 | Di dalam 1,10 ± toleransi |
|---|---|---|---|---|---|
| laju diterima | 1,100 / 1,100 / 1,100 | 1,0999 | 0,000 | ±0,030 | ya |
| laju selesai | 1,100 / 1,101 / 1,100 | 1,1004 | 0,0003 | ±0,030 | ya |
| H2p (target 0,304) | 1,066 / 0,998 / 1,058 | 1,0405 | 0,0373 | ±0,075 | ya |
| Resource (target 0,304) | 1,102 / 0,953 / 1,140 | 1,0647 | 0,0990 | ±0,198 | ya |

**Cek `received`** lolos:
- di bawah C, diterima = laju k6 (selisih 0,0, mati dan hidup) dan selesai = diterima (0,0);
- dengan *shedding*, diterima = selesai + *shed* (maks 0,99%);
- di atas C, selesai = laju k6 yang tidak di-*shed* (0,0).

**Langkah 6, cek 6:** lolos. Keempat HPA (`cpu`, `h2p`, `h3-received`, `h3-served`) tidak memuat `behavior` maupun
`tolerance` (`kubectl apply --dry-run=server`).

### 24.16.6 Kapasitas *pod* berbeda dari klaster 10-30 (temuan deskriptif)

**Yang sama:**
- *digest image*, `k2-config.json` (selain angka isian), `eksctl-cluster.yaml`, versi, AMI, dan *add-on*;
- tipe dan model CPU *node*, serta DaemonSet di `sut`;
- penempatan *pod*: `shipping-rate-service` di `sut`, carrier-mock di `deps`, k6 di `load`;
- kode *runner*: berkas *runner* dan templat tidak berubah sejak sebelum 2026-10-30.

**Yang berbeda: CPU per permintaan** (median sampel saat laju diterima ±3% dari langkah):

| Komponen (*node*) | 10-30 (dua *ladder*) | 10-31 |
|---|---|---|
| `shipping-rate-service` (`sut`) | 5,4–6,6 ms pada 20–45 req/s | **8,3–9,1 ms** pada 20–45 req/s |
| carrier-mock, jumlah 5 *pod* (`deps`) | 5,1–5,8 ms | 5,1–5,6 ms |
| k6 (`load`) | 1,5–2,4 ms | 1,5–2,1 ms |

- **Bukan akibat *throttling*.** Kelebihan CPU sudah ada pada 10–20 req/s, saat *throttling* ±0. Pada laju yang sama,
  jumlah permintaan yang sedang diproses dan latensinya identik (40 req/s: ±29, p50 ±710 ms, p95 ±920 ms).
- **Rantai akibat lewat *limit* 500m [H]:**
  - pada 50 req/s *pod* memakai ±0,45 *core* (10-30: ±0,33), sehingga di-*throttle* (rasio *throttling* langkah 1,0),
    antrean melewati K = 50, dan 14–16% di-*shed* → C_SLO 45;
  - menolak permintaan juga memakai CPU, sehingga *pod* runtuh lebih awal (100 vs 125 req/s);
  - P hanya turun ±5%, karena plato ditentukan K dibagi latensi (Hukum Little), bukan oleh CPU;
  - T_CPU naik 31%, karena dihitung dari CPU.
- ***Steal* CPU** rata-rata ≤ 0,06% di semua *node* pada kedua hari.
- **Cek CPU per *node* (D8):** satu *pod* per *pool*, urutan ABBA, *loop* Python / json / sha256, median 5 ulangan.
  - `sut` 1,068 / 1,251 / 0,753 s;
  - `deps` 1,077 / 1,274 / 0,755 s;
  - `infra` 1,075 / 1,263 / 0,758 s;
  - `load` 1,075 / 1,271 / 0,754 s.

  **`sut` tidak lebih lambat per *core*** (selisih ≤ 2%). Hasilnya ada di `cpubench/`.
- **Status:** penyebabnya belum diketahui, dan dugaan "*host* lebih lambat per *core*" melemah. Yang belum dapat
  disingkirkan [P]:
  - kontensi yang hanya muncul pada beban layanan, misalnya jalur jaringan dan kernel yang dibebankan ke *cgroup* *pod*;
  - kondisi *host* pada jam langkah 2 yang sudah tidak ada saat cek CPU.

  Pembagian CPU *user*/*system* tidak tersedia, karena Prometheus tidak menyimpan `container_cpu_user_seconds_total` dan
  `container_cpu_system_seconds_total`. Dengan dua klaster, lebar variasi antarklaster belum diketahui.
- **Akibat untuk desain [P]** (keputusan pemilik di gerbang 2/5; desain tidak diubah selama *ladder*):
  - kontras di dalam satu klaster tetap terlindung blok, karena semua konfigurasi berbagi instans `sut` yang sama;
  - **kesetaraan pemicu CPU vs laju (R17, untuk H3 dan H2):** T_CPU berasal dari CPU per permintaan. Kalau T_CPU dibawa
    ke klaster yang CPU per permintaannya berbeda ±30%, titik pemicu CPU bergeser ±30% terhadap pemicu laju. Itu jauh
    di atas toleransi R18;
  - **H4a:** rasio jenuh pada 0,8 × C adalah 0,997 (10-30) dan 1,056 (10-31), di sekitar angka 1 yang menjadi syarat H4a;
  - **R09:** hanya mengukur ulang C_SLO di hari pilot, dengan ambang > 10%, dan tidak mencakup T_CPU. Hari ini C bergeser
    tepat 10%. Pilot dan kampanye (P1) memakai klaster baru lagi, dan *node group* yang diturunkan lalu dinaikkan juga
    mendapat instans baru;
  - **usulan (BELUM BERBASIS sampai diputuskan):** ukur ulang singkat R09 (0,9 / 1,0 / 1,1 × C, ±25 menit) di setiap
    klaster atau sesi dengan *node* `sut` baru, lalu T_CPU diturunkan ulang dengan rumus R17 dari pengukuran itu; L\* dan
    λp tetap.
    - Dasar: rumus R17 itu sendiri.
    - Alternatif: T_CPU tetap dari *ladder* (risikonya di atas), atau mengganti *node* sampai CPU per permintaan cocok
      (memilih *host*, mempersempit generalisasi).
    - Kepekaan: tinggi untuk H3.

### 24.16.7 Jam klaster dan biaya [H, tarif 24.13.5]

- ***Node*:** 06:58 sampai 10:28:39–10:33:40, ±3,5 jam per *node* (`infra` pertama 06:58:24–07:21:40, penggantinya
  07:22:32–10:33:40) × US$0,504 ≈ US$1,8.
- ***Control plane*:** 06:46 sampai 10:39, ±3,9 jam × US$0,10 ≈ US$0,39.
- **VM *runner*:** menyala 06:44:59–10:21:40, ±3,6 jam × US$0,019 ≈ US$0,07.
- **Total ±US$2,2**, dibayar dari kredit akun baru (BD-11); perkiraan paket ±4,1 jam. Jam klaster di bawah batas lunak 8 jam. Tagihan
  sebenarnya dibaca pemilik di Billing → Credits ±24 jam kemudian.
- **Sisa setelah hari ini:** VM *runner* mati (disk 20 GiB, ±US$0,06 per hari), dua repositori ECR (< US$0,1 per bulan),
  serta peran IAM dan *security group* VM.

### 24.16.8 Deviasi dan keputusan pemilik (bertanggal)

| # | Waktu (UTC) | Deviasi atau keputusan | Kata pemilik | Akibat |
|---|---|---|---|---|
| D1 | 2026-10-31 06:33 | S-L5 (supervisor) masih terbuka; diterima lagi untuk tahap *ladder* hari ini | "Setuju, Go setelah cek" | sama dengan 24.13.10 |
| D5 | 2026-10-31 ±07:21 | *Node* `infra` pertama (m6a.xlarge, 06:58:24) gagal *bootstrap*: cloud-init tidak menjangkau IMDS (169.254.169.254 dan fd00:ec2::254) selama 240 s, jatuh ke DataSourceNone, sehingga *user data* EKS tidak jalan. *Status check* EC2 ok/ok. Instans di-*terminate*, lalu ASG *node group* membuat pengganti | "Terminate, biar diganti" | pengganti Ready 07:24:44; *console output* di `private/` |
| D6 | 2026-10-31 07:23:57–07:26:39 | eksctl berhenti karena batas waktu *waiter* `StackCreateComplete` (rc 1), padahal *stack* `infra` kemudian CREATE_COMPLETE. Tugas sesudah *node group* diselesaikan manual dengan perintah yang sama: `eksctl create addon --name aws-ebs-csi-driver` (peran dengan kebijakan rekomendasi), `aws eks update-kubeconfig`, dan semua perintah catatan gerbang 1 dari `create-cluster.sh` | (lanjutan D5) | `create-cluster-complete.log`; versi *add-on* sama dengan 10-30 |
| D7 | 2026-10-31 08:50 | Langkah 3 pada 67,5 req/s, bukan 90 seperti rencana 24.14.9. **Bukan deviasi desain:** aturan tertulis R03/R04 diterapkan pada angka *ladder* baru | — (aturan tertulis; dilaporkan ke pemilik) | r = 1,5, b_perlu 36, λp2 gugur |
| D8 | 2026-10-31 ±09:15 | Cek CPU per *node* yang tidak direncanakan (±10 menit, ±US$0,10), sesudah langkah 6 dan sebelum klaster dihapus. Deskriptif, bukan data tesis | "boleh", lalu "Setuju" | 24.16.6 |
| D9 | 2026-10-31 06:33 | Putaran 1 dan 1b tidak diulang; datanya disalin apa adanya dari 10-30 (`ASAL-DATA.md`). Akibatnya C₁ dan λ_buta_mati berasal dari klaster lain, dan aturan konvergensi K membandingkan C dari dua klaster | "Direktori baru" | perubahan 10% dapat berasal dari klaster, bukan dari K (24.16.6) |
| D10 | 2026-10-31 ±10:22–10:26:52 | Langkah pertama `delete-cluster.sh` (`kubectl delete pvc --all -n monitoring --wait=true`) tertahan, karena *pod* `prometheus-server` masih memakai PVC (*finalizer* `kubernetes.io/pvc-protection`). Pada 10-30 masalah ini tidak muncul karena *node group* sudah 0. `prometheus-server` diturunkan ke 0 replika; PVC dan volume EBS lalu terhapus, dan skrip berlanjut ke eksctl | — (bagian dari penghapusan yang disetujui; data sudah di laptop) | dicatat di `delete-cluster.log` |

| D11 | 2026-10-31 sesudah *ladder* | *Red team* hipotesis topik A atas hasil *ladder*, padahal §23.1.1 menetapkan tidak ada *red team* sebelum gerbang 6. Sesi independen menulis `thesis_blueprint/23-review-redteam-topik-a-pasca-ladder.md`. Hasilnya masukan untuk keputusan pemilik di gerbang 2/5; saran yang mengubah lingkup hanya dapat diambil sebagai deviasi bertanggal | "Kirim red team tentang hasil ladder dan hipotesis topik a" | selesai 2026-10-31: H1a kuat; H1b kuat untuk ambang ini (klaim umum lemah); H1c layak dengan perbaikan; H2 kuat (arah); H3 lemah pada r = 1,5; H4a lemah; 20 saran (SR-1…SR-20), 4 *must-fix* murah (MF-1 kalibrasi T_CPU per *node* `sut` + batas rasio CPU; MF-2 kalimat H1c "didukung (kecil)"; MF-3 definisi rasio jenuh RM4; MF-4 gerbang 1 (c)(d) sebelum pilot). Keempat *must-fix* diterapkan 2026-10-31 (D12); saran lain belum diputuskan pemilik |
| D12 | 2026-10-31 sesudah tinjauan | Keempat *must-fix* tinjauan pasca-*ladder* diterapkan dengan opsi yang direkomendasikan tinjauan, sebagai perubahan aturan sebelum gerbang 5 (Part 23 §23.1.1 butir 1) → Part 23 v0.5.5 (§23.18). Hipotesis, konfigurasi, sinyal, uji, dan aturan δ tidak berubah | "Terapkan 4 must fix dulu" | 24.17; kode `k2_topik_a.py` dan `k2_checks.py`, uji 76/76 |
| D13 | 2026-10-31 sesudah D12 | **Deviasi lingkup:** RM2 H3 berarah → H3′ kesetaraan dalam m = satu siklus HPA, dan klaim gabungan H2 + H3′ dengan cabang di muka ("penyamaan sinyal", "urutan berbalik", dan lainnya) → Part 23 v0.6 (§23.19). H1d (tinjauan §11) dicabut dan H4a′ tidak diambil, karena hasilnya sudah dapat ditebak dari aritmetika | "Terapkan ke Part 23" | 24.18; kode `k2_topik_a.py`, uji 77/77; S-L5 terbuka |
| D14 | 2026-11-01 | Penamaan tanpa perubahan uji: hipotesis **H1c → H5** (kontras S1c → S5), karena ia hipotesis tersendiri; H1 = H1a ∧ H1b tetap satu. Rujukan "H3" berarah yang tersisa diganti H3′ → Part 23 v0.6.1 (§23.20). Di catatan gerbang ini, "H1c" di bagian sebelum 2026-11-01 berarti H5 | "pisahkan hipotesis yang perlu dipisahkan dan cek lagi" | kode `H5`/`S5`; uji 77/77 |

### 24.16.9 Temuan implementasi (tanpa perubahan lingkup)

- **E1 terulang:** `run-instances` gagal dengan "Invalid IAM Instance Profile name" pada 06:44:24. Setelah `aws iam wait
  instance-profile-exists` dan jeda 15 s, perintah yang sama berhasil. Usul di 24.14.7 tetap berlaku.
- **E10 IMDS gagal saat *boot* (D5):** *node group* terkelola tidak mengganti *node* itu sendiri (`nodeRepairConfig` tidak
  aktif), dan *status check* EC2 tetap ok. Usul untuk lembar perintah: ±10 menit setelah *stack* *node group*, cocokkan
  jumlah *node* Ready dengan empat. Bila kurang, baca `get-console-output`, lalu minta kata pemilik untuk *terminate*.
- **E11 batas waktu *waiter* eksctl (D6):** satu *node* yang gagal membuat eksctl berhenti sebelum *add-on* EBS CSI dan
  `update-kubeconfig`. Usul: bagian akhir `create-cluster.sh` dapat dijalankan ulang tersendiri.
- **E12 SSH:** tiga /32 (dua IP keluar pemilik dan satu IP ke Mumbai) cukup. Port 22 tidak perlu dibuka ke 0.0.0.0/0,
  berbeda dengan D2.
- **E13 *key pair*:** diimpor dari `~/.ssh/k2-runner.pub` (ED25519) yang sudah ada, jadi kunci privat tidak berpindah.
- **E14 `calibrate` sebelum langkah 5:** `trigger_check` di `calibration.json` VM kosong; `calibrate` ulang di laptop
  sesudah `fetch` mengisinya.
- **E15 `delete-cluster.sh` dengan *node* menyala (D10):** PVC tidak dapat terhapus selama *pod* Prometheus masih memakainya. Usul: skrip menurunkan `prometheus-server` ke 0 replika, atau *node group* ke 0, sebelum menghapus PVC.

### 24.16.10 Usulan untuk gerbang 1–2 (belum dicentang; keputusan pemilik)

- **Gerbang 1 (lembar konstruk):**
  - (a) status sinyal tiga komponen: transien B1-mati (`up` 0, tidak Ready, penghitung buta) dan B1-hidup (`up` 1, Ready,
    diterima/k6 0,999) memperlihatkan kedua keadaan. Usul: **ditutup untuk EKS**;
  - (b), (e), (f), (g): usulan 24.14.8 tetap; cek `received` hari ini lolos lagi dengan hitungan persis;
  - (c) ~~tetap terbuka: perilaku HPA CPU Resource terhadap *pod* NotReady butuh *run* CPU-mati (pilot)~~.
    **v0.5.5 (MF-4, D12):** dapat ditutup sebelum pilot dengan dok HPA, `replica_calculator.go` (tinjauan v0.4), dan
    *run* CPU-mati kind `kinda-b02f-p6` (24.17.2). Usul: **ditutup**; pilot memperhalus angka;
  - (d) ~~tetap terbuka: angka awal 0,991 → 0,947 (n = 1); besar efeknya dari pilot~~. **v0.5.5 (MF-4, D12):** bukti
    sebelum pilot adalah transien EKS 0,991 → 0,947, kind 0,989 → 0,889, dan K1 0,996 → 0,888. Usul: **ditutup**; pilot
    memperhalus angka.
- **[BD] langkah 0:** BD-1, BD-2, BD-5, BD-9, dan BD-12 terjawab lagi di klaster baru; BD-11 terjawab untuk akun baru.
- **Gerbang 2 (register), sudah terukur di EKS dan diusulkan masuk register:**
  - R03/R04: λp 67,5, r 1,5 (transien lolos);
  - δ 0,0119, b_perlu 36, N_perlu 2;
  - R48: λp2 gugur menurut syarat tertulis;
  - R18: toleransi pemicu (tabel 24.16.5);
  - R21: jalur Resource segar tiap ±15 s (cek 17);
  - R19: cek 6 lolos;
  - angka *ladder* klaster ini (24.16.4). Angka mana yang dibekukan (10-30, 10-31, atau ukur ulang R09 di hari pilot)
    adalah keputusan pemilik.
- **Masih terbuka:**
  - b_max (anggaran/kalender), sehingga b_H3 = min(maks(10, 36), b_max);
  - ~~perlakuan variasi CPU per permintaan antarklaster (24.16.6), termasuk T_CPU dan rasio jenuh H4a~~ →
    **diputuskan 2026-10-31 (D12):** T_CPU dikalibrasi di setiap *node* `sut` lewat cek pemicu (MF-1), dan rasio jenuh
    RM4 diambil dari B1-hidup kampanye (MF-3; 24.17);
  - R09 di hari pilot, sekarang termasuk cek pemicu dan T_CPU sesi (MF-1);
  - angka *ladder* mana yang dibekukan sebagai angka awal (24.16.4);
  - saran lain tinjauan pasca-*ladder* (SR-1, SR-3, …) dan usulan pengganti hipotesis (tinjauan §10);
  - S-L5 (supervisor).

### 24.16.11 Langkah berikutnya

1. Pemilik membaca Billing → Credits ±24 jam kemudian.
2. Keputusan gerbang 2 di atas, terutama b_max dengan b_perlu 36. Usulan R09/T_CPU di 24.16.6 sudah diputuskan lewat
   MF-1 (D12, 24.17).
3. Pilot (gerbang 4) di klaster baru (P1), setelah gerbang 1–3 dan S-L5. Cek pemicu dan T_CPU sesi dijalankan sebelum
   *run* pilot pertama (24.17.3).

## 24.17 Penerapan *must-fix* tinjauan pasca-*ladder* (2026-10-31; keputusan pemilik D12)

**Keputusan pemilik 2026-10-31:** "Terapkan 4 must fix dulu".
- Tinjauannya [23-review-redteam-topik-a-pasca-ladder.md](23-review-redteam-topik-a-pasca-ladder.md) §6.
- Opsi yang dipakai adalah opsi yang direkomendasikan tinjauan. Hasilnya Part 23 v0.5.5 (§23.18).
- Tidak ada perintah *cloud*, tidak ada biaya, dan tidak ada *commit*.

### 24.17.1 Perubahan teks dan kode

| *Must-fix* | Part 23 v0.5.5 | Kode |
|---|---|---|
| MF-1 kalibrasi T_CPU per *node* `sut`; batas rasio CPU | R09, R17, R18; 23.8 butir 5; paket H3 23.5.4 (baris transien diganti, baris kalibrasi baru); syarat tafsir RM2 dan HL H3 per sesi (23.5.3, 23.6); keluaran 23.5.5; jam 23.9 | `k2_topik_a.session_t_cpu` (T_CPU = target × rerata rasio H2p / 1,1); `trigger_tolerances` menulis `t_cpu_session`; `k2_checks.py trigger` menulis `t_cpu_session` ke `trigger-check-ship.json`; `run_outcomes` mencatat `t_cpu_m_run`, `l_star_run`, `served_per_pod_r59`, `cpu_ready_per_pod_r59`; `b1_hidup_plateaus`, `calibration_note`, `rm2` (`HL_per_session`); baris laporan "Kalibrasi CPU per sesi" dan "Syarat tafsir (MF-1)"; `CACHE_VERSION` 103 |
| MF-2 kalimat H1c "didukung (kecil)" | tabel kalimat RM1 dan catatan lantai 23.6 | `SENT_RM1_H1[("didukung", "didukung (kecil)")]`, `rm1_sentence`, `rm1_family` (catatan lantai "ketiganya runtuh") |
| MF-3 rasio jenuh RM4 dari kampanye | 23.4 H4a, paket H4a 23.5.4, definisi dan baris "kedua sisi 1" di 23.6, S13 | `rm4_regime`, `rm4_sentence(…, regime)`, `SENT_RM4["campuran"]`, `rm4` (`saturation_ratio_source`, `saturation_ratio_per_block`, `regime`); angka *ladder* hanya cadangan sementara yang ditandai |
| MF-4 gerbang 1 (c)(d) sebelum pilot | baris gerbang 1 di 23.1 | — |

**Uji:** `PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py` memberi **76/76** (sebelum perubahan
73/73).
- Tiga uji baru: `test_mf1_session_t_cpu_and_headrooms`, `test_mf2_h1c_small_effect_has_its_own_sentence`,
  `test_mf3_rm4_row_from_the_campaign_blocks`.
- Satu asersi lama diubah: catatan lantai menjadi "ketiganya runtuh" pada skenario yang ketiganya di lantai.
- Asersi baru ditambahkan di uji keluaran per *run*, laporan ujung ke ujung, dan skenario *endpoint* terpisah.

**Pemeriksaan pada data *ladder* 10-31 (baca saja):** `trigger_tolerances` memberi `t_cpu_session` = **288m** (rerata
rasio H2p 1,0405 terhadap target 304m; galat baku relatif 2,1%; 3 ulangan). Angka ini sama dengan hitungan tinjauan §2.2.
`calibration.json` dan data lain tidak ditulis ulang.

### 24.17.2 Gerbang 1 (c) dan (d): bukti sebelum pilot (MF-4)

| Butir | Bukti | Usul |
|---|---|---|
| (c) HPA CPU Resource dan *pod* NotReady | dok Kubernetes HPA: CPU *pod* yang belum siap disisihkan, periode inisialisasi 5 menit, *initial-readiness-delay* 30 s; `replica_calculator.go` (`GetRawResourceReplicas` meneruskan nama *resource*; diverifikasi tinjauan v0.4); kind `kinda-b02f-p6` CPU-mati: metrik tersedia sepanjang *run* walau `up` = 0 di 11% sampel, naik ke 5 *pod*, T_cukup-Ready 64 s (24.6 butir 5, 24.7); syarat `STABILIZE_WAIT` ≥ 120 s dan R39 dipra-registrasi (Part 23 §23.5.2) | ditutup; pilot memperhalus angka (perlakuan *pod* baru di EKS) |
| (d) efek perlindungan langsung *shedding* | transien EKS 10-31 0,991 → 0,947 (n = 1); kind 0,989 → 0,889 (n = 1); K1 0,996 → 0,888 (5 *rep*) | ditutup; besar efek dilaporkan deskriptif dari kampanye (23.5.5) |

Centang gerbang 1 tetap keputusan pemilik, bersama butir (a), (b), (e), (f), dan (g) (24.14.8, 24.16.10).

### 24.17.3 Langkah operator untuk T_CPU per sesi (MF-1)

Di pilot dan di setiap sesi kampanye pada *node* `sut` baru, sesudah *stack* dan *pre-pull* siap dan sebelum *run* pertama:

1. `k2_checks.py DIR trigger` (±20 menit; HPA multi-metrik min = maks = 1; *pod* baru).
2. Baca `checks/trigger-check-ship.json` → `t_cpu_session.t_cpu_m`.
   - Simpan salinan `k2-config.json` (misalnya `k2-config.before-tcpu.json`), lalu tulis nilainya ke
     `services.shipping-rate-service.t_cpu_m`. Caranya sama dengan `fillcfg` hari *ladder*.
   - L\*, λp, K, base_rate, dan r tidak diubah.
3. Catat di catatan gerbang sesi: T_CPU lama → baru, rerata rasio H2p, galat baku relatif, dan hasil toleransi R18 per
   jalur (`k2_analysis.py calibrate` atau `trigger_tolerances`).
4. Satu sesi = satu T_CPU. Laporan memberi PERINGATAN bila satu sesi memuat lebih dari satu T_CPU (`calibration_note`).

Pada sesi yang memakai *node* `sut` yang sama dengan sesi sebelumnya, T_CPU sesi sebelumnya dipakai lagi.

## 24.18 Deviasi lingkup H3 → H3′ (2026-10-31; keputusan pemilik D13)

**Keputusan pemilik 2026-10-31:** "Terapkan ke Part 23", untuk H3′ (kesetaraan laju dan CPU dalam satu siklus HPA) dan
klaim gabungan "penyamaan sinyal oleh *shedding*". Isinya ada di Part 23 v0.6 §23.19. Dasarnya tinjauan pasca-*ladder* §10
(dengan koreksi: H1d §11 dicabut, H4a′ tidak diambil). Tidak ada perintah *cloud*, biaya, atau *commit*.

- **Angka dari data *ladder* 10-31 (baca saja, `k2_topik_a.calibrate` di laptop; `calibration.json` tidak ditulis ulang):**
  - m sementara = 0,947 × 15 / 420 = **0,0338**;
  - δ_min(1,5) = 0,0119;
  - **b′_perlu = 13**, dengan P(setara) 0,71 pada b = 10;
  - b H3 berarah (riwayat) = 36, dengan daya 0,286 pada b = 10.
- **Akibat untuk tahap berikut:**
  - m dibekukan dari median B1-hidup pilot sebelum gerbang 5, sebagai `h3_margin` di `k2-config.json` (R61);
  - b_H3′ = min(maks(10, 13), b_max);
  - kampanye ±89 *run*, ±33 jam klaster (Part 23 §23.9).
- **Uji:** `run_tests.py` 77/77.
- **Masih terbuka:** S-L5 (rumusan H3′ masuk bahan pembimbing), gerbang 1–2 (centang), dan saran tinjauan lain (SR-1,
  SR-3, SR-10, SR-17, …).

## 24.19 Pemeriksaan ganda gerbang 1–2 dan cek gerbang 3 tanpa klaster (2026-11-01)

**Permintaan pemilik 2026-11-01:** "Sebelum setuju, gerbang 1 dan 2 DOUBLE CHECK LAGI. Setelah semuanya sudah layak dan oke
dari kamu, baru setuju dan ditutup. cek gerbang 3 tanpa klaster dan pengisian register sekarang".
- Tidak ada perintah *cloud* dan tidak ada biaya. Tidak ada *commit*.
- Data *ladder* 10-31 tidak ditulis ulang: semua hitungan ulang memakai salinan
  `experiment-results-topik-a-eks/gate3-offline-2026-11-01/` (`ASAL-DATA.md`).
- Hasil kind lama disimpan di `experiment-results-topik-a-kind/analysis-2026-10-28-sebelum-v061/` sebelum laporan dibuat
  ulang.

### 24.19.1 Gerbang 3: cek tanpa klaster atas kode v0.6.1

**Yang berubah sejak cek kind terakhir** (S-L2 2026-10-28; langkah 2b/4/6 2026-10-30):
- kode analisis `k2_topik_a.py`: T_CPU sesi, batas rasio, rezim RM4, H3′, klaim gabungan, penamaan H5;
- bagian akhir `k2_checks.py trigger` (`t_cpu_session`).

**Yang tidak berubah:** `k2_runner.py` (hanya satu komentar), templat, `k2lib.py`, `k2_dq.py`, *values* Helm, dan *image*.
Semuanya sudah jalan di *ladder* EKS 2026-10-30/31.

| Cek | Perintah | Hasil |
|---|---|---|
| Uji unit | `run_tests.py` | **79/79** (77 + 2 baru di bawah) |
| MF-1 ujung ke ujung, data EKS sungguhan | `k2_checks.py <salinan> trigger --reuse` | rc 0; `t_cpu_session` = **288m** (rerata rasio H2p 1,0405, galat baku relatif 2,1%, 3 ulangan), sama dengan §24.17 |
| Cek lain dengan kode baru | `fresh --reuse`, `received` | rc 0; `received` lolos, angka sama dengan §24.16.5 |
| *Ladder* dan `calibrate` dengan kode baru | `k2_analysis.py ladder`, `calibrate` | rc 0; semua kunci sama dengan `calibration.json` 10-31, kecuali `blocks` (kini b′_perlu 13, m sementara 0,0338, b H3 berarah 36 sebagai riwayat) dan `trigger_check` (kini memuat toleransi R18) |
| Laporan lengkap, data blok kind 10-28 (kedelapan konfigurasi + dilayani-mati) | `k2_analysis.py report experiment-results-topik-a-kind` | rc 0; tabel memuat RM1 (H1, **H5**, H2), RM2 (**H3′**, TOST pada m, ½ m, 2 m), RM4 (rasio jenuh dari B1-hidup per blok penuh: 0,992 → baris "< 1"), baris kalibrasi MF-1 (T_CPU 250m, batas rasio CPU 1,73, laju 1,875/2,250), klaim gabungan (cabang "tanpa"); semua uji "tidak dapat diputuskan" karena n = 1–2, sesuai aturan |
| Rencana pilot | `k2_runner.py <salinan> plan-topik-a --session P1 --full 2 --full-start 1 --h3 0 --lp2 0 --served-off-count 1` | 2 blok penuh × 8 + 1 dilayani-mati = 17 *run*, urutan acak ber-*seed* |

**Cacat yang ditemukan dan dibetulkan (implementasi):**
- **G3-1:** baris aturan blok Tabel 23.7 mencetak b_perlu dari `calibration.json` buatan kode sebelum v0.6 sebagai
  "b′_perlu" (kind: 22, padahal itu b H3 berarah pada r = 1,8). Laporan kini memberi PERINGATAN untuk `calibration.json`
  tanpa `b_perlu_H3_berarah` (`k2_topik_a.block_rule_lines`; uji
  `test_block_rule_line_warns_on_a_calibration_from_before_v0_6`). Di pilot `calibrate` dijalankan dengan kode baru, jadi
  angka pilot tidak terkena.

**Perbaikan perkakas dari temuan *ladder*** (uji kering di WSL rc 0; uji statis `test_ladder_day_fixes_e1_e10_e11_e15`):
- **E1** `runner-vm.sh create`: `aws iam wait instance-profile-exists`, lalu `run-instances` diulang sampai 5 kali dengan
  jeda 15 s.
- **E10** `create-cluster.sh`: sesudah `update-kubeconfig`, berhenti dengan kode 2 bila jumlah *node* Ready kurang dari
  jumlah *node group*, dengan petunjuk membaca `get-console-output`. *Terminate* tetap butuh kata pemilik.
- **E11** `create-cluster.sh <dir> --finish`: melewati `eksctl create cluster` dan menjalankan sisanya (*add-on*
  aws-ebs-csi-driver bila belum ada, `update-kubeconfig`, cek *node*, catatan gerbang 1), dengan perintah yang dipakai
  2026-10-31.
- **E15** `delete-cluster.sh`: `prometheus-server` diturunkan ke 0 replika sebelum PVC dihapus; tanpa *stack*, langkah ini
  tidak menghentikan penghapusan.

**Penilaian:** gerbang 3 meminta *runner*, ekspor metrik, dan *pipeline* analisis lengkap jalan ujung ke ujung di lokal.
*Runner* dan ekspor tidak berubah sejak diverifikasi di kind, dan *pipeline* analisis kode baru kini jalan ujung ke ujung
pada data kind dan EKS. Usul: **gerbang 3 lolos**. Klaster kind baru hanya perlu bila *runner*, templat, atau *values*
diubah lagi (misalnya ekspor CPU *user*/*system* SR-18). Centang menunggu pemilik.

### 24.19.2 Gerbang 1: pemeriksaan ganda (LOLOS 2026-11-01)

Setiap butir dicocokkan dengan berkas buktinya, bukan hanya dengan teks catatan.

| Butir | Bukti yang dibuka 2026-11-01 | Hasil |
|---|---|---|
| (a) status sinyal tiga komponen | `ladder-2026-10-31/analysis/calibration.json` → `transients`: B1-mati `up_min_r59` 0, `ready_all_r59` false, `received_over_k6_r59` kosong (buta); B1-hidup `up_min_r59` 1, Ready semua, diterima/k6 0,999 | kedua keadaan terlihat; cocok |
| (b) saklar K hanya mengubah penerimaan | `checks/received-ship.json` 10-31 (dan 10-30): diterima = k6 di bawah C, selisih 0,0 untuk K = 0 dan K = 50; uji unit | cocok |
| (c) HPA CPU Resource dan *pod* NotReady | dok HPA (dibaca ulang 2026-11-01: *pod* belum siap disisihkan, periode inisialisasi 5 m, *readiness delay* 30 s); `replica_calculator.go` (tinjauan v0.4); *run* kind `kinda-b02f-p6-cpu-mati` di `results.json`: replika maks 5, T_cukup-Ready 64,0 s, `up` = 0 pada 10,9% sampel, metrik tidak pernah tak tersedia | cocok |
| (d) efek perlindungan langsung | transien EKS 0,991 → 0,947; tabel kind A.2: B1-mati 0,989, B1-hidup 0,8885; K1 0,996 → 0,888 (Part 08) | cocok; besar efek dilaporkan dari kampanye |
| (e) rumusan "mati" | `ladder/analysis/ladders.md` putaran 1 (10-30): pada 55–105 req/s Ready min 0 | cocok |
| (f) laju selesai | `received-ship.json`: selesai = diterima di bawah C (0,0); diterima = selesai + *shed* (≤ 0,99%) | cocok |
| (g) *endpoint* metrik | `ladder/analysis/ladders.md` putaran 1b: `up` min 1 pada 75 dan 105 req/s, penghitung 25,42 / 26,54 req/s, antrean *accept* 2.049 | cocok |

**Per kontras (protokol: apa yang dimanipulasi dan bukti bahwa hanya itu yang berubah):**

| Kontras | Yang dimanipulasi | Bukti |
|---|---|---|
| S1a, S1b (B1 vs laju) | ada atau tidaknya HPA laju diterima | templat sama, HPA ditambahkan; (a), (b) |
| S5 (laju-mati vs laju-mati-T) | letak *endpoint* metrik (*thread* terpisah) | R50 (dok client_python, uji `test_metrics_port.py`), (g) |
| S2 (laju-mati vs CPU-mati) | jenis sinyal tanpa *shedding*, termasuk jalurnya (paket 23.5.4) | (c), cek 17 (jalur Resource 15 s) |
| S3 (CPU-hidup vs laju-hidup, H3′) | jenis sinyal dengan *shedding*, jalur dan pemicu tunak sama | cek pemicu (rasio 1,04 vs 1,10, di dalam toleransi R18); kalibrasi per sesi MF-1 |
| S4a (dilayani-hidup vs laju-hidup) | letak penghitung terhadap titik *shedding* | (f); cek pemicu laju selesai 1,100 |

Tidak ada butir yang bergantung pada data yang belum ada. Bukti n = 1 (transien, kind) cukup untuk konstruk; besar efek
dari kampanye. **Gerbang 1 dicentang 2026-11-01** atas kata pemilik di atas.

### 24.19.3 Gerbang 2: pemeriksaan ganda register

**Diperiksa:** ke-60 entri R01–R61 (tanpa R53), masing-masing punya nilai, label, dasar, alternatif, dan kepekaan. Entri BB
tetap 4 (R04, R33, R49, R51), semuanya diterima dengan cek kepekaan.

**Dikerjakan (pengisian angka dan koreksi fakta, Part 23 §23.1.1 butir 1):**
- tabel angka terukur Part 23 §23.11.1;
- R05, R16, R24: angka EKS di kolom kepekaan;
- R21: BD sertifikat kubelet terjawab (BD-1 lolos dua kali), kesegaran 15 s;
- R27: δ = 0,0119 pada r = 1,5 = ±⅓ siklus (koreksi fakta SR-17; kalimat 23.6 belum diubah, lihat di bawah);
- R60: periode 15 s terukur di EKS;
- catatan register kube-proxy/VPC CNI terjawab.

**Dicek ulang di sumber (2026-11-01):**

| Entri | Klaim | Hasil |
|---|---|---|
| R17 | toleransi HPA 0,1 | dok HPA dan referensi `kube-controller-manager`: bawaan 0,1, hanya lewat *flag* untuk seluruh klaster; kolom toleransi per HPA (`HPAConfigurableTolerance`) beta dan mati secara bawaan di 1.35 [F, lewat ringkasan alat pengambil halaman]. Dok EKS tidak menyebut *flag* *controller* → "EKS memakai 0,1" tetap [P]. Tidak membedakan kontras, karena satu *controller* untuk semua HPA |
| R43 | *readiness delay* 30 s, inisialisasi CPU 5 m | sama dengan dok HPA dan referensi *flag* [F, lewat ringkasan alat]; EKS tidak menyebutnya → [P]; diamati tidak langsung di pilot (CPU-mati) |
| R30 | sumber TOST dan *intersection–union* | Schuirmann 1987 (*J. Pharmacokinet. Biopharm.* 15(6):657–680, doi:10.1007/BF01068419), Berger 1982 (*Technometrics* 24(4):295–300, doi:10.1080/00401706.1982.10487790), Hodges & Lehmann 1963 (*Ann. Math. Statist.* 34(2):598–611, doi:10.1214/aoms/1177704172) terverifikasi lewat Crossref; aturan interval 1 − 2α dinyatakan Lakens 2017 (*Soc. Psychol. Personal. Sci.* 8(4):355–362, doi:10.1177/1948550617697177) [F] |

Catatan kejujuran: halaman Kubernetes dibaca lewat alat yang hanya mengembalikan teks utuh sekitar 40.000 karakter pertama
(navigasi); isi lainnya berupa ringkasan buatan alat. Angka bawaannya konsisten dengan kode dan pengalaman kind, tetapi
kutipan itu belum diverifikasi kata per kata.

**Belum dapat ditutup, karena butuh keputusan pemilik:**
1. **b_max kampanye** (anggaran dan kalender) → b_H3′ = min(maks(10, 13), b_max). Dengan b_max ≥ 13: kampanye ±89 *run*,
   ±33 jam klaster.
2. **Saran tinjauan pasca-*ladder* yang tersisa:** SR-1, 3, 5, 7, 9, 10, 11, 13, 15, 17 (kalimat 23.6), 18, 19, 20.
   SR-16 sudah tertutup oleh v0.6 (lima cabang klaim gabungan). Rekomendasi:
   - **terapkan sebelum pilot:** SR-1 (*grid* halus 80/85/90 req/s di hari pilot, ±8 menit), SR-10 (SD proksi BB untuk r
     = 1,5; b dari simulasi dengan varians pilot, sesuai protokol gerbang 4);
   - **terapkan sebelum gerbang 5 (teks dan analisis, tanpa biaya):** SR-3 (S14), SR-5 (prediksi H5), SR-7 (H2), SR-9
     (keluaran mekanisme H3′), SR-11 (S15), SR-13 (prediksi H4a), SR-15, SR-17 (kalimat), SR-19 (K = 50 dibekukan);
   - **SR-18:** kovariat CPU per permintaan pada λ0 dari ekspor yang sudah ada (tanpa biaya). Ekspor CPU *user*/*system*
     mengubah *values* Prometheus, jadi butuh cek kind atau verifikasi di langkah 0 pilot;
   - **SR-20:** bahan S-L5, satu halaman untuk pembimbing.

Begitu kedua keputusan ini diambil, gerbang 2 dapat ditutup tanpa pekerjaan lain.

### 24.19.4 Keputusan pemilik dan penutupan gerbang (2026-11-01)

| Pertanyaan | Jawaban pemilik | Akibat |
|---|---|---|
| Gerbang 3: tutup sekarang? | "Tutup sekarang" | **gerbang 3 lolos 2026-11-01** (24.19.1). Perubahan *runner*, templat, atau *values* berikutnya membukanya lagi |
| b_max kampanye | "b_max ≥ 13" | b_H3′ = 13 (R47); kampanye ±89 *run*, ±33 jam klaster. Bila simulasi daya gerbang 4 memberi b′_perlu > 13, b_max diputuskan ulang |
| Saran tinjauan yang tersisa | "Terapkan rekomendasi" | SR-1 (R03, Part 23 §23.9) dan SR-10 (R47) diterapkan hari ini; SR-3, 5, 7, 9, 11, 13, 15, 17 (kalimat), 19, dan SR-18 (kovariat saja) dijadwalkan sebelum gerbang 5; SR-20 bahan S-L5 (Part 23 §23.18) |
| S-L5 sebelum pilot | "Lewati lagi, deviasi" | deviasi **D15** di bawah |

**Gerbang 2 lolos 2026-11-01**: register lengkap (23.11, 23.11.1), dan BB yang tersisa diterima dengan kepekaannya: R04, R33,
R49, R51, dan SD proksi R47 untuk r = 1,5 (ditutup di gerbang 4; kampanye tidak boleh mulai sebelum itu).

| # | Waktu | Deviasi | Kata pemilik | Akibat |
|---|---|---|---|---|
| D15 | 2026-11-01 | S-L5 (persetujuan prinsip pembimbing) dilewati untuk tahap pilot. Rumusan kini memuat H3′ (v0.6) dan H5 (v0.6.1) | "Lewati lagi, deviasi" | risiko bahwa pembimbing menolak rumusan setelah pilot diterima pemilik; data pilot tetap tidak dipakai untuk uji (R33); S-L5 tetap dibutuhkan sebelum gerbang 5/6 |

**Tambahan langkah operator hari pilot (SR-1)**, sesudah ukur ulang R09 dan sebelum cek pemicu MF-1 (24.17.3):
`k2_runner.py <dir-cek> ladder --service shipping-rate-service --rates 80,85,90 --max-inflight 50` di direktori hasil
terpisah (seperti cek K′ langkah 2b, karena `calibrate` membaca setiap *ladder* di direktori utama sebagai putaran K), lalu
`k2_analysis.py ladder <dir-cek>` untuk *goodput*, `up`, dan rasio diterima per langkah. λ_runtuh_hidup baru = laju
terendah yang runtuh (< ½ × P) atau buta; bila < 84,4 req/s, berhenti sebelum *run* pilot pertama dan catat (aturan R04:
desain ditinjau ulang). Direktori dan perintah persisnya ditulis di lembar perintah pilot.

**Status gerbang sesudah hari ini:** gerbang 1, 2, dan 3 lolos. Gerbang 4 (pilot) boleh dimulai setelah pemilik menyetujui
paket biaya pilot (daftar *run*, jam, biaya, batas, dan kriteria henti).

## 24.20 Lembar perintah pilot P1 (gerbang 4), disiapkan 2026-11-01

**Status:** **paket disetujui pemilik 2026-11-01** ("Setuju" atas 24.20.6: 17 *run* + R09/SR-1 + cek pemicu, klaster ±7,4
jam, terburuk ±8,1; ±US$4,3, terburuk ±US$4,8; batas lunak 9 jam dan keras 12 jam, ±US$7,5; kriteria henti 24.20.4).
Pemilik juga memilih "Commit dulu" dan "Sekarang". Gerbang 1–3 lolos (24.19); S-L5 dilewati untuk pilot (D15).
Data pilot BUKAN data tesis dan tidak dipakai untuk uji (Part 23 R33).

### 24.20.1 Tujuan (protokol gerbang 4 dan Part 23 §23.9)

1. **Gladi lengkap:** klaster baru (P1), *stack*, cek pemicu MF-1, 17 *run* lewat jalur kampanye (`run-campaign-vm.sh`),
   ekspor, DQ, lalu uji coba analisis (`k2_analysis.py report`) dan draf tabel/gambar BAB 4.
2. **Ukur ulang R09** (C_SLO pada 0,9 / 1,0 / 1,1 × C, 3 ulangan) dan ***grid* margin SR-1** (K = 50 pada 80 / 85 / 90 req/s).
3. **Kalibrasi T_CPU sesi** (MF-1) dan toleransi R18 di *node* `sut` hari itu.
4. **Bahan gerbang 5:**
   - m (R61) dari median fraksi buruk B1-hidup;
   - varians per *run* untuk simulasi daya b (SR-10);
   - replika maksimum CPU-mati terhadap kapasitas `sut` (R58);
   - jalur *scrape* laju-mati-T;
   - cek setiap definisi keluaran.

### 24.20.2 Yang sudah disiapkan (2026-11-01, tanpa klaster)

- `experiment-results-topik-a-eks/pilot-P1/`:
  - `k2-config.json` berisi angka *ladder* 10-31 (Part 23 §23.11.1); `t_cpu_m` 304 hanya angka awal;
  - `images.env` dengan *digest* yang sama;
  - `plan.json`.
- `experiment-results-topik-a-eks/pilot-P1-r09/`:
  - salinan putaran 1 dan 1b 10-30, untuk `calibrate`;
  - `k2-config.json` dan `images.env`.
- **Rencana *run* (ditetapkan sebelum pilot):** `k2_runner.py pilot-P1 plan-topik-a --session P1 --full 2 --full-start 1
  --full-total 2 --h3 0 --lp2 0 --served-off-count 1 --campaign-seed 20261101`.
  - *Seed* urutan 4226475969 (bawaan dari nama sesi "P1"); *seed* pemilihan blok dilayani-mati 20261101 [DEC, angka tetap
    yang dicatat sebelum pilot].
  - `--full-total 2` memastikan dilayani-mati jatuh di salah satu dari dua blok pilot.

  | Blok (nomor penuh) | Urutan konfigurasi |
  |---|---|
  | 1 (penuh #2) | cpu-mati, laju-mati, laju-hidup, laju-mati-t, dilayani-hidup, cpu-hidup, b1-mati, b1-hidup |
  | 2 (penuh #1) | cpu-hidup, dilayani-hidup, cpu-mati, b1-mati, b1-hidup, laju-mati-t, dilayani-mati, laju-mati, laju-hidup |

- **Perbaikan perkakas untuk P1:** `run-campaign-vm.sh` hanya menaikkan *node group* yang ukurannya < 1. Klaster P1 baru
  sudah di 1, dan apakah API menerima ukuran yang sama tidak terdokumentasi [BD]. Uji statis
  `test_campaign_vm_scales_up_only_when_a_node_group_is_below_one`; `run_tests.py` 80/80.
- Perbaikan E1, E10, E11, dan E15 (24.19.1) ikut dipakai.

### 24.20.3 Langkah hari pilot

Dari akar repositori di laptop (WSL, `AWS_PROFILE=topik-a`). Setiap perintah `K2_AWS_APPLY=1` didahului penjaga akun
(`sts get-caller-identity` = akun baru, ≠ akun lama, profil ≠ `k2`). VM: `ssh` ke VM *runner*, lalu `cd ~/e-commerce`,
dan langkah panjang di `tmux`. `D = experiment-results-topik-a-eks/pilot-P1`; `R = …/pilot-P1-r09`.

| # | Langkah | Perintah | Menit [H] | Titik henti |
|---|---|---|---|---|
| 0 | Masuk dan cek baca-saja | pemilik: `aws login --profile topik-a`; cek plan (PAID, ACTIVE, kredit ≥ lantai), tanpa Organization dan Identity Center, kuota 32, sisa sumber daya (hanya VM *stopped* dan ECR); IP keluar pemilik (checkip) | 5 | plan atau akun tidak sesuai → berhenti |
| 1 | VM *runner* | `runner-vm.sh start` (*credit guard*); bila IP pemilik baru, tambah /32 ke SG VM; kunci *host* sama (disk sama) | 5 | *credit guard* gagal → berhenti |
| 2 | *Image* | `build-push.sh $D`: *digest* harus sama dengan `images.env` | 2 | *digest* beda → berhenti |
| 3 | Klaster | `create-cluster.sh $D` (*credit guard*, *preflight*; jam klaster mulai) | 20–40 | kurang dari 4 *node* Ready → E10: baca `get-console-output`; *terminate* hanya dengan kata pemilik, lalu `create-cluster.sh $D --finish` |
| 4 | *Stack* dan langkah 0 | `K2_DESIGN=topik-a K2_PLATFORM=eks K2_RESULTS_DIR=$D scripts/k2/install-stack.sh $D/images.env`; `K2_DESIGN=topik-a scripts/k2/gke/prepull.sh $D/images.env`; `step0-checks.sh $D` | 8 | BD-1 gagal → berhenti (24.13.6) |
| 5 | VM ke klaster | `runner-vm.sh access`, `bootstrap` (juga `update-kubeconfig`), `copy`, `push $D $R` | 8 | — |
| 6 | R09 + SR-1 (VM, tmux `r09`) | `python3 scripts/k2/k2_runner.py pilot-P1-r09 ladder --service shipping-rate-service --rates 40.5,40.5,40.5,45,45,45,49.5,49.5,49.5,80,85,90 --max-inflight 50 --session P1`, lalu `k2_analysis.py ladder pilot-P1-r09` dan `calibrate pilot-P1-r09` | 35 | **SR-1:** langkah 80 req/s runtuh (*goodput* < ½ × P) atau buta → margin R03 gagal → berhenti sebelum *run* pilot (R04). **R09:** C_SLO baru dibandingkan dengan 45; bergeser > 10% dicatat, pilot tetap memakai angka sekarang (R33), dan angka turunan diganti sebelum gerbang 5 |
| 7 | Cek pemicu MF-1 (VM, tmux `trigger`) | `python3 scripts/k2/k2_checks.py pilot-P1-r09 trigger`, lalu `calibrate pilot-P1-r09`; salin `pilot-P1/k2-config.json` ke `k2-config.before-tcpu.json`, tulis `t_cpu_session.t_cpu_m` ke `t_cpu_m`; salin `pilot-P1-r09/cpu-reference.json` ke `pilot-P1/` | 22 | jalur di luar 1,10 ± toleransi: dicatat (R18 hanya menentukan kalimat "pemicu tunak setara"), bukan henti |
| 8 | Pilot (VM, tmux `pilot`) | `scripts/k2/aws/run-campaign-vm.sh pilot-P1 yes` (17 *run*; lanjut sendiri setelah gagal; arsip; *node group* ke 0 di akhir) | 315 (+30 ulang) | *runner* keluar 2/3 (henti sesi: model CPU atau *platform version* berubah) → berhenti, keputusan pemilik |
| 9 | Ambil dan hapus | laptop: `runner-vm.sh fetch pilot-P1 …`, `fetch pilot-P1-r09 …`, `fetch logs …`; `delete-cluster.sh $D`; `runner-vm.sh stop`; baca plan; inventaris A6 | 25 | daftar volume atau *stack* tidak kosong → bersihkan dan catat |
| 10 | Analisis (laptop, tanpa biaya) | `k2_analysis.py report $D`; m sementara dari B1-hidup; varians per *run*; draf tabel BAB 4 | — | — |

Pemantauan selama langkah 8: setiap ±20–30 menit dibaca kemajuan `k2-state.json`, DQ per *run*, *restart*, dan
`dropped_iterations` (A4, A5).

### 24.20.4 Kriteria henti

- **Part 22 §22.9:** A1 (kuota), A2 (model CPU *node* bukan AMD EPYC 7R13 atau berbeda), A3 (versi berubah di dalam sesi),
  A4 (`dropped_iterations` > 0 pada langkah ≤ 2 × C), A5 (*pod* layanan *Pending* atau *restart* *stack*; ulang sekali),
  A6 (sumber daya di luar inventaris), A8 (koneksi putus; ulang sekali).
- **Pilot:**
  - *credit guard* gagal;
  - BD-1 gagal;
  - E10 tanpa kata pemilik;
  - SR-1 (langkah 80 req/s runtuh atau buta);
  - henti sesi *runner* (kode 2/3).
- **Batas jam klaster (usulan, DEC):** lunak 9 jam, keras 12 jam sejak `create-cluster.sh`.
  - Pada batas keras, *run* dihentikan (E9: `kill-session` dan hapus *job* k6), data diambil, dan klaster dihapus.
  - Dasar: perkiraan ±7,4 jam (24.20.5) ditambah cadangan ±20%, dengan pola yang sama dengan *ladder* (8 / 12 jam).

### 24.20.5 Jam dan biaya [H, tarif 24.13.5]

| Pos | Jam | US$ |
|---|---|---|
| *Node* (c ≈ 0,504 per jam: 4 *node*, disk, IPv4), dari ±12 menit setelah langkah 3 sampai *scale-down* di akhir langkah 8 | ±6,8 (terburuk ±7,6) | ±3,4 (±3,8) |
| *Control plane* EKS (0,10 per jam), dari langkah 3 sampai klaster terhapus | ±7,4 (±8,1) | ±0,74 (±0,81) |
| VM *runner* menyala (±0,019 per jam) | ±7,6 (±8,3) | ±0,15 (±0,16) |
| **Total** | **klaster ±7,4 jam (terburuk ±8,1)** | **±US$4,3 (terburuk ±US$4,8)** |
| Batas keras 12 jam | 12 | ±US$7,5 |

Dasar menit per langkah:
- klaster: 10-30 siap dalam ±18 menit, 10-31 ±37 menit dengan satu *node* gagal;
- *run*: 18,5 menit per *run* (Part 23 §23.9);
- cek pemicu: 19 menit pada 10-31;
- hapus: ±18 menit pada 10-31.

Semua biaya dibayar dari kredit akun baru (BD-11). Perkiraan ±5,9 jam di Part 23 §23.9 tidak memuat pembuatan dan
penghapusan klaster (P1); ±6,4 jam di 24.19 juga belum memuatnya.

### 24.20.6 Paket untuk persetujuan pemilik

| Butir | Isi |
|---|---|
| Daftar *run* | 17 *run* (2 blok penuh × 8 + 1 dilayani-mati), urutan di 24.20.2; ditambah *ladder* R09/SR-1 (12 langkah) dan cek pemicu (3 ulangan) |
| Jam | klaster ±7,4 jam (terburuk ±8,1); batas lunak 9 jam, keras 12 jam |
| Biaya | ±US$4,3 (terburuk ±US$4,8; pada batas keras ±US$7,5), dari kredit |
| Kriteria henti | 24.20.4 |
| Deviasi aktif | D15 (S-L5 dilewati untuk pilot) |
| Tidak termasuk | kampanye; perubahan desain; pemakaian data pilot untuk uji |

## 24.21 Log pilot P1, 2026-11-01 (gerbang 4; BUKAN DATA TESIS)

**Ringkasan.**
- Pilot dijalankan menurut lembar perintah 24.20, pada klaster EKS baru (P1) di akun baru. Paket disetujui pemilik
  (24.20.6).
- Hasil langkah:
  - langkah 0 dan BD-1 lolos;
  - SR-1 lolos: *pod* dengan *shedding* bertahan sampai 90 req/s;
  - R09: C_SLO ≥ 49,5 req/s (tersensor);
  - cek pemicu menemukan F-P1 (di bawah);
  - **17 dari 17 *run* lolos DQ pada percobaan pertama**.
- Klaster dihapus tanpa sisa, dan VM *runner* dimatikan. Jam klaster **8,65 jam**, di bawah batas lunak 9 jam.
- Uji coba analisis (`k2_analysis.py report`) jalan ujung ke ujung.
- Dengan n = 2 pasangan, semua uji "tidak dapat diputuskan", sesuai aturan n minimum. Data pilot tidak dipakai untuk uji
  (R33).

Data: `experiment-results-topik-a-eks/pilot-P1/` (±185 MB, 17 *run*, `analysis/tables.md`, `results.json`) dan
`…/pilot-P1-r09/` (±50 MB, *ladder* R09/SR-1 dan cek pemicu). Keduanya tidak di-*commit* (ID akun, I-18). Salinan
sementara selama pilot ada di `…/pilot-P1-interim/`.

### 24.21.1 Linimasa (UTC)

| Waktu | Kejadian |
|---|---|
| 00:55 | sesi `aws login` profil `topik-a` kedaluwarsa; pemilik login (±00:57) |
| 00:59:28 | langkah 0 baca-saja lolos: akun baru, PAID ACTIVE, kredit di atas lantai, tanpa Organization dan Identity Center, kuota 32; sisa sumber daya hanya VM (*stopped*), disknya, ECR, *key pair*, *role*, dan SG |
| 01:00:26 | `runner-vm.sh start` (*credit guard* lolos); 01:00:46 `build-push.sh`: *digest* sama dengan *ladder* |
| 01:01:00 | `create-cluster.sh` mulai (jam klaster) |
| 01:0x | kunci *host* VM di IP baru sama dengan 10-31; `copy` 01:05, `push` 01:06 |
| 01:17:22 | eksctl: klaster dan 4 *node group* terbentuk |
| 01:19:00 | `ExpiredTokenException` saat eksctl menunggu *add-on* EBS CSI (rc 1), dan CLI laptop juga kedaluwarsa (**E16**) |
| ±01:29 | pemilik login ulang; *add-on* ternyata ACTIVE; 01:31:31 `create-cluster.sh --finish` rc 0 (E11) |
| 01:31:57–01:36:12 | `install-stack.sh`, *pre-pull*, `step0-checks.sh` rc 0 (BD-1, BD-2, BD-9, BD-12 lolos) |
| 01:32 | `runner-vm.sh access` dan `bootstrap` (VM melihat 4 *node* Ready) |
| 01:36:35–±02:10 | langkah 6: *ladder* R09/SR-1, `ladder`, dan `calibrate` |
| 02:11–02:30:22 | langkah 7: cek pemicu dan `calibrate` |
| ±02:30–03:58 | diagnosa F-P1 dan pertanyaan ke pemilik; klaster menganggur ±1,4 jam |
| ±03:58 | pemilik: "Ikuti aturan: 190m"; `t_cpu_m` 304 → 190 (salinan `k2-config.before-tcpu.json`) |
| 03:59:29–09:29:10 | langkah 8: `run-campaign-vm.sh pilot-P1 yes`. Tanpa *scale-up* (semua *node group* sudah 1); 17 *run* masing-masing 1.150–1.172 s; *runner* keluar 0; *node group* turun ke 0 |
| 05:18 | atas permintaan pemilik: salinan baca-saja 4 *run* selesai dianalisis di laptop (`pilot-P1-interim/`) |
| 09:31:53–09:39:59 | `delete-cluster.sh` rc 0: `prometheus-server` ke 0 (E15), PVC terhapus tanpa tertahan, klaster terhapus 09:39:56; daftar volume dan *stack* kosong |
| 09:30–09:4x | `runner-vm.sh fetch` (pilot-P1, pilot-P1-r09, log VM ke `pilot-P1/vm-logs/`) |
| 09:40:52 | inventaris A6: hanya VM dan disk 20 GiB-nya |
| 09:48:43 | `runner-vm.sh stop`; plan PAID ACTIVE (angka di `private/`) |

### 24.21.2 Versi dan kriteria henti

- **Versi = *ladder* 10-31:**
  - EKS 1.35 eks.27 (`upgradePolicy` EXTENDED), server v1.35.9-eks-577a51e, kubelet v1.35.8;
  - kernel 7.0.0-1014-aws, Ubuntu 24.04.5, containerd 2.2.1, AMI ami-039098a23ec4192f1;
  - *add-on* vpc-cni v1.22.4-eksbuild.10, kube-proxy v1.35.3-eksbuild.62, coredns v1.13.2-eksbuild.62,
    aws-ebs-csi-driver v1.67.2-eksbuild.1;
  - *platform version* eks.27 di 34 catatan `eks-platform-version.log` sepanjang langkah 8.
- **Kriteria henti:**
  - A1 tidak terjadi;
  - A2 lolos: AMD EPYC 7R13 di semua *node*; DQ model CPU lolos di 17 *run*;
  - A3 lolos;
  - A4 lolos: tanpa `dropped_iterations`;
  - A5 lolos: `prom_restarts` tanpa perubahan di 17 *run*;
  - A6 lolos;
  - A8 tidak terjadi.
- **Titik henti pilot:** BD-1 lolos; SR-1 lolos; *runner* tidak berhenti sesi.

### 24.21.3 Langkah 6: R09 dan SR-1

| Langkah (req/s, K = 50) | *Goodput* | p95 | *Shed* | `up` / Ready | Buta |
|---|---|---|---|---|---|
| 40,5 ×3 | 40,5 | 919 ms | 0% | 1 / 1 | tidak |
| 45 ×3 | 45,0 | 914–920 ms | 0% | 1 / 1 | tidak |
| 49,5 ×3 | 49,5 | 918–923 ms | 0% | 1 / 1 | tidak |
| 80 | 43,32 | — (*shed*) | 45,9% | 1 / 1 | tidak |
| 85 | 43,07 | — | 49,3% | 1 / 1 | tidak |
| 90 | 43,30 | — | 51,9% | 1 / 1 | tidak |

`calibrate` (dengan salinan putaran 1 10-30):

| Angka | Pilot (klaster hari ini) | *Ladder* 10-31 | *Ladder* 10-30 |
|---|---|---|---|
| C_SLO | **≥ 49,5** (tersensor di puncak *grid*) | 45 | 50 |
| P | 43,30 | 41,82 | 43,89 |
| λ_runtuh_hidup | **> 90** (tersensor) | 100 | 125 |
| T_CPU (kurva) | 244m | 304m | 232m |
| CPU per permintaan pada C | 6,41 ms | 8,25 ms | 6,11 ms |

- **SR-1:** margin terbukti ≥ 90 / 67,5 = 1,33 ≥ 1,25. Syarat R03 terpenuhi di klaster ini.
- **R09:** pergeseran C ≥ +10% terhadap 45, tepat satu langkah. Aturan "> 1 langkah" tidak terpicu secara harfiah, tetapi
  nilainya tersensor. Penggantian angka turunan adalah keputusan pemilik sebelum gerbang 5.
- **Antarklaster:** klaster ini mirip 10-30. Jadi klaster 10-31 yang menyimpang (24.16.6). Dengan tiga klaster, CPU per
  permintaan pada C bernilai 6,1 / 8,3 / 6,4 ms.

### 24.21.4 Langkah 7: cek pemicu dan temuan F-P1

| Jalur (target 304m untuk CPU) | Rasio 3 ulangan | Rerata | Toleransi R18 | Di dalam 1,10 ± toleransi |
|---|---|---|---|---|
| laju diterima | 1,100 / 1,100 / 1,100 | 1,100 | ±0,03 | ya |
| laju selesai | 1,100 / 1,100 / 1,099 | 1,100 | ±0,03 | ya |
| H2p | 0,691 / 0,660 / 0,711 | 0,687 | ±0,051 | tidak |
| Resource | 0,876 / 0,879 / 0,881 | 0,879 | ±0,03 | tidak |

- T_CPU sesi (MF-1, dari H2p) = **190m** (galat baku relatif 2,15%). Batas rasio di sesi ini: CPU 2,07, laju 1,875.
- **F-P1 (temuan, penyebab [P]):**
  - Pada langkah 39,6 req/s, CPU semua *pod* (`k2:container_cpu_usage_cores:rate1m`, grup `k2-diagnostics`) dan
    *metrics-server* (Resource) sama-sama membaca 0,266 *core*. H2p (`…:rate1m_ready`, grup `k2-autoscaling-signals`)
    membaca 0,202.
  - Rasio berpasangan *ready/all* bermedian 0,782; pada 10-31 nilainya 1,003.
  - Ekspresinya sama. Yang berbeda hanya grup aturan dan fase evaluasinya: *signals* pada detik 10,0 dari siklus 15 s,
    *diagnostics* pada 0,1 s. Durasi grup ≤ 2 ms, dan hanya ada satu deret cAdvisor per kontainer.
  - Dugaan [P]: fase evaluasi terhadap stempel waktu sampel cAdvisor.
- **Keputusan pemilik (±03:58):** "Ikuti aturan: 190m" (R17/MF-1: satu T_CPU untuk CPU-hidup dan CPU-mati).
  - Akibatnya, CPU-mati (Resource) membaca 0,266 / 0,190 = 1,40 pada 1,1 × L\*, sehingga memicu lebih awal daripada
    pemicu yang setara.
  - Di *run*, CPU-mati pertama melewati 1,1 × target pada +18 s dan +41 s; laju-hidup pada +50–57 s.
  - Hal ini dicatat untuk gerbang 5. Pilihannya: T_CPU per jalur (R17), atau memperbaiki fase grup aturan. Keduanya
    mengubah templat atau *values*, jadi gerbang 3 terbuka lagi.

### 24.21.5 Langkah 8: hasil 17 *run* (deskriptif, n = 2 per konfigurasi; bukan data tesis)

| Konfigurasi | Fraksi buruk (median [min, maks]) | Replika maks | T_cukup-Ready (s) | Pertama > 1,1 × target (s) | Sinyal |
|---|---|---|---|---|---|
| B1-mati | 0,989 [0,989; 0,990] | 1 | — | — | — |
| CPU-mati | 0,145 [0,131; 0,158] | 5 | 38; 61 | 18; 41 | tersedia; `up` = 0 di 7–9% sampel |
| laju-mati | 0,990 [0,990; 0,990] | 1 | tidak tercapai | — | buta ±93% |
| laju-mati-T | 0,990 [0,990; 0,990] | 1 | tidak tercapai | — | *scrape* bertahan; penghitung kurang |
| B1-hidup | 0,811 [0,799; 0,822] | 1 | — | — | — |
| CPU-hidup | 0,111 [0,106; 0,117] | 3 | 68; 69 | 48; 49 | tersedia |
| laju-hidup | 0,120 [0,112; 0,127] | 2 | 77; 70 | 57; 50 | tersedia (buta 2–8%) |
| dilayani-hidup | 0,144 [0,139; 0,148] | 2 | 81; 86 | 66; 66 | tersedia (kurang 7%) |
| dilayani-mati (n = 1) | 0,990 | 1 | tidak tercapai | — | buta 95% |

**Selisih per blok (blok 1; blok 2) dan SD:**

| Kontras | Blok 1; blok 2 | SD | HL | Catatan |
|---|---|---|---|---|
| S1a = B1-hidup − laju-hidup | 0,672; 0,710 | 0,027 | 0,691 | — |
| S1b = B1-mati − laju-mati | −0,0001; −0,0012 | 0,0008 | — | di lantai |
| S5 = laju-mati − laju-mati-T | −0,0001; 0,0005 | 0,0004 | — | sesuai prediksi SR-5 "tidak terbukti" |
| S2 = laju-mati − CPU-mati | 0,859; 0,832 | 0,019 | — | CPU-mati diuntungkan F-P1 |
| S3 = CPU-hidup − laju-hidup | −0,022; 0,004 | 0,018 | −0,0085 | di dalam ±m |
| S4a = dilayani-hidup − laju-hidup | 0,021; 0,027 | 0,004 | 0,024 | — |

**Angka untuk gerbang 5:**
- m sementara = 0,811 × 15 / 420 = **0,0290**. Di transien 10-31 nilainya 0,0338.
- Rasio jenuh RM4 dari B1-hidup per blok penuh: 1,114 / 1,108, jadi baris "≥ 1". Syarat S13 tidak terpenuhi di klaster
  ini.
- Efek perlindungan langsung *shedding* (B1-mati − B1-hidup) = 0,178.
- Perbandingan dengan proksi: SD S3 dari 2 blok 0,018, sedangkan proksi K1 0,024 (SR-10). Dua pasangan belum cukup untuk
  memilih b.

### 24.21.6 Jam dan biaya [H, tarif 24.13.5]

| Pos | Jam | US$ |
|---|---|---|
| *Node* (±01:13 sampai *scale-down* ±09:30) | ±8,3 | ±4,2 |
| *Control plane* (01:01:00–09:39:56) | 8,65 | ±0,87 |
| VM *runner* (01:00:26–09:48:43) | 8,8 | ±0,17 |
| **Total** | **klaster 8,65 jam** | **±US$5,2** |

Biaya ini di atas perkiraan paket (±US$4,3, terburuk ±US$4,8), tetapi di bawah plafon batas keras (±US$7,5).
Penyebabnya klaster menganggur ±1,4 jam saat menunggu keputusan F-P1, dan ±10 menit saat menunggu login ulang (E16).
Semua dibayar dari kredit. Tagihan sebenarnya dibaca pemilik di Billing → Credits ±24 jam kemudian.

### 24.21.7 Temuan dan deviasi

- **E16 sesi `aws login` kedaluwarsa** ±16–22 menit setelah login: eksctl berhenti dengan `ExpiredTokenException`, dan
  CLI laptop juga. Penyebabnya [BD]: pada 10-31 sesi bertahan ±4 jam.
  - Pemulihan: login ulang, lalu `create-cluster.sh --finish` (E11).
  - Langkah panjang aman karena berjalan di VM dengan *role* *instance*.
  - Usul: login tepat sebelum `create-cluster.sh`, dan cek `sts` sebelum setiap langkah laptop.
- **F-P1 H2p ≠ Resource** (24.21.4): keputusan pemilik "Ikuti aturan". Perbaikannya diputuskan sebelum gerbang 5.
- **Batas lunak:** tidak terlewati (8,65 jam).
- **Tanpa deviasi desain.** Semua langkah mengikuti 24.20.3. Waktu tunggu bukan deviasi.
- **Sisa perkakas:**
  - `run-campaign-vm.sh` melewati *scale-up* dengan benar;
  - E15 bekerja;
  - E10 tidak terpicu;
  - E11 terbukti.

### 24.21.8 Status gerbang 4 dan langkah berikutnya

- **Sudah:**
  - gladi lengkap jalur kampanye;
  - DQ 17/17;
  - uji coba analisis lengkap (`analysis/tables.md`);
  - R09 dan SR-1 terukur;
  - kalibrasi MF-1;
  - angka awal m dan rasio jenuh.
- **Belum (pekerjaan gerbang 4, tanpa biaya *cloud*):**
  1. simulasi daya b (SR-10) dengan varians pilot, lalu keputusan b_H3′;
  2. m dibekukan (R61, `h3_margin`);
  3. keputusan atas F-P1 (T_CPU per jalur atau perbaikan fase), R09 (C ≥ 49,5 tersensor), dan baris H4a (rasio ≥ 1 di
     klaster ini);
  4. draf tabel dan gambar BAB 4 dari `tables.md`;
  5. saran tinjauan yang dijadwalkan sebelum gerbang 5 (Part 23 §23.18).
- **Sesudah itu:**
  - gerbang 5: pembekuan, *commit* + *tag*;
  - gerbang 6: *red team* bersama pembimbing; S-L5 tetap dibutuhkan;
  - gerbang 7: daftar periksa peluncuran;
  - kampanye.

## 24.22 Analisis gerbang 4 sesudah pilot (2026-11-01, tanpa biaya *cloud*)

**Permintaan pemilik:** "Ya, lanjutkan" (simulasi daya b dan keputusan F-P1). Data: `experiment-results-topik-a-eks/pilot-P1/`
(`analysis/results.json`). Kode yang dipakai: `k2_topik_a.b_rule_equiv` (R47 v0.6), tanpa perubahan.

### 24.22.1 m (R61), dari aturan tertulis

m = median fraksi buruk B1-hidup pilot × 15 / 420 = 0,8108 × 15 / 420 = **0,0290** (B1-hidup 0,7994 dan 0,8223).
- Sebagai pembanding, transien 10-31 memberi 0,0338.
- Menurut R61, nilai ini dibekukan sebagai `h3_margin` sebelum gerbang 5.

### 24.22.2 Varians dan simulasi daya b′ (SR-10)

**Derau per *run*** dihitung dari empat konfigurasi hidup yang tidak di lantai: CPU-hidup, laju-hidup, dilayani-hidup, dan
B1-hidup, masing-masing 2 *run*.
- SD gabungan per *run* = 0,0108 (df 4).
- SD selisih di dalam blok = √2 × 0,0108 = **0,0153**. Ini mengasumsikan tanpa korelasi di dalam blok, jadi konservatif.
- Dari dua blok langsung: SD S3 = 0,0183 (df 1).

**Simulasi** b′_perlu = b terkecil dengan P(setara) ≥ 0,8, dengan S3 = δ = 0,0119, m = 0,0290, uji eksak HL 95% (TOST),
20.000 ulangan [H]:

| SD selisih | Asal | b′_perlu | P(setara) pada b = 10 |
|---|---|---|---|
| 0,0153 | titik estimasi pilot | 10 | 0,86 |
| 0,0183 | dua blok pilot | 13 | 0,73 |
| **0,0238** | **batas atas 80% satu sisi dari SD pilot (df 4)** | **19** | 0,51 |
| 0,0240 | proksi K1 (R47) | 19 | 0,50 |
| 0,0296 | batas atas 90% | 27 | 0,33 |
| 0,0363 | batas atas 95% | 40 | 0,18 |

**Dasar aturan batas atas:** Browne, R. H. (1995). On the use of a pilot sample for sample size determination.
*Statistics in Medicine*, 14(17), 1933–1940, doi:10.1002/sim.4780141709 [F, metadata dan abstrak Crossref dibaca
2026-11-01].
- Abstraknya menyebut bahwa SD pilot apa adanya kemungkinan besar memberi daya sebenarnya di bawah rencana.
- Batas atas satu sisi 100(1 − γ)% dari SD memberi ukuran sampel yang cukup pada sedikitnya 100(1 − γ)% studi.
- Tingkat γ tidak ditetapkan di abstrak, jadi γ = 0,2 (80%) adalah pilihan konvensi [DEC; teks lengkap tidak dapat
  dibuka].

**Kepekaan:** b′_perlu sangat peka terhadap SD (10 → 40). Dua *run* per konfigurasi memberi df kecil.

**Akibat biaya** [H]: satu blok H3 = 2 *run* ≈ 0,65 jam klaster ≈ US$0,4.
- b_H3′ = 19 berarti 9 blok H3, bukan 3. Kampanye menjadi 10 × 8 + 9 × 2 + 3 = **101 *run***, ±37 jam klaster, +±US$2,4
  terhadap b = 13.

### 24.22.3 Opsi atas F-P1, R09, dan baris H4a

| Butir | Opsi | Dasar | Kepekaan | Rekomendasi |
|---|---|---|---|---|
| **F-P1** (H2p ±22% di bawah Resource) | **(a) T_CPU per jalur:** CPU-hidup memakai T dari H2p dan CPU-mati memakai T dari Resource, keduanya = bacaan jalur pada 1,1 × L\* / 1,1 | rumus R17 diterapkan per jalur; cek pemicu sudah mengukur keduanya (R18) | memulihkan "pemicu tunak setara" untuk H2 dan H3′. Butuh kunci konfigurasi baru, templat `cpu.yaml`, `k2_checks trigger`, dan uji, sehingga gerbang 3 terbuka lagi (cek kind, ±½ hari, tanpa biaya *cloud*) | **ya** |
| | (b) cari dan perbaiki sumber selisih (fase grup aturan) | penyebab [P] | memindahkan aturan H2p keluar dari grup sinyal merusak syarat "satu grup" H3′; hasilnya belum pasti | tidak sekarang; dapat dicek di kind |
| | (c) tetap satu T_CPU dari H2p (aturan sekarang) + batasan BAB 5 | R17 apa adanya | CPU-mati memicu pada ±0,79 × beban pemicu setara. Arah H2 kokoh (laju-mati buta), tetapi besar S2 dibesar-besarkan, padahal H2 dibaca sebagai besar efek | tidak |
| **R09** (C ≥ 49,5 tersensor vs 45) | **tetap angka *ladder* 10-31** (L\* 36, λp 67,5, K 50); T_CPU per sesi (MF-1) | R09: diganti hanya bila bergeser > 1 langkah, dan di sini tepat 1 langkah; mengganti angka berarti transien R03 baru | variasi antarklaster dilaporkan per sesi (batas rasio, rezim RM4) | **ya** |
| **H4a** (rasio jenuh 1,11 di klaster ini) | tanpa perubahan; baris RM4 ditentukan kampanye (MF-3) | aturan 23.6 sudah memuat baris "≥ 1" dan "kedua sisi 1" | klaim RM4 (3) kemungkinan tidak dapat dibuat; uji tetap jalan | **ya** (SR-14 tetap tidak direkomendasikan) |

### 24.22.4 Pembahasan dengan pemilik (2026-11-01): dasar tiap opsi

Pemilik menunda keputusan dan meminta dasarnya dulu ("Untuk batas atas 90% ada referensinya? … Bisa jelaskan F-P1? … R09
solusi yang paling tepat apa?").

**Tingkat batas atas SD pilot.**
- Literatur:
  - Browne (1995), doi:10.1002/sim.4780141709;
  - Kieser & Wassmer (1996), *Biometrical Journal* 38(8), 941–949, doi:10.1002/bimj.4710380806.
- Keduanya menyatakan bahwa batas atas satu sisi 100(1 − γ)% memberi daya rencana dengan peluang ≥ 1 − γ [F, abstrak
  Crossref dibaca 2026-11-01]. Tidak satu pun abstrak menetapkan γ.
- Jadi 80% dan 90% sama-sama penerapan aturan yang berbasis. Yang berbeda hanya **tingkatnya**, dan tingkat itu pilihan
  pemilik [DEC].
- 80% sejalan dengan konvensi daya 0,8 yang sudah dipakai (Cohen 1988, R47).
- Sim & Lewis (2012), doi:10.1016/j.jclinepi.2011.07.011, mengutip keduanya, tetapi abstraknya tidak tersedia di Crossref.

**F-P1, dasar yang terverifikasi** [F, kode `promql/functions.go` dan `rules/group.go` cabang `main`, serta dok konfigurasi,
dibaca 2026-11-01]:
- `rate()` mengekstrapolasi ke tepi jendela hanya bila jarak sampel ke tepi < 1,1 × rerata jarak antarsampel. Bila jarak
  itu ≥ ambang, ekstrapolasi hanya setengah rerata jarak.
- `honor_timestamps` bawaan `true`: stempel waktu dari target dipakai.
- Fase evaluasi grup aturan = hash (nama, berkas) modulo *interval*. Jadi fasenya tetap per grup dan berbeda antargrup.
  Grup mendukung `query_offset`.

**F-P1, yang belum terverifikasi** [BD]: apakah sampel `container_cpu_usage_seconds_total` dari kubelet/cAdvisor membawa
stempel waktu sendiri (sumber cAdvisor tidak terbuka).

**F-P1, dugaan mekanisme** [P]: bila sampel CPU membawa stempel waktu pengumpulan kubelet yang lebih tua daripada saat
*scrape*, maka pada fase evaluasi tertentu sampel terbaru di jendela 60 s berumur ≥ 16,5 s.
- Ekstrapolasi ujung lalu hanya 7,5 s, sehingga `rate` membaca rendah sekitar (gap − 7,5) / 60. Contoh: gap 20 s → −21%,
  cocok dengan −22% yang teramati.
- Grup lain dengan fase berbeda tidak terkena.
- *metrics-server* menghitung dari dua sampel tanpa ekstrapolasi, jadi bacaannya benar.

**F-P1, rekomendasi direvisi:**
1. Verifikasi di kind (tanpa biaya): bandingkan `timestamp(container_cpu_usage_seconds_total)` dengan waktu *scrape*, dan
   rasio *ready/all* pada beberapa fase atau `query_offset`.
2. Bila terbukti, perbaiki di sumber dengan `honor_timestamps: false` untuk *job* cAdvisor. Kedua jalur CPU lalu membaca
   nilai yang benar. Perubahan ini menyentuh *values* Prometheus, jadi gerbang 3 terbuka lagi. MF-1 tetap jadi pengaman.
3. T_CPU per jalur hanya menambal, dan tidak menangani bias yang berbeda per *pod* sesudah *scale-up*.

**R09, rekomendasi:**
- Tetap pakai angka mutlak *ladder* 10-31 (L\* 36, λp 67,5, K 50), sesuai aturan tertulis.
- Jadikan ukur ulang R09 + margin SR-1 sebagai cek awal setiap sesi kampanye dengan aturan henti yang dipra-registrasi
  (±35 menit per sesi).
- Laporkan C_SLO, batas rasio, dan rezim RM4 per sesi.
- Alternatif yang ditimbang: menurunkan angka dari klaster pilot (perlu transien R03 baru dan margin ≥ 93,75 req/s, ±1–1,5
  jam *cloud*), atau angka relatif per sesi (perubahan desain).

### 24.22.5 Verifikasi F-P1 di kind (2026-11-01; DATA KIND, BUKAN DATA TESIS)

**Pemilik:** "Ya, verifikasi di kind". Data: `experiment-results-topik-a-kind/fp1-2026-11-01/` (`probe-a-honor-true.json`,
`probe-b-honor-false.json`, `honor-false-override.yaml`, log *ladder*). Skrip: `fp1probe.py` (baca-saja ke Prometheus).
- Klaster kind dibuat ulang dengan `kind-up.sh` (topik A). Rasio jam WSL 1,045 tidak memengaruhi cek ini, karena yang
  dibandingkan stempel waktu di jam yang sama.
- Beban: *ladder* 20 req/s (K = 50) pada satu *pod*. *Ladder* pertama gagal di `rollout status` (180 s) sebelum k6 jalan,
  jadi diulang.

| Ukuran (beban 20 req/s, satu *pod*) | `honor_timestamps` bawaan (`true`) | `honor_timestamps: false` (*job* `kubernetes-cadvisor`) |
|---|---|---|
| Waktu *scrape* − stempel waktu sampel `container_cpu_usage_seconds_total` | 1,1–14,9 s | 0,0 s |
| Jarak antarsampel | 13,8–19,5 s | 15,0–16,6 s |
| `rate(…[1m])` per detik evaluasi dalam siklus 15 s, sebagai × median (5 menit) | **0,90–1,14** (rendah di detik 14, tinggi di detik 8–11) | **0,94–1,00** |
| Rasio H2p / semua *pod* (fase grup kind: sinyal 4,3 s, diagnostik 9,4 s) | 1,00 (kebetulan) | 1,00 |

**Kesimpulan [F, kind]:**
- Sampel CPU dari kubelet/cAdvisor membawa stempel waktu sendiri yang tertinggal dan tidak teratur, dan Prometheus
  memakainya. Ditambah aturan ekstrapolasi `rate()` (24.22.4), hasil `rate[1m]` bergantung pada detik evaluasi grup aturan
  sampai ±10–14%.
- Di klaster pilot, grup sinyal (H2p) jatuh pada fase rendah (−22%), sedangkan grup diagnostik tidak.
- `honor_timestamps: false` menghapus selisih stempel waktu dan mempersempit rentang per fase dari 24% menjadi 6%. Sisa
  ±6% berasal dari nilai kubelet yang belum diperbarui di antara dua *scrape* [P].
- *metrics-server* tidak terkena, karena menghitung dari dua sampel bertimestamp.

**Usulan (keputusan pemilik):**
- `honor_timestamps: false` untuk *job* `kubernetes-cadvisor` di `infrastructure/k2/helm/prometheus-values.yaml`.
  Ini perubahan implementasi pada jalur ukur, untuk kedua jalur CPU.
- MF-1 tetap jalan, dan cek pemicu per sesi menjadi pengaman: rasio H2p dan Resource harus berada di dalam toleransi R18.
- T_CPU per jalur tidak diperlukan selama kedua jalur sepakat.
- Gerbang 3 terbuka lagi sampai *pipeline* dicek di kind dengan *values* baru: cek pemicu + satu blok + laporan, ±1–2 jam,
  tanpa biaya *cloud*.
- Klaster kind dibiarkan menyala untuk cek itu.

### 24.22.6 Keputusan pemilik dan cek ulang gerbang 3 di kind (2026-11-01)

**Keputusan pemilik** (sesudah 24.22.4–24.22.5):

| Butir | Kata pemilik | Akibat |
|---|---|---|
| F-P1 | "Terapkan + cek kind" | `honor_timestamps: false` untuk *job* `kubernetes-cadvisor` di `infrastructure/k2/helm/prometheus-values.yaml`; uji `test_cadvisor_scrape_ignores_the_kubelet_timestamps`; `run_tests.py` 81/81; Part 23 R20 |
| Blok H3′ | "Batas atas 80%: b = 19" | b_H3′ = 19, b_max ≥ 19; BB SD SR-10 ditutup (Part 23 R47) |
| R09 | "Tetap + cek per sesi" | angka *ladder* 10-31 tetap; *ladder* R09 + SR-1 di awal setiap sesi dengan aturan henti (Part 23 R09) |
| m | aturan R61 | m = 0,0290 dibekukan dari pilot |

Hasilnya Part 23 v0.6.2 (kampanye 101 *run*, ±40 jam klaster). Perubahan *values* Prometheus membuka gerbang 3 lagi.

**Cek ulang gerbang 3 di kind** (`experiment-results-topik-a-kind/fp1-2026-11-01/`, `gate3.log`, DATA KIND):

| Cek | Hasil |
|---|---|
| `install-stack.sh` (topik A) dengan *values* *repo* | rc 0; konfigurasi Prometheus yang dimuat memuat `job_name: kubernetes-cadvisor` dengan `honor_timestamps: false` |
| Cek pemicu (`k2_checks.py trigger`; bagian *live* di WSL, analisis `--reuse` di Windows karena Python WSL tanpa numpy) | 48/48 *poll* memuat keempat `currentMetrics`. Rasio terhadap target: laju diterima 1,059 / 1,055 / 1,044 dan laju selesai 1,059 / 1,055 / 1,044 (kind meregang waktu, rasio jam WSL 1,045); **H2p 0,949 / 0,939 / 0,984 (rerata 0,957) dan Resource 0,939 / 0,959 / 0,967 (0,955) → H2p / Resource = 1,00**; di klaster pilot sebelum perbaikan 0,78 |
| *Run* tunggal CPU-hidup *spike* (`singles/g3-ship-cpu-hidup-spike-115617`) | DQ1–DQ9 lolos; deret `k2_cpu_all`, `k2_cpu_ready`, dan *throttling* terekspor; tanpa `dropped_iterations`; fraksi buruk 0,138 (kind, indikatif) |
| Laporan analisis | tidak berubah oleh perbaikan ini; sudah diuji ujung ke ujung (24.19.1, 24.21) |

Dua kesalahan operator terjadi, dan keduanya bukan cacat perkakas:
- bagian analisis cek pemicu dijalankan dengan Python WSL tanpa numpy, lalu diulang dengan `--reuse` di Windows;
- *tag* *run* tunggal berhuruf besar ("G3") ditolak Kubernetes, lalu diulang dengan "g3".

**Gerbang 3 lolos lagi 2026-11-01** (pemilik: "Ya, tutup"). Klaster kind dihapus sesudah cek ini.

## 24.23 Gerbang 4 dan 5; gerbang 6 dan S-L5 dilewati (2026-11-01)

**Keputusan pemilik:** "Lakukan gerbang 5 dan gerbang 4. Skip gerbang 6, dan S-L5." Tidak ada perintah *cloud* dan
tidak ada biaya.

### 24.23.1 Gerbang 4 (pilot dan uji coba analisis): LOLOS 2026-11-01

| Syarat protokol | Bukti |
|---|---|
| Pilot *cloud* | pilot P1, 17/17 *run* lolos DQ (24.21) |
| Analisis lengkap dan draf tabel/gambar | `pilot-P1/analysis/tables.md` (semua tabel 23.6, 23.7, 23.5.5, 23.5.6); gambar draf `pilot-P1/analysis/figures/fig-pilot-fraksi-buruk.png` (fraksi buruk per konfigurasi dan blok) dan `fig-pilot-pod-ready-blok1.png` (*pod* Ready per konfigurasi hidup) |
| Cek definisi keluaran | lihat di bawah |
| Varians dan jumlah ulangan lewat simulasi | 24.22.2: b_H3′ = 19 (batas atas 80% SD pilot) |
| Pembekuan m | m = 0,0290 (24.22.1) |

**Cek definisi keluaran** (data pilot, 17 *run*):

| Keluaran | Definisi dan satuan | Cek |
|---|---|---|
| Fraksi permintaan buruk (primer) | porsi permintaan k6 dengan mulai di t [120, 540) s yang gagal (status ≠ 2xx/3xx, termasuk 503 *shed* dan *timeout*) atau lambat (> SLO 1.000 ms); tanpa satuan | identitas fraksi buruk = gagal + lambat: selisih maksimum 1,1 × 10⁻¹⁶ |
| *Error rate* | porsi gagal = ditolak (503) + gagal lain | identitas tepat (selisih 0,0); **rangkap dengan fraksi buruk**, jadi hanya sekunder (komposisi) |
| *Goodput* | permintaan sukses per detik di jendela (req/s) | CPU-mati 58,5, laju-mati 1,2 req/s pada k6 66,8 req/s, wajar |
| T_cukup-Ready / -sehat | detik sejak *onset* sampai *pod* Ready ≥ N_perlu (dan sehat), disensor 420 s | CPU-hidup 68–69 s, laju-hidup 70–77 s; tanpa HPA tersensor 420 s |
| Waktu pertama > 1,1 × target | detik sejak *onset*, dari bacaan HPA (`status.currentMetrics`) | yang diukur adalah bacaan HPA, bukan deret Prometheus; deret Prometheus dibaca terpisah oleh SR-9 (`t_received_over_1_1_s`, `t_h2p_over_1_1_s`) |
| Status sinyal tiga komponen | porsi *snapshot* HPA dengan metrik tak tersedia / kurang / *pod* NotReady (detik-*pod*) | laju-mati tak tersedia 0,93; laju-mati-T 0 tak tersedia tetapi 0,39 kurang; konsisten dengan mekanismenya |
| Replika-detik, CPU-detik | integral di jendela (*pod*·s, *core*·s) | CPU-mati 1.875 *pod*·s (maks 5 *pod*) |
| Δ_pemicu, Δ_eval (SR-9) | detik dan jumlah evaluasi 15 s | pilot: Δ_pemicu median −4,8 s; Δ_eval B1-hidup 1 dan 0 |
| CPU per permintaan pada λ0 (SR-18) | ms per permintaan, k6 t 60–120 s | 5,3–6,4 ms (klaster pilot) |

Tidak ada keluaran yang mengukur hal di luar definisinya. Satu rangkap (*error rate* di dalam fraksi buruk) dicatat sebagai
komposisi, bukan uji.

### 24.23.2 Gerbang 5 (pembekuan pra-registrasi): LOLOS 2026-11-01

- **Saran tinjauan yang dijadwalkan sudah diterapkan** (Part 23 §23.21):
  - teks: SR-3 (S14 dan anak kalimat H1, juga di kode `SENT_RM1_H1`), SR-5, SR-7, SR-11 (S15), SR-13, SR-15, SR-17, SR-19;
  - kode: SR-9 (`run_outcomes`: `t_received_over_1_1_s`, `t_h2p_over_1_1_s`, `delta_eval_s`, `delta_eval_n`; `h3_mechanism`
    dan baris laporan) dan SR-18 (`cpu_per_request_lambda0_ms`); `CACHE_VERSION` 104;
  - uji `run_tests.py` 82/82.
- **Yang dibekukan:** hipotesis dan aturan keputusan (23.4–23.7), register (23.11), dan 23.21, sebagai Part 23 v0.7.
- **Isi pembekuan:**
  - satu keluaran primer;
  - uji dan keluarga Holm;
  - margin kesetaraan H1b (δ) dan H3′ (m = 0,0290);
  - aturan DQ dan ulang;
  - b_H3′ = 19;
  - angka *ladder* dan aturan sesi (R09, MF-1, F-P1).
- **Commit dan *tag* `topik-a-prereg-v0.7`** (lihat `git log`). Perubahan sesudah ini ditulis sebagai eksploratori atau
  deviasi bertanggal.

### 24.23.3 Deviasi: gerbang 6 dan S-L5 dilewati

| # | Waktu | Deviasi | Kata pemilik | Risiko yang diterima |
|---|---|---|---|---|
| D16 | 2026-11-01 | Gerbang 6 (*red team* independen atas rencana beku bersama pembimbing) dilewati. Tinjauan pasca-*ladder* 2026-10-31 (D11) dan perbaikannya sudah ada, tetapi bukan atas rencana beku dan bukan bersama pembimbing | "Skip gerbang 6" | cacat yang baru terlihat oleh penguji atau pembimbing sesudah kampanye; tidak ada daftar *must-fix* gerbang 6 |
| D17 | 2026-11-01 | S-L5 (persetujuan prinsip pembimbing atas judul, rumusan masalah, dan hipotesis) dilewati juga untuk kampanye, bukan hanya *ladder* dan pilot (D1, D15). Rumusan kini memuat H3′ dan H5 | "Skip … S-L5" | pembimbing menolak atau meminta perubahan rumusan sesudah ±US$25–30 dan ±40 jam klaster terpakai |

**Status gerbang:** gerbang 1–5 lolos; gerbang 6 dilewati (D16). Gerbang 7 (daftar periksa peluncuran) adalah langkah
berikutnya sebelum kampanye. Isinya:
- persetujuan biaya, batas, dan kriteria henti oleh pemilik;
- versi yang ditangkap otomatis;
- isolasi *pool*;
- *pod* baru tiap *run*;
- urutan acak per sesi.

## 24.24 Kampanye sesi S1 (2026-11-01): gerbang 7 dilewati, peluncuran tanpa ditunggui

**Keputusan pemilik 2026-11-01:** "Skip gerbang 7, Langsung mulai kampanye saja. Lakukan dalam 1 aksi … Kampanye harus sudah
jalan dengan lancar sebelum weekly limit habis."

### 24.24.1 Deviasi D18

| # | Waktu | Deviasi | Kata pemilik | Risiko yang diterima |
|---|---|---|---|---|
| D18 | 2026-11-01 ±14:44 UTC | Gerbang 7 dilewati: daftar periksa peluncuran tidak dicentang terpisah, dan biaya, batas, serta kriteria henti kampanye tidak disetujui sebagai paket tersendiri. Kampanye dijalankan dalam satu sesi panjang tanpa ditunggui | "Skip gerbang 7, Langsung mulai kampanye saja" | biaya kampanye ±US$20–25 untuk *node* dan VM, ditambah *control plane* US$0,10 per jam sampai klaster dihapus pemilik, semuanya dari kredit; tidak ada orang yang memantau selama ±35 jam; sesi tunggal berarti blok sesi tidak bervariasi |

Unsur gerbang 7 yang tetap berjalan otomatis:
- versi dicatat per *run* (DQ8; `eks-platform-version.log` tiap 10 menit);
- isolasi *pool* (*taint* dan *node group*), *pod* baru tiap *run*, dan urutan acak ber-*seed*;
- *credit guard* sebelum VM dan klaster dibuat; kredit dicek ≥ US$45 sebelum mulai (angka privat).

### 24.24.2 Susunan sesi S1

- **Klaster** P1 baru, dibuat dari laptop: `create-cluster.sh experiment-results-topik-a-eks/kampanye-S1`, lalu *stack*,
  *pre-pull*, dan langkah 0.
- **Direktori:** `kampanye-S1/` (data tesis) dan `kampanye-S1-r09/` (cek awal sesi; salinan putaran 1 10-30 untuk
  `calibrate`).
- **Konfigurasi:** angka *ladder* 10-31 dan m = 0,0290 (`h3_margin`). `t_cpu_m` diganti T_CPU sesi dari cek pemicu.
- **Orkestrasi di VM** (`kampanye-S1-r09/vm-scripts/kampanye-S1.sh`, tmux `kampanye`, log `logs/kampanye-S1.log` dan
  `logs/kampanye-S1-run.log`):
  1. cek R09 + SR-1 (aturan henti R09: langkah 80 req/s runtuh atau buta → tanpa *run*);
  2. cek pemicu MF-1;
  3. rencana `plan-topik-a --session S1 --full 10 --full-start 1 --full-total 10 --h3 9 --lp2 0 --served-off-count 3
     --campaign-seed 20261101`: 10 blok penuh + 9 blok H3′ + dilayani-mati di 3 blok penuh = **101 *run***; *seed*
     urutan bawaan dari nama sesi "S1"; *seed* kampanye 20261101 [DEC, dicatat sebelum *run* pertama];
  4. `run-campaign-vm.sh kampanye-S1 yes` di bawah **batas keras 50 jam** (`timeout`);
  5. di akhir, apa pun hasilnya: *job* k6 dihapus, *node group* ke 0, dan VM dimatikan sendiri (`shutdown`; disk
     disimpan).
- **Perkiraan:** 101 × ±19,4 menit ≈ 32,7 jam, ditambah *run* ulang DQ dan cek awal ±1 jam, jadi selesai ±34–36 jam
  setelah mulai.

### 24.24.3 Linimasa peluncuran (UTC)

| Waktu | Kejadian |
|---|---|
| 14:44:18 | kredensial berlaku; plan PAID ACTIVE; kredit ≥ US$45 (angka privat) |
| ±14:45 | `runner-vm.sh start` (*credit guard* lolos); `build-push.sh`: *digest* sama dengan pilot |
| ±14:47 | `create-cluster.sh` (jam klaster mulai); kali ini tanpa token kedaluwarsa (rc 0) |
| ±14:5x | kunci *host* VM di IP baru sama dengan sebelumnya; `copy` (kode = *tag* + perbaikan F-P1; md5 `k2_topik_a.py` dan `prometheus-values.yaml` sama dengan laptop); `push` |
| –15:07:16 | `install-stack.sh` rc 0, *pre-pull* rc 0, `step0-checks.sh` rc 0 (BD-1, BD-9, BD-12 lolos) |
| 15:07:44–15:08:13 | peluncur terpisah (`launch-from-laptop.sh`, `launch.log`): `access` dan `bootstrap` rc 0; VM melihat 4 *node* |
| 15:08:21 | orkestrator `kampanye-S1.sh` mulai di tmux `kampanye`; 15:08:23 *ladder* R09/SR-1 (`kampanye-S1-r09/ladders/ship_n1_20261101T150822`) |

### 24.24.4 Akhir sesi S1 dan pengambilan data (2026-11-03)

**Jalannya sesi** (log VM `kampanye-S1/vm-logs/kampanye-S1.log`, `kampanye-S1-run.log`):

| Waktu (UTC) | Kejadian |
|---|---|
| 2026-11-01 15:08:23–15:41:51 | cek R09 + SR-1 (`kampanye-S1-r09/ladders/ship_n1_20261101T150822`): C_SLO 49,5; *goodput* 80 / 85 / 90 req/s = 43,63 / 43,26 / 43,30, tidak buta → **SR-1 lolos** |
| –16:00:44 | cek pemicu MF-1: T_CPU 304 → **246m**; rasio rerata diterima 1,100, dilayani 1,100, **H2p 0,889, Resource 0,896** (sepakat sesudah perbaikan F-P1) |
| 16:00:44 | rencana S1: 101 *run*, 19 blok (10 penuh, 9 H3′); *seed* urutan 915844441, *seed* kampanye 20261101; dilayani-mati di blok penuh 2, 7, 10 |
| 16:01:29 – 2026-11-03 00:20:03 | 101 *run*, semuanya DQ lolos pada percobaan pertama; *runner* keluar 0 ("finished"), tanpa kena batas 50 jam |
| 00:21:16–00:21:25 | *job* k6 dihapus, *node group* ke 0 (rc 0), lalu VM mati sendiri |

**Pengambilan dan verifikasi** (2026-11-03 08:08–08:24, laptop):
- Kredensial berlaku. VM dinyalakan (*credit guard* lolos), kunci *host* cocok, lalu VM dimatikan lagi 08:24:15. Plan
  PAID ACTIVE (angka di `kampanye-S1/private/`).
- **Manifest SHA-256** dibuat di VM untuk setiap berkas:
  - `kampanye-S1`: 5.565 berkas, salinannya di `archive/MANIFEST-kampanye-S1.sha256`;
  - `kampanye-S1-r09`: 200 berkas.
- Arsip `kampanye-S1-results.tgz` (533.912.750 *byte*, berisi 5.565 berkas) diambil ke `experiment-results-topik-a-eks/archive/`:
  - SHA-256 laptop = VM = `df08336e0cb1cae0b3f616f9666accf4798805f153bd732e20a9dfa91ac4341b`;
  - diekstrak ke direktori sementara, dan ke-5.565 berkas lolos `sha256sum -c`;
  - lalu digabung ke `kampanye-S1/`, dan ke-5.565 berkas lolos lagi di tempat akhirnya.
- Satu-satunya berkas lokal yang tertimpa adalah `k2-config.json`: versi laptop (T_CPU 304) diganti versi VM yang dipakai
  101 *run* (T_CPU 246). Versi laptop identik dengan `k2-config.before-tcpu.json` di VM.
- `kampanye-S1-r09`: 200 berkas lolos manifest. Satu berkas hanya ada di laptop (`vm-scripts/launch-from-laptop.sh`).
- Log VM lolos manifestnya.
- **Cek isi:**
  - rencana 101 *run* = 101 direktori = 101 entri `k2-state.json`; tanpa direktori asing;
  - komposisi konfigurasi sesuai desain: CPU-hidup dan laju-hidup 19, dilayani-mati 3, lainnya 10;
  - setiap `k6-results.json.gz` cocok dengan MD5 yang dicatat saat diambil dari klaster, dan terbaca penuh;
  - DQ lolos 101/101;
  - versi awal sama di semua *run* (server v1.35.9-eks-577a51e, kubelet v1.35.8);
  - *platform version* eks.27 di 194 catatan;
  - CPU semua *node* AMD EPYC 7R13.
- **Sisa sumber daya pada 08:24:52:**
  - VM *stopped* dan disk 20 GiB-nya;
  - klaster EKS `k2` (*control plane*, *node group* 0) dan satu volume gp3 10 GiB (PVC Prometheus, *available*);
  - dua repositori ECR.
  Klaster belum dihapus: penghapusan butuh kata pemilik.

### 24.24.5 Penghapusan klaster dan penerbitan data (2026-11-03)

- **Penghapusan klaster** (pemilik: "Ya, hapus klaster"):
  - `delete-cluster.sh experiment-results-topik-a-eks/kampanye-S1` rc 0; klaster terhapus 08:51:07 UTC, dan daftar *stack*
    kosong.
  - Seperti di pilot, *node group* sudah 0, sehingga *driver* EBS CSI tidak menghapus volume PVC. Volume
    `vol-0d182ff156d4a691e` (10 GiB, *available*, *tag* `prometheus-server` / `monitoring` / `ebs.csi.aws.com/cluster`)
    dihapus manual sesudah *tag*-nya dicek (rc 0, dicatat di `delete-cluster.log`).
  - Inventaris 08:52:06: hanya VM *runner* *stopped* dan disk 20 GiB-nya, ditambah dua repositori ECR.
  - Usul perkakas: `delete-cluster.sh` menghapus volume bertanda klaster yang masih *available* sesudah eksctl.
- **Penerbitan** (pemilik: "commit dan push data experiment"):
  - salinan bermasking di `experiment-results-topik-a/`: 5.797 berkas, `private/` tidak ikut (11 berkas);
  - 824 berkas berubah karena masking, tanpa sisa ID, IP, atau angka kredit, dan JSON tetap valid;
  - lihat `experiment-results-topik-a/README.md`.
  - Data asli tetap di `experiment-results-topik-a-eks/` (*gitignored*).

## 24.25 Analisis konfirmatori sesi S1 (2026-11-03)

**Kata pemilik 2026-11-03:** "Ya, jalankan" (analisis konfirmatori persis seperti yang dibekukan).

### 24.25.1 Cara menjalankan dan uji silang

- **Perintah:** `k2_analysis.py report experiment-results-topik-a-eks/kampanye-S1` dengan `tools/python312`; rc 0, ±3 menit.
  Keluarannya `analysis/tables.md`, `analysis/results.json`, dan `analysis/cache/` (di folder data asli, *gitignored*;
  salinan terbitnya lihat 24.25.7).
- **Kode = *tag* `topik-a-prereg-v0.7`:** `git diff topik-a-prereg-v0.7` kosong untuk `scripts/k2` dan `infrastructure/k2`
  (HEAD 4039283).
- **Masukan beku:** r = 1,5 (δ = 0,0119), m = 0,0290 (`h3_margin`), T_CPU sesi 246m (MF-1), SLO 1000 ms, α satu sisi
  0,025, Holm RM1.
- **Tanpa `analysis/calibration.json` di direktori kampanye.** Akibatnya hanya dua hal:
  - baris aturan blok Tabel 23.7 kosong (informasi saja; b_H3′ = 19 sudah dibekukan);
  - cadangan rasio jenuh *ladder* tidak dipakai, karena MF-3 memakai rasio B1-hidup kampanye sendiri.
- **Uji silang:**
  1. Hitung ulang independen dengan `scipy.stats.wilcoxon(method="exact")` dan interval HL eksak dari rata-rata Walsh.
     p, HL, dan interval sama sampai empat desimal untuk S1a, S1b, S5, S2, S3, S4a, dan kedua TOST.
  2. `report` pada salinan bermasking `experiment-results-topik-a/kampanye-S1`. `tables.md`, `results.json`, dan *stdout*
     identik *byte* demi *byte* dengan data asli. Keluarannya dipindah ke *scratchpad*, jadi salinan terbit tetap sama
     dengan *commit* 4039283 (keluaran yang sama lalu diterbitkan, lihat 24.25.7).
  3. Ke-103 berkas keluaran analisis tidak memuat ID akun, IP pemilik, atau angka kredit.

### 24.25.2 Inventaris

- 101 *run* di 19 blok (10 penuh, 9 H3′). DQ lolos 101/101 pada percobaan pertama.
- Tanpa blok terputus, tanpa *run* ulang, tanpa eksklusi.
- Tabel 23.5.6 A kosong menurut desain, karena λp2 gugur di v0.6.

### 24.25.3 Putusan (aturan 23.6, tingkat pada δ)

| Keluarga | Hipotesis | n | p satu sisi | α langkah | Estimasi HL | Interval | Putusan |
|---|---|---|---|---|---|---|---|
| RM1 | H1a, S1a = B1-hidup − laju-hidup | 10 | 0,0010 | 0,0083 | 0,7103 | [0,6924; 0,7282] (98,3%) | didukung (bermakna) |
| RM1 | H1b TOST, S1b = B1-mati − laju-mati | 10 | 0,0010 | 0,0083 | 0,0002 | [−0,0002; 0,0006] (98,3%) | setara secara praktis |
| RM1 | **H1** = H1a ∧ H1b (p_H1 = maks) | — | 0,0010 | 0,0083 | — | — | **didukung** (Holm menolak) |
| RM1 | **H5**, S5 = laju-mati − laju-mati-T | 10 | 0,5000 | 0,025 | 0,0000 | [−0,0003; 0,0003] (95%) | **tidak terbukti** |
| RM1 | **H2**, S2 = laju-mati − CPU-mati | 10 | 0,0010 | 0,0125 | 0,8187 | [0,7360; 0,8413] (97,5%) | **didukung (bermakna)** |
| RM2 | **H3′**, S3 = CPU-hidup − laju-hidup, ±m | 19 | p_TOST 0,7294 | 0,025 | 0,0321 | [0,0214; 0,0425] (95%) | **tidak dapat disimpulkan** (½ m: laju unggul secara praktis; 2 m: setara secara praktis) |
| RM4 | **H4a**, S4a = dilayani-hidup − laju-hidup | 10 | 0,0020 | 0,025 | 0,0298 | [0,0107; 0,0469] (95%) | **didukung (bermakna)**, baris rasio ≥ 1 |

- Putusan RM1 dan RM4 sama pada ½ × δ dan 2 × δ.
- **Catatan lantai:** ketiganya runtuh (B1-mati 0,9898, laju-mati 0,9897, laju-mati-T 0,9896).
- **RM4:** rasio jenuh per blok penuh 1,098–1,118 (median 1,105). Semuanya ≥ 1, jadi syarat S13 tidak terpenuhi.
  Prediksi *ladder* 10-31 adalah 1,056.
- **Syarat tafsir RM2 (MF-1):** sesi S1 punya satu T_CPU (246m), dikalibrasi di *node* `sut`-nya sendiri. Batas rasio CPU
  2,08, batas rasio laju 1,875.
- **Klaim gabungan:** H2 bermakna dan H3′ tidak dapat disimpulkan, jadi cabang "—" (tanpa klaim gabungan).

**Kalimat simpulan (teks beku 23.6):**
- **RM1, H1 + H5:** baris "didukung | tidak terbukti", ditambah catatan lantai "ketiganya runtuh (B1-mati, laju-mati,
  laju-mati-T): letak *endpoint* tidak memulihkan penskalaan".
- **RM1, H2:** "Tanpa *shedding*, HPA CPU lebih andal daripada HPA laju, dengan selisih ≥ δ (±⅓ siklus HPA pada r = 1,5)."
- **RM2:** baris "tidak dapat disimpulkan", disertai syarat tafsir MF-1 di atas.
- **RM4:** baris "≥ 1 | apa pun".
- **Klaim gabungan:** "Tanpa *shedding* CPU lebih andal; dengan *shedding* perbedaan laju dan CPU tidak dapat disimpulkan
  atau diputuskan. Tidak ada klaim gabungan."

### 24.25.4 Catatan pemeriksaan

- **G-A1 (teks kode, bukan putusan).** Kalimat H2 di kode (`SENT_RM1_H2`, `k2_topik_a.py` baris 447–448) masih "±setengah
  siklus HPA pada sistem ini", yaitu teks r = 2,1. Teks beku 23.6 di *tag* sudah "±⅓ siklus HPA pada r = 1,5" (SR-17).
  Putusannya sama. Naskah memakai teks beku, dan kode tidak diubah sesudah pembekuan.
- **G-A2.** Kepala `tables.md` masih "(Part 23 v0.5.1); angka hanya menguji bahwa *pipeline* benar". Itu teks templat.
  Label datanya sudah benar ("DATA TESIS").
- **Mekanisme H3′ (deskriptif, SR-9):**
  - CPU melewati 1,1 × target median 18,4 s sesudah laju (n = 19);
  - T_cukup-Ready CPU-hidup 88 s vs laju-hidup 68 s;
  - S3 > 0 di 17 dari 19 blok (blok 3 dan 13 negatif); uji berarah S3 > 0 (deskriptif) p < 0,0001.
  - Prediksi sebelum pilot ("setara", selisih ≤ 1 evaluasi) tidak terlihat. HL ≈ 1,1 siklus, dengan interval 0,74–1,47
    siklus.
- **Prediksi bertanggal H5 (SR-5, 2026-11-01): "tidak terbukti". Hasilnya cocok.**
- **CPU-mati:** fraksi buruk 0,146–0,343 (blok 10 tertinggi, blok 8 0,288), Ready maksimum 4–5. Jauh di bawah kapasitas
  `sut` (R58), dan tanpa DQ7.
- **Deskriptif:**
  - efek perlindungan B1-mati − B1-hidup: HL 0,1659 [0,1581; 0,1768];
  - 23.5.6 B: S4b per blok 0,0004 / 0,0004 / −0,0000, bacaan "campuran"; dilayani-mati ≈ B1-mati, seperti diduga.

### 24.25.5 Yang belum

- ~~Keluaran analisis belum di-*commit*.~~ Selesai 2026-11-03 atas kata pemilik "Ya, commit dan push" (lihat 24.25.7).
- Penulisan BAB 4 dari teks beku 23.6. Deviasi D16–D18 diungkap. Setiap analisis tambahan diberi label eksploratori
  dengan tanggalnya.

### 24.25.6 Pemeriksaan mutu data tambahan (EKSPLORATORI, 2026-11-03)

Pemeriksaan ini dibuat atas pertanyaan pemilik "Apakah hasil data eksperimen sudah bagus dan sesuai?". Semuanya dibaca
dari `results.json`, tanpa uji baru dan tanpa koreksi multiplisitas. Tidak ada yang mengubah putusan 24.25.3.

| Cek | Hasil |
|---|---|
| Kesetiaan beban | k6 mengirim 28.056–28.057 permintaan per *run*; laju puncak terukur 66,8 dari 67,5 req/s; CPU k6 maksimum 0,13 inti dengan *throttle* ≤ 0,007, jadi k6 bukan hambatan |
| Platform | *steal* ≤ 0,002; satu T_CPU (246m) dan satu L\* (36) di semua *run*; periode metrik HPA 15 s; batas *scale-up* tidak pernah tercapai |
| SD S3 terhadap rencana | 0,0221 (n = 19), di bawah SD rencana 0,0238 (batas atas 80%). Asumsi daya untuk b = 19 terpenuhi |
| *Drift* sepanjang ±32 jam (Spearman fraksi buruk vs waktu) | B1-hidup ρ −0,48 (p 0,16), laju-hidup 0,13, CPU-hidup 0,02, CPU-mati −0,19, dilayani-hidup −0,60 (p 0,07); CPU per permintaan pada λ0 ρ −0,23 (p 0,02; median 6,0–6,8 ms per konfigurasi) |
| Urutan di blok H3′ | S3 median 0,041 bila CPU-hidup jalan lebih dulu (n = 11), dan 0,015 bila kedua (n = 8); Mann–Whitney dua sisi p 0,033, tanpa koreksi. Laju-hidup di blok H3 lebih buruk di posisi 1 (ρ −0,82). *Run* hidup sesudah *run* mati sedikit lebih buruk (laju-hidup 0,121 vs 0,108; CPU-hidup 0,153 vs 0,143). Penyebabnya belum diketahui. Urutan diacak, jadi tidak ada bias sistematis yang diharapkan. Ketimpangan 11 : 8 dapat sedikit menaikkan HL; H3′ tetap "tidak dapat disimpulkan" di kedua belahan |
| Komposisi fraksi buruk bila *shedding* hidup | B1-hidup: ditolak 0,348 dan lambat 0,477. Pada SLO 1500 ms, fraksi buruk B1-hidup 0,348, laju-hidup 0,047, dan CPU-hidup 0,063. Ini sesuai R10 (waktu tinggal ≈ K / P ≈ 1,1 s > SLO) dan perlu dijelaskan di BAB 3/5 |

### 24.25.7 Keluaran analisis terbit (2026-11-03)

**Kata pemilik 2026-11-03:** "Ya, commit dan push".

- **Isi:** `experiment-results-topik-a/kampanye-S1/analysis/` berisi `tables.md`, `results.json`, dan `cache/` (101 berkas
  per *run*), total 103 berkas.
  - Keluaran ini adalah hasil `report` pada salinan bermasking (24.25.1 butir 2).
  - `tables.md`, `results.json`, dan semua berkas `cache/` identik *byte* demi *byte* dengan keluaran dari data asli.
- **Pindai sebelum *commit*:** tidak ada temuan untuk:
  - ID akun (lama maupun baru), IP pemilik, dan angka kredit;
  - `arn:aws`, URL ECR, dan *path* lokal laptop.
- **Manifest:** `MANIFEST-published.sha256` dan `masking-changes.json` tetap mencakup data saja. `analysis/` adalah
  turunan yang dapat dibuat ulang dengan perintah di README.
- 24.25.4 dan 24.25.6 ikut di *commit* ini sebagai catatan. 24.25.6 tetap EKSPLORATORI.

### 24.25.8 Cek data di VM dan penghapusan sisa sumber daya (2026-11-03)

**Kata pemilik 2026-11-03:** "Ya hapus, tapi cek terlebih dahulu apakah semua data2 yang penting sudah di laptop saya apa
belum".

- **Target akun:** setiap langkah AWS didahului cek `sts get-caller-identity` = akun baru (`aws.env`), bukan akun lama,
  dan profil bukan `k2`. VM dinyalakan ±5 menit lewat `runner-vm.sh start`; *credit guard* lolos (PAID, ACTIVE, kredit
  di atas lantai). *Host key* VM sama dengan sidik jari 2026-10-31.
- **Cek isi disk VM:** SHA-256 untuk 7.728 berkas di *home* VM, dicocokkan dengan SHA-256 ke-8.548 berkas
  `experiment-results-topik-a-eks/` dan *working tree*.
  - 7.373 berkas data sama *path* dan *hash*. 17 lagi sama *hash* di tempat lain, misalnya log VM di `*/vm-logs/` dan
    salinan VM di `ladder-2026-10-31/analysis/vm/`.
  - Kode (`backend`, `infrastructure`, `scripts`): 203 berkas sama dengan *working tree*, ditambah 8 `__pycache__`.
  - `kampanye-S1-results.tgz` sudah ada di `archive/`.
  - **Diambil hari ini:**
    - `pilot-P1-results.tgz` (88.649.917 *byte*) ke `archive/`. SHA-256 laptop = VM =
      `0a88769c3351cf6a78ed437a52206db74fc4b8903ecdf7026b0d40af8abc9013`.
    - Dari 944 berkasnya, 943 sudah ada di laptop. Satu-satunya yang berbeda, `pilot-P1/eks-platform-version.log`,
      kini tersimpan lewat arsip itu.
  - **Satu berkas berbeda *byte*:** `ladder-2026-10-31/checks/received-ship.json`.
    - Isi JSON-nya identik setelah dinormalisasi. Versi laptop ditulis ulang oleh cek lokal 2026-10-31.
    - Versi asli VM disimpan di `ladder-2026-10-31/analysis/vm/received-ship.json` (SHA-256 `f5718ff1…004a`).
  - Sisanya hanya konfigurasi dan *cache* alat, yang tidak diambil: `.kube/config` dan `.kube/cache` klaster yang sudah
    dihapus, `.aws/cli/cache`, `authorized_keys` (kunci publik `k2-runner`, ada di laptop), dan *dotfile* bawaan Ubuntu.
- ***Image* kampanye:** kedua *image* ECR adalah *build* lokal kind yang sama.
  - Di Docker WSL, ID-nya = *digest* di `images.env`: `59e3d5a9…a606a` untuk shipping dan `3a5fd451…8c10` untuk carrier.
  - Sebelum ECR dihapus, keduanya disimpan dengan `docker save | gzip` ke `experiment-results-topik-a-eks/images/`.
    Indeks di dalam arsip memuat *digest* yang sama, dan `SHA256SUMS` dicatat.
- **Penghapusan (12:38–12:42 UTC):**
  - `runner-vm.sh delete` rc 0: *instance* dihentikan permanen; SG `k2-runner`, *instance profile*, *role policy*, dan
    *role* `k2-runner` dihapus.
  - Volume 20 GiB terhapus bersama *instance* (`DeleteOnTermination` True; sesudahnya `InvalidVolume.NotFound`).
  - `aws ecr delete-repository --force` untuk `k2/shipping-rate-service` dan `k2/carrier-mock-service` rc 0.
  - Log: `kampanye-S1/delete-runner-ecr.log`, `kampanye-S1/runner-start-check.log`, dan inventaris sebelum dan sesudah
    `kampanye-S1/inventaris-{sebelum,sesudah}-hapus-2026-11-03.txt` (semuanya di folder data asli, *gitignored*).
- **Inventaris akhir 12:42:32 UTC:**
  - ap-south-1 tanpa *instance*, volume, *snapshot*, AMI, EIP, NAT, LB, EKS, repositori ECR, atau *stack* CloudFormation;
  - *region* lain tanpa *instance*.
  - Tersisa yang tidak ditagih: *key pair* `k2-runner` dan VPC *default*.
  - Juga tersisa tiga hal di luar *runbook* topik A, yang tidak disentuh: SG `launch-wizard-1`, *role* `kda-role-…`, dan
    *log group* `/aws/lambda/kda` (609 *byte*). Asalnya belum dicek, dan biayanya praktis nol.
- Topik A sesi S1 tidak lagi memakai sumber daya AWS yang ditagih. Tagihan akhir dibaca pemilik di Billing → Credits ±24 jam
  kemudian.

## 24.26 Catatan bertanggal 2026-11-10: koreksi istilah, S-L5, dan persiapan rilis

Tidak ada putusan, angka, atau aturan yang berubah.

- **Koreksi istilah di 24.25.6 (baris "Kesetiaan beban").** Angka 66,8 req/s bukan "laju puncak terukur". Angka itu adalah
  rerata laju pada jendela keluaran k6 t ∈ [120, 540) s, yaitu 28.056 permintaan / 420 s. Jendela itu memuat 10 detik
  kenaikan dari 9 ke 67,5 req/s, sehingga rerata rencananya (10 × 38,25 + 410 × 67,5) / 420 = 66,80 req/s. Laju puncak
  rencana tetap 67,5 req/s. Baris asli tidak diubah; kalimat yang sama di `24-review-redteam-hasil-kampanye-s1.md` §1
  dibaca dengan koreksi ini.
- **S-L5.** Pemilik melaporkan pada 2026-11-10 bahwa pembimbing sudah menyetujui topik dan judul. Persetujuan ini datang
  sesudah data kampanye ada, jadi deviasi D1, D15, dan D17 tetap tercatat apa adanya.
- **Persiapan rilis v2.0.0 (cek di salinan bersih `84455ec7`, 2026-11-10).**
  - `k2_analysis.py report experiment-results-topik-a/kampanye-S1`: `tables.md` identik; di `results.json` dan `cache/`
    hanya baris `_stamp` (waktu ubah berkas mentah) yang berbeda, 404 baris, dan tidak ada baris lain yang berbeda.
  - `scripts/thesis_topik_a_outputs.py` dan `scripts/thesis_topik_a_figures.py` (baru masuk repositori di rilis ini):
    keluarannya identik dengan angka dan lima gambar BAB 4 yang dipakai naskah.
  - Angka 12 digit yang tersisa di data terbit hanya `602401143452` di URL ECR *image* *add-on* EKS. Itu akun registri *image* *add-on* EKS milik AWS untuk ap-south-1 (dokumentasi EKS "View Amazon container image registries for Amazon EKS add-ons", dibaca 2026-11-10), bukan akun
    pemilik, yang sudah diganti `<AWS_ACCOUNT_ID>`.
