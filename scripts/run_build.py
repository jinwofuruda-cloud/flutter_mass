#!/usr/bin/env python3
"""
Trigger workflow build libapp.so, polling sampai selesai, lalu download
semua artifact ke folder lokal.

Pemakaian:
    export GH_TOKEN=ghp_xxx
    python scripts/run_build.py --repo user/flutter-so-builder \
        --versions 3.19.6,3.22.5,3.24.5 --out so_out

Kalau --versions kosong, workflow akan memakai config/versions.json.
"""

import argparse
import io
import os
import sys
import time
import zipfile

import requests

API = "https://api.github.com"


def headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def trigger(repo: str, wf: str, ref: str, versions: str, token: str) -> None:
    url = f"{API}/repos/{repo}/actions/workflows/{wf}/dispatches"
    payload = {"ref": ref, "inputs": {"versions": versions, "ref": ref}}
    r = requests.post(url, headers=headers(token), json=payload, timeout=30)
    if r.status_code == 204:
        print("[+] workflow triggered")
        return
    # kalau input ref tidak ada di workflow, coba tanpa input
    payload = {"ref": ref, "inputs": {"versions": versions}}
    r = requests.post(url, headers=headers(token), json=payload, timeout=30)
    if r.status_code == 204:
        print("[+] workflow triggered")
    else:
        sys.exit(f"[!] gagal trigger: {r.status_code} {r.text}")


def find_run(repo: str, wf: str, token: str, after_ts: float) -> int:
    url = f"{API}/repos/{repo}/actions/workflows/{wf}/runs?per_page=5"
    # Ditingkatkan menjadi 60 kali (3 menit) agar tidak mudah menyerah
    for _ in range(60):
        time.sleep(3)
        runs = requests.get(url, headers=headers(token), timeout=30).json()
        for run in runs.get("workflow_runs", []):
            created = time.mktime(time.strptime(run["created_at"], "%Y-%m-%dT%H:%M:%SZ"))
            if created >= after_ts - 5:
                return run["id"]
    sys.exit("[!] run tidak ditemukan")


def wait_run(repo: str, run_id: int, token: str) -> None:
    url = f"{API}/repos/{repo}/actions/runs/{run_id}"
    while True:
        st = requests.get(url, headers=headers(token), timeout=30).json()
        print(f"    status={st['status']} conclusion={st['conclusion']}")
        if st["status"] == "completed":
            if st["conclusion"] != "success":
                sys.exit(f"[!] build gagal: {st['conclusion']}")
            return
        time.sleep(10)


def download_artifacts(repo: str, run_id: int, token: str, out_dir: str) -> None:
    url = f"{API}/repos/{repo}/actions/runs/{run_id}/artifacts"
    arts = requests.get(url, headers=headers(token), timeout=30).json().get("artifacts", [])
    if not arts:
        sys.exit("[!] tidak ada artifact")
    os.makedirs(out_dir, exist_ok=True)
    for a in arts:
        name = a["name"]
        print(f"[+] download {name}")
        r = requests.get(a["archive_download_url"], headers=headers(token),
                         allow_redirects=True, timeout=120)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
            zf.extractall(os.path.join(out_dir, name))
    print(f"[✓] selesai -> {out_dir}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="user/repo")
    ap.add_argument("--workflow", default="build-libapp.yml")
    ap.add_argument("--ref", default="main")
    ap.add_argument("--versions", default="", help="pisah koma; kosong = pakai config/versions.json")
    ap.add_argument("--out", default="so_out")
    ap.add_argument("--token-env", default="GH_TOKEN")
    ap.add_argument("--skip-trigger", action="store_true", help="Langsung download run terakhir yang sukses tanpa trigger baru")
    args = ap.parse_args()

    token = os.environ.get(args.token_env)
    if not token:
        sys.exit(f"[!] env {args.token_env} belum di-set")

    if args.skip_trigger:
        # Cari run terakhir yang sukses
        url = f"{API}/repos/{args.repo}/actions/workflows/{args.workflow}/runs?status=success&per_page=1"
        runs = requests.get(url, headers=headers(token), timeout=30).json().get("workflow_runs", [])
        if not runs:
            sys.exit("[!] Belum ada build yang sukses.")
        run_id = runs[0]["id"]
        print(f"[+] Mengunduh artifact dari Run ID: {run_id} (Skip Trigger)")
    else:
        start = time.time()
        trigger(args.repo, args.workflow, args.ref, args.versions, token)
        run_id = find_run(args.repo, args.workflow, token, start)
        print(f"[+] run_id={run_id}")
        wait_run(args.repo, run_id, token)

    download_artifacts(args.repo, run_id, token, args.out)


if __name__ == "__main__":
    main()