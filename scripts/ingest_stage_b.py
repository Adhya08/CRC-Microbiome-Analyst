import hashlib
import json
import shutil
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
run_dir = repo_root / "reports" / "kaggle_runs" / "06B" / "outputs" / "06B"
manifest_path = run_dir / "outputs_manifest.json"

with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)["outputs"]

print("=== Verifying SHA-256 Hashes of Stage B Kaggle Outputs ===")
all_ok = True
for rel_path, meta in manifest.items():
    src_file = run_dir / rel_path
    assert src_file.exists(), f"Missing file: {src_file}"
    content = src_file.read_bytes()
    h = hashlib.sha256(content).hexdigest()
    if h != meta["sha256"]:
        print(f"FAIL: {rel_path} expected {meta['sha256']} got {h}")
        all_ok = False
    else:
        print(f"OK [Verified]: {rel_path} ({meta['size_bytes']} bytes, SHA-256: {h[:12]}...)")

    dest_file = repo_root / rel_path
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_file, dest_file)

if all_ok:
    print("\nALL STAGE B OUTPUTS CRYPTOGRAPHICALLY VERIFIED AND LANDED!")
