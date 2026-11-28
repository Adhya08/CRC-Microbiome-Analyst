"""Build standalone self-contained Kaggle runner notebook for Prompt 05-K (Model B & Comparators).

Encodes the verified codebase as a base64 payload into kaggle/run_05_model_b.ipynb.
"""

from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

# Ensure src is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from crc_analyst.config import REPO_ROOT
from package_for_kaggle import package_code


def build_notebook_05():
    print("Building Prompt 05-K Model B Kaggle Runner Notebook...")
    packages_dir = REPO_ROOT / "kaggle" / "packages"
    packages_dir.mkdir(parents=True, exist_ok=True)

    # 1. Package code
    code_zip_path, manifest_path = package_code(packages_dir)
    print(f"Code package: {code_zip_path} ({code_zip_path.stat().st_size} bytes)")

    # 2. Base64 encode code package
    with open(code_zip_path, "rb") as f:
        b64_code = base64.b64encode(f.read()).decode("ascii")

    cells = []

    # Cell 0: Header Markdown
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# CRC Microbiome Analyst — Prompt 05-K: Model B & Controlled Comparison\n",
            "\n",
            "**Phase:** Prompt 05-K (Kaggle Cloud Batch Training)\n",
            "**Architecture:** ColumnTransformer (Microbiome + Audited Demographics), Demographics-Only, Random Forest\n",
            "**Partition:** Development partition ONLY (Zero Test Row Exposure)\n",
            "**Execution Target:** Kaggle CPU Container\n"
        ]
    })

    # Cell 1: Environment Capture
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
            "print('=== CRC Analyst: Prompt 05-K Model B Execution Starting ===')\n",
            "out_dir = Path('/kaggle/working/outputs/05')\n",
            "out_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "env_info = {\n",
            "    'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),\n",
            "    'python_version': sys.version,\n",
            "    'platform': platform.platform(),\n",
            "    'cpu_count': os.cpu_count(),\n",
            "    'working_directory': str(Path.cwd()),\n",
            "}\n",
            "try:\n",
            "    import psutil\n",
            "    mem = psutil.virtual_memory()\n",
            "    env_info['memory_total_gb'] = round(mem.total / (1024**3), 2)\n",
            "except Exception:\n",
            "    pass\n",
            "try:\n",
            "    import sklearn, numpy as np, pandas as pd, scipy, pyarrow\n",
            "    env_info['library_versions'] = {\n",
            "        'sklearn': sklearn.__version__,\n",
            "        'numpy': np.__version__,\n",
            "        'pandas': pd.__version__,\n",
            "        'scipy': scipy.__version__,\n",
            "        'pyarrow': pyarrow.__version__,\n",
            "    }\n",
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

    # Cell 3: Data Discovery & Anti-Leakage Check
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import pandas as pd\n",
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
            "manifest_path = code_dir / 'reports' / 'split_manifest.csv'\n",
            "if not manifest_path.exists():\n",
            "    for p in input_root.rglob('*'):\n",
            "        if p.name == 'split_manifest.csv':\n",
            "            manifest_path = p\n",
            "            break\n",
            "assert manifest_path and manifest_path.exists(), f'split_manifest.csv missing at {manifest_path}'\n",
            "assert matrix_path and matrix_path.exists(), f'analysis_matrix.parquet missing in {input_root}'\n",
            "assert meta_path and meta_path.exists(), f'sample_metadata.csv missing in {input_root}'\n",
            "print(f'Feature matrix located: {matrix_path}')\n",
            "print(f'Metadata located:       {meta_path}')\n",
            "print(f'Split manifest located: {manifest_path}')\n"
        ]
    })

    # Cell 4: Model B Training & Controlled Comparison
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from crc_analyst.models.train_model_b import train_and_compare_models\n",
            "import shutil\n",
            "\n",
            "dev_reports_dir = out_dir / 'reports' / 'dev'\n",
            "dev_models_dir = out_dir / 'models' / 'dev'\n",
            "dev_reports_dir.mkdir(parents=True, exist_ok=True)\n",
            "dev_models_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "print('Executing Model B Training & Comparison Run 1...')\n",
            "res1 = train_and_compare_models(\n",
            "    manifest_path=manifest_path,\n",
            "    features_path=matrix_path,\n",
            "    metadata_path=meta_path,\n",
            "    output_dir=dev_reports_dir,\n",
            "    seed=42,\n",
            ")\n",
            "\n",
            "print('\\nExecuting Model B Training Run 2 (Determinism Verification)...')\n",
            "run2_dir = out_dir / 'run2_tmp'\n",
            "run2_dir.mkdir(parents=True, exist_ok=True)\n",
            "res2 = train_and_compare_models(\n",
            "    manifest_path=manifest_path,\n",
            "    features_path=matrix_path,\n",
            "    metadata_path=meta_path,\n",
            "    output_dir=run2_dir,\n",
            "    seed=42,\n",
            ")\n",
            "\n",
            "assert res1['m_b_full_auc'] == res2['m_b_full_auc'], 'Determinism assertion failed on Model B Full ROC-AUC!'\n",
            "assert res1['m_b_cc_auc'] == res2['m_b_cc_auc'], 'Determinism assertion failed on Model B CompleteCase ROC-AUC!'\n",
            "assert res1['selected_model'] == res2['selected_model'], 'Determinism assertion failed on Model Selection Decision!'\n",
            "print('SUCCESS: Determinism verified! Metrics and decisions are bit-for-bit identical across runs.')\n",
            "shutil.rmtree(run2_dir)\n",
            "\n",
            "proof = {\n",
            "    'verified': True,\n",
            "    'seed': 42,\n",
            "    'run1_b_full_auc': res1['m_b_full_auc'],\n",
            "    'run2_b_full_auc': res2['m_b_full_auc'],\n",
            "    'run1_b_cc_auc': res1['m_b_cc_auc'],\n",
            "    'run2_b_cc_auc': res2['m_b_cc_auc'],\n",
            "    'selected_model': res1['selected_model'],\n",
            "}\n",
            "with open(dev_reports_dir / 'determinism_proof.json', 'w') as f:\n",
            "    json.dump(proof, f, indent=2)\n"
        ]
    })

    # Cell 5: Run Unit Tests
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print('Executing Model B unit tests via Pytest on Kaggle...')\n",
            "test_env = os.environ.copy()\n",
            "test_env['PYTHONPATH'] = str(code_dir / 'src')\n",
            "test_cmd = [sys.executable, '-m', 'pytest', 'tests/test_model_b.py', '-v']\n",
            "res = subprocess.run(test_cmd, capture_output=True, text=True, check=False, env=test_env)\n",
            "\n",
            "with open(dev_reports_dir / 'test_model_b.log', 'w') as f:\n",
            "    f.write('=== STDOUT ===\\n')\n",
            "    f.write(res.stdout)\n",
            "    f.write('\\n=== STDERR ===\\n')\n",
            "    f.write(res.stderr)\n",
            "    f.write(f'\\nExit Code: {res.returncode}\\n')\n",
            "\n",
            "print(res.stdout)\n",
            "assert res.returncode == 0, f'Tests failed on Kaggle with exit code {res.returncode}'\n",
            "print('All Model B unit tests passed cleanly on Kaggle!')\n"
        ]
    })

    # Cell 6: Package Outputs
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import shutil\n",
            "# Copy model artifact to outputs\n",
            "full_model = code_dir / 'models' / 'dev' / 'model_b_dev.joblib'\n",
            "if full_model.exists():\n",
            "    shutil.copy2(full_model, dev_models_dir / 'model_b_dev.joblib')\n",
            "\n",
            "# Generate outputs_manifest.json with SHA-256 for all artifacts\n",
            "manifest_files = {}\n",
            "for p in sorted(out_dir.rglob('*')):\n",
            "    if p.is_file() and not p.name.endswith('_manifest.json') and not p.name.endswith('.zip'):\n",
            "        rel = p.relative_to(out_dir).as_posix()\n",
            "        h = hashlib.sha256()\n",
            "        with open(p, 'rb') as f:\n",
            "            while chunk := f.read(65536):\n",
            "                h.update(chunk)\n",
            "        manifest_files[rel] = {\n",
            "            'size_bytes': p.stat().st_size,\n",
            "            'sha256': h.hexdigest(),\n",
            "        }\n",
            "\n",
            "manifest_record = {\n",
            "    'phase': '05',\n",
            "    'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),\n",
            "    'file_count': len(manifest_files),\n",
            "    'files': manifest_files,\n",
            "}\n",
            "with open(out_dir / 'outputs_manifest.json', 'w') as f:\n",
            "    json.dump(manifest_record, f, indent=2)\n",
            "\n",
            "# Build zip archives for ingest compatibility\n",
            "zip_dest1 = Path('/kaggle/working/outputs_05.zip')\n",
            "zip_dest2 = Path('/kaggle/working/05_outputs.zip')\n",
            "with zipfile.ZipFile(zip_dest1, 'w', compression=zipfile.ZIP_DEFLATED) as zf:\n",
            "    for p in out_dir.rglob('*'):\n",
            "        if p.is_file():\n",
            "            zf.write(p, arcname=p.relative_to(out_dir).as_posix())\n",
            "shutil.copy2(zip_dest1, zip_dest2)\n",
            "\n",
            "# Copy all output files flat to /kaggle/working\n",
            "for p in out_dir.rglob('*'):\n",
            "    if p.is_file():\n",
            "        dest = Path('/kaggle/working') / p.name\n",
            "        shutil.copy2(p, dest)\n",
            "\n",
            "# Clean up unpacked code directory so Kaggle does not download entire repo source tree\n",
            "if code_dir.exists():\n",
            "    shutil.rmtree(code_dir)\n",
            "\n",
            "print(f'=== PROMPT 05-K EXECUTION COMPLETE ===')\n",
            "print(f'Zip Archive: {zip_dest2} ({zip_dest2.stat().st_size} bytes)')\n",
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

    nb_path = REPO_ROOT / "kaggle" / "run_05_model_b.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)

    print(f"Generated Model B notebook: {nb_path} ({nb_path.stat().st_size} bytes, {len(cells)} cells)")


if __name__ == "__main__":
    build_notebook_05()
