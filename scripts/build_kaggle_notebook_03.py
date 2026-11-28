"""Generator script for Kaggle Prompt 03-K Execution Notebook.

Produces kaggle/run_03_splits.ipynb, embedding the self-contained execution pipeline
for participant-aware split generation, determinism verification, near-duplicate scanning,
and pytest test verification on Kaggle CPU.
"""

import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from crc_analyst.config import REPO_ROOT

def build_notebook():
    code_zip_path = REPO_ROOT / "kaggle" / "packages" / "crc_analyst_code.zip"
    if not code_zip_path.exists():
        raise FileNotFoundError("crc_analyst_code.zip not found. Run package_for_kaggle.py --mode code first.")
        
    with open(code_zip_path, "rb") as f:
        b64_code = base64.b64encode(f.read()).decode("utf-8")

    cells = []

    # Cell 0: Header
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# CRC Analyst — Prompt 03-K: Participant/Cohort-Aware Splits\n",
            "\n",
            "This notebook executes the authoritative split generation, near-duplicate scan, and evaluation protocol validation on Kaggle.\n",
            "- **Phase:** Prompt 03-K\n",
            "- **No Model Fitting:** Zero models are trained in this phase.\n",
            "- **Anti-Leakage Safeguard:** Test partition (20%) is locked via software lock and physical packaging.\n",
            "- **Determinism:** Splits are generated twice and proven to have identical SHA-256 hashes.\n"
        ]
    })

    # Cell 1: Environment Telemetry
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import os\n",
            "import sys\n",
            "import json\n",
            "import platform\n",
            "import subprocess\n",
            "import hashlib\n",
            "import datetime\n",
            "from pathlib import Path\n",
            "\n",
            "print('=== CRC Analyst: Prompt 03-K Execution Starting ===')\n",
            "out_dir = Path('/kaggle/working/outputs/03')\n",
            "out_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "env_info = {\n",
            "    'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),\n",
            "    'python_version': sys.version,\n",
            "    'platform': platform.platform(),\n",
            "    'system': platform.system(),\n",
            "    'cpu_count': os.cpu_count(),\n",
            "    'working_directory': str(Path.cwd()),\n",
            "}\n",
            "try:\n",
            "    import psutil\n",
            "    mem = psutil.virtual_memory()\n",
            "    env_info['memory_total_gb'] = round(mem.total / (1024**3), 2)\n",
            "    env_info['memory_available_gb'] = round(mem.available / (1024**3), 2)\n",
            "except Exception:\n",
            "    pass\n",
            "\n",
            "with open(out_dir / 'kaggle_env.json', 'w') as f:\n",
            "    json.dump(env_info, f, indent=2)\n",
            "print(f\"Captured environment: Python {sys.version.split()[0]} on {env_info['platform']}\")\n"
        ]
    })

    # Cell 2: Code Extraction
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import base64\n",
            "import zipfile\n",
            "\n",
            "print('Extracting verified CRC Analyst codebase...')\n",
            f"B64_CODE = '{b64_code}'\n",
            "code_zip_bytes = base64.b64decode(B64_CODE)\n",
            "code_dir = Path('/kaggle/working/code')\n",
            "code_dir.mkdir(parents=True, exist_ok=True)\n",
            "temp_zip = Path('/kaggle/working/code_temp.zip')\n",
            "with open(temp_zip, 'wb') as f:\n",
            "    f.write(code_zip_bytes)\n",
            "with zipfile.ZipFile(temp_zip, 'r') as zf:\n",
            "    zf.extractall(code_dir)\n",
            "temp_zip.unlink()\n",
            "\n",
            "sys.path.insert(0, str(code_dir / 'src'))\n",
            "os.chdir(str(code_dir))\n",
            "print(f\"Code unpacked into {code_dir} and sys.path updated.\")\n"
        ]
    })

    # Cell 3: Data Discovery
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print('Locating input dataset...')\n",
            "input_root = Path('/kaggle/input')\n",
            "meta_path = None\n",
            "matrix_path = None\n",
            "\n",
            "for p in input_root.rglob('*'):\n",
            "    if p.name == 'sample_metadata.csv':\n",
            "        meta_path = p\n",
            "    elif p.name in ('analysis_matrix.parquet', 'features_relative_abundance.parquet'):\n",
            "        matrix_path = p\n",
            "\n",
            "assert meta_path and meta_path.exists(), f'sample_metadata.csv missing in {input_root}'\n",
            "assert matrix_path and matrix_path.exists(), f'analysis_matrix.parquet missing in {input_root}'\n",
            "print(f'Metadata located: {meta_path}')\n",
            "print(f'Feature matrix located: {matrix_path}')\n"
        ]
    })

    # Cell 4: Near-duplicate Scan
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from crc_analyst.splits.near_duplicates import scan_near_duplicate_profiles\n",
            "\n",
            "print('Executing near-duplicate abundance profile scan (threshold >= 0.999)...')\n",
            "near_dup_csv = out_dir / 'near_duplicate_profiles.csv'\n",
            "dups = scan_near_duplicate_profiles(\n",
            "    features_parquet_path=matrix_path,\n",
            "    metadata_csv_path=meta_path,\n",
            "    output_csv_path=near_dup_csv,\n",
            "    similarity_threshold=0.999,\n",
            ")\n",
            "print(f'Scan completed: {len(dups)} candidate pairs flagged.')\n"
        ]
    })

    # Cell 5: Split Generation & Determinism Check
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from crc_analyst.splits.generator import generate_split_manifest\n",
            "\n",
            "print('Generating Split Manifest — Run 1...')\n",
            "manifest_1 = out_dir / 'split_manifest.csv'\n",
            "diag_1 = out_dir / 'split_diagnostics.csv'\n",
            "res1 = generate_split_manifest(\n",
            "    metadata_path=meta_path,\n",
            "    output_manifest_path=manifest_1,\n",
            "    output_diagnostics_path=diag_1,\n",
            "    test_fraction=0.20,\n",
            "    n_cv_folds=5,\n",
            "    seed=42,\n",
            ")\n",
            "print(f'Run 1 Manifest SHA-256: {res1[\"manifest_sha256\"]}')\n",
            "print(f'Total: {res1[\"n_total\"]}, Dev: {res1[\"n_development\"]}, Test: {res1[\"n_test\"]}')\n",
            "\n",
            "print('Generating Split Manifest — Run 2 (Determinism Verification)...')\n",
            "manifest_2 = out_dir / 'split_manifest_run2.csv'\n",
            "res2 = generate_split_manifest(\n",
            "    metadata_path=meta_path,\n",
            "    output_manifest_path=manifest_2,\n",
            "    test_fraction=0.20,\n",
            "    n_cv_folds=5,\n",
            "    seed=42,\n",
            ")\n",
            "print(f'Run 2 Manifest SHA-256: {res2[\"manifest_sha256\"]}')\n",
            "\n",
            "assert res1['manifest_sha256'] == res2['manifest_sha256'], 'Determinism check failed!'\n",
            "print('SUCCESS: Determinism verified! Both manifests are identical.')\n",
            "manifest_2.unlink()\n",
            "\n",
            "proof = {\n",
            "    'verified': True,\n",
            "    'seed': 42,\n",
            "    'n_total': res1['n_total'],\n",
            "    'n_development': res1['n_development'],\n",
            "    'n_test': res1['n_test'],\n",
            "    'manifest_sha256': res1['manifest_sha256'],\n",
            "}\n",
            "with open(out_dir / 'determinism_proof.json', 'w') as f:\n",
            "    json.dump(proof, f, indent=2)\n"
        ]
    })

    # Cell 6: Run Pytest
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print('Running pytest unit tests inside Kaggle environment...')\n",
            "fake_data_dir = code_dir / 'data' / 'processed'\n",
            "fake_data_dir.mkdir(parents=True, exist_ok=True)\n",
            "if not (fake_data_dir / 'sample_metadata.csv').exists():\n",
            "    try:\n",
            "        os.symlink(meta_path, fake_data_dir / 'sample_metadata.csv')\n",
            "    except Exception:\n",
            "        shutil.copy2(meta_path, fake_data_dir / 'sample_metadata.csv')\n",
            "if not (fake_data_dir / 'analysis_matrix.parquet').exists():\n",
            "    try:\n",
            "        os.symlink(matrix_path, fake_data_dir / 'analysis_matrix.parquet')\n",
            "    except Exception:\n",
            "        shutil.copy2(matrix_path, fake_data_dir / 'analysis_matrix.parquet')\n",
            "\n",
            "test_env = os.environ.copy()\n",
            "test_env['PYTHONPATH'] = str(code_dir / 'src')\n",
            "test_cmd = [sys.executable, '-m', 'pytest', 'tests/test_splits.py', '-v']\n",
            "res = subprocess.run(test_cmd, capture_output=True, text=True, check=False, env=test_env)\n",
            "\n",
            "with open(out_dir / 'test_splits.log', 'w') as f:\n",
            "    f.write('=== STDOUT ===\\n')\n",
            "    f.write(res.stdout)\n",
            "    f.write('\\n=== STDERR ===\\n')\n",
            "    f.write(res.stderr)\n",
            "    f.write(f'\\nExit Code: {res.returncode}\\n')\n",
            "\n",
            "print(res.stdout)\n",
            "assert res.returncode == 0, f'Tests failed on Kaggle with exit code {res.returncode}'\n",
            "print('All 7 split unit tests passed cleanly on Kaggle!')\n"
        ]
    })

    # Cell 7: Stage Reports & Package Outputs
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import shutil\n",
            "\n",
            "print('Staging configuration and reports...')\n",
            "for name in ['evaluation.yaml']:\n",
            "    src = code_dir / 'configs' / name\n",
            "    if src.exists():\n",
            "        shutil.copy2(src, out_dir / name)\n",
            "\n",
            "for name in ['evaluation_protocol.md', 'preprocessing_design.md', 'test_lock.json']:\n",
            "    src = code_dir / 'reports' / name\n",
            "    if src.exists():\n",
            "        shutil.copy2(src, out_dir / name)\n",
            "\n",
            "# Compute SHA-256 for all outputs and write outputs_manifest.json\n",
            "manifest_files = {}\n",
            "for p in sorted(out_dir.glob('*')):\n",
            "    if p.is_file() and not p.name.endswith('_manifest.json') and not p.name.endswith('.zip'):\n",
            "        h = hashlib.sha256()\n",
            "        with open(p, 'rb') as f:\n",
            "            while chunk := f.read(65536):\n",
            "                h.update(chunk)\n",
            "        manifest_files[p.name] = {\n",
            "            'size_bytes': p.stat().st_size,\n",
            "            'sha256': h.hexdigest(),\n",
            "        }\n",
            "\n",
            "manifest_record = {\n",
            "    'phase': '03',\n",
            "    'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),\n",
            "    'file_count': len(manifest_files),\n",
            "    'files': manifest_files,\n",
            "}\n",
            "with open(out_dir / 'outputs_manifest.json', 'w') as f:\n",
            "    json.dump(manifest_record, f, indent=2)\n",
            "\n",
            "# Create zip archive for ingest\n",
            "zip_dest = Path('/kaggle/working/outputs_03.zip')\n",
            "with zipfile.ZipFile(zip_dest, 'w', compression=zipfile.ZIP_DEFLATED) as zf:\n",
            "    for p in out_dir.glob('*'):\n",
            "        if p.is_file():\n",
            "            zf.write(p, arcname=p.name)\n",
            "\n",
            "# Also copy all files directly to /kaggle/working/ for direct Kaggle UI download\n",
            "for p in out_dir.glob('*'):\n",
            "    if p.is_file():\n",
            "        shutil.copy2(p, Path('/kaggle/working') / p.name)\n",
            "\n",
            "print(f'=== PROMPT 03-K EXECUTION COMPLETE ===')\n",
            "print(f'Zip Archive: {zip_dest} ({zip_dest.stat().st_size} bytes)')\n",
            "print(f'Files packaged: {len(manifest_files)}')\n"
        ]
    })

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    nb_path = REPO_ROOT / "kaggle" / "run_03_splits.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)

    print(f"Generated notebook: {nb_path} ({nb_path.stat().st_size} bytes, {len(cells)} cells)")

if __name__ == "__main__":
    build_notebook()
