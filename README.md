```markdown
# Flutter Cloud Builder (GitHub Actions)

Proyek ini adalah "pabrik" untuk membangun file **Flutter APK** atau **libapp.so** secara otomatis menggunakan server GitHub Actions, langsung dari terminal HP (Termux). 

Anda tidak perlu menginstal Flutter SDK, Android SDK, atau Gradle di HP Anda. Semua proses berat dilakukan di *cloud*.

## 🚀 Fitur Utama
- **Multi-Versi (Matrix)**: Build beberapa versi Flutter sekaligus secara paralel.
- **Build APK Utuh**: Menghasilkan file `.apk` yang siap diinstal.
- **Ekstraksi `.so` (Opsional)**: Dapat diubah untuk hanya mengambil `libapp.so` untuk kebutuhan *reverse engineering*.
- **Orkestrasi Python**: Script otomatis untuk memicu build, memantau status, dan mengunduh hasilnya.
- **Smart Cache**: Mempercepat proses build berikutnya dengan menyimpan cache Flutter SDK dan Pub.

## 📁 Struktur Folder
```text
flutter_mass/
├── .github/workflows/
│   └── build-libapp.yml    # Workflow utama GitHub Actions
├── config/
│   └── versions.json       # Daftar versi Flutter default (opsional)
├── scripts/
│   ├── requirements.txt    # Dependensi Python (requests)
│   └── run_build.py        # Script orkestrasi (trigger, monitor, download)
└── README.md
```

⚙️ Persiapan Awal (Wajib)

1. Personal Access Token (PAT)

Anda membutuhkan token GitHub untuk mengizinkan Actions mengunduh source code dan memicu workflow:

1. Buka Settings > Developer Settings > Personal access tokens (classic) di GitHub.
2. Generate token baru, centang scope repo dan workflow.
3. Simpan token (format ghp_...).

2. Set Secret di Repo Tooling

Buka repo flutter_mass Anda di GitHub:

1. Pergi ke Settings > Secrets and variables > Actions.
2. Klik New repository secret.
3. Name: GH_PAT
4. Secret: Paste token ghp_... Anda.

3. Konfigurasi Source Code Target

Buka .github/workflows/build-libapp.yml dan pastikan bagian Checkout Flutter project mengarah ke repo aplikasi Flutter yang ingin di-build:

```yaml
      - name: Checkout Flutter project
        uses: actions/checkout@v4
        with:
          repository: username/repo-flutter-target  # <--- Ganti ini
          token: ${{ secrets.GH_PAT }}
          ref: ${{ inputs.ref }}
          path: app
```

🛠️ Cara Penggunaan

1. Install Dependensi Python

Jalankan di Termux:

```bash
pip install -r scripts/requirements.txt
export GH_TOKEN=ghp_xxx  # Masukkan token Anda
```

2. Jalankan Build (Multi-Versi)

Jalankan script dengan menentukan versi Flutter yang diinginkan (pisahkan dengan koma). Pastikan versi yang Anda masukkan benar-benar ada di Flutter Release Archive.

```bash
python scripts/run_build.py \
  --repo jinwofuruda-cloud/flutter_mass \
  --versions 3.19.6,3.22.3,3.24.5 \
  --out so_out
```

3. Mengunduh Hasil Build

Jika koneksi Termux terputus atau Anda ingin cara yang lebih cepat, unduh langsung lewat browser:

1. Buka tab Actions di repo GitHub Anda.
2. Klik workflow run yang paling atas (yang memiliki centang hijau).
3. Scroll ke bawah ke bagian Artifacts.
4. Klik apk-release-<versi> untuk mengunduh file .zip, lalu ekstrak di HP Anda.

---

💡 Tips & Catatan Penting

· Versi Tidak Ditemukan: Jika muncul error Unable to determine Flutter version, artinya nomor versi yang Anda masukkan salah atau belum dirilis (contoh: 3.22.5 tidak ada, gunakan 3.22.3).
· Repo Lama vs Modern: Pastikan kode Flutter target kompatibel dengan versi SDK yang Anda minta. Membangun aplikasi modern dengan Flutter 3.10.0 akan gagal.
· Mengambil libapp.so (Untuk Reverse Engineering): Jika Anda tidak butuh APK utuh, ubah bagian Upload di workflow YAML untuk mengekstrak dan mengunggah libapp.so saja.
· Skip Trigger: Jika build di GitHub sudah selesai dan Anda hanya ingin mengunduhnya lewat Termux, gunakan flag --skip-trigger:
  ```bash
  python scripts/run_build.py --repo jinwofuruda-cloud/flutter_mass --skip-trigger --out so_out
  ```