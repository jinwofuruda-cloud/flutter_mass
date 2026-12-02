# flutter-so-builder

Build `libapp.so` untuk banyak versi Flutter SDK secara paralel via GitHub Actions,
lalu unduh hasilnya lewat script Python.

## Struktur

- `.github/workflows/build-libapp.yml` — workflow matrix build
- `scripts/run_build.py` — trigger + polling + download artifact
- `config/versions.json` — daftar versi Flutter default
- `app/` — project Flutter target (bisa diganti checkout repo lain)

## Setup

1. Buat PAT GitHub dengan scope `repo` + `workflow`, simpan sebagai `GH_TOKEN`.
2. Install dependency Python:

   ```bash
   pip install -r scripts/requirements.txt
