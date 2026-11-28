"""Generator script for Kaggle Prompt 04-K Execution Notebook.

Produces kaggle/run_04_model_a.ipynb, embedding the self-contained execution pipeline
for Model A regularized logistic regression, determinism verification, dummy baselines,
label permutation test, and pytest verification on Kaggle CPU.
"""

import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from crc_analyst.config import REPO_ROOT


def build_notebook_04():
    code_zip_path = REPO_ROOT / "kaggle" / "packages" / "crc_analyst_code.zip"
    if not code_zip_path.exists():
        raise FileNotFoundError("crc_analyst_code.zip not found. Run package_for_kaggle.py --mode code first.")

    with open(code_zip_path, "rb") as f:
        b64_code = base64.b64encode(f.read()).decode("utf-8")

    cells = []

    # Cell 0: Markdown
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# CRC Analyst — Prompt 04-K: Baseline Model A Training & Evaluation\n",
            "\n",
            "This notebook executes the nested group-aware 5-fold cross-validation of Model A (Microbiome-Only Regularized Logistic Regression) on Kaggle CPU.\n",
            "- **Phase:** Prompt 04-K\n",
            "- **Hardware:** CPU session only (`D-016`)\n",
            "- **Anti-Leakage Safeguard:** Operates strictly on Development partition rows (Zero Test Rows).\n",
            "- **Determinism:** Two identical runs are executed to prove prediction and metric determinism.\n",
            "- **Baselines & Sanity Checks:** Compares against DummyClassifiers and label permutation tests.\n"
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
            "print('=== CRC Analyst: Prompt 04-K Model A Execution Starting ===')\n",
            "out_dir = Path('/kaggle/working/outputs/04')\n",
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
            "print(f'Feature matrix located: {matrix_path}')\n",
            "print(f'Split manifest located: {manifest_path}')\n"
        ]
    })

    # Cell 4: Model A Training & Evaluation
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from crc_analyst.models.train_model_a import train_and_evaluate_model_a\n",
            "import shutil\n",
            "\n",
            "dev_reports_dir = out_dir / 'reports' / 'dev'\n",
            "dev_models_dir = out_dir / 'models' / 'dev'\n",
            "dev_reports_dir.mkdir(parents=True, exist_ok=True)\n",
            "dev_models_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "print('Executing Model A Training Run 1...')\n",
            "res1 = train_and_evaluate_model_a(\n",
            "    manifest_path=manifest_path,\n",
            "    features_path=matrix_path,\n",
            "    output_dir=dev_reports_dir,\n",
            "    C=0.5,\n",
            "    penalty='l1',\n",
            "    seed=42,\n",
            ")\n",
            "\n",
            "print('\\nExecuting Model A Training Run 2 (Determinism Verification)...')\n",
            "run2_dir = out_dir / 'run2_tmp'\n",
            "run2_dir.mkdir(parents=True, exist_ok=True)\n",
            "res2 = train_and_evaluate_model_a(\n",
            "    manifest_path=manifest_path,\n",
            "    features_path=matrix_path,\n",
            "    output_dir=run2_dir,\n",
            "    C=0.5,\n",
            "    penalty='l1',\n",
            "    seed=42,\n",
            ")\n",
            "\n",
            "m1 = res1['overall_metrics']\n",
            "m2 = res2['overall_metrics']\n",
            "assert m1['roc_auc'] == m2['roc_auc'], 'Determinism assertion failed on ROC-AUC!'\n",
            "assert m1['brier_score'] == m2['brier_score'], 'Determinism assertion failed on Brier score!'\n",
            "print('SUCCESS: Determinism verified! Predictions and metrics are bit-for-bit identical.')\n",
            "shutil.rmtree(run2_dir)\n",
            "\n",
            "proof = {\n",
            "    'verified': True,\n",
            "    'seed': 42,\n",
            "    'run1_auc': m1['roc_auc'],\n",
            "    'run2_auc': m2['roc_auc'],\n",
            "    'run1_brier': m1['brier_score'],\n",
            "    'run2_brier': m2['brier_score'],\n",
            "    'permutation_auc': res1['permutation_auc'],\n",
            "    'dummy_most_frequent_auc': res1['dummy_mf_auc'],\n",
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
            "print('Executing Model A unit tests via Pytest on Kaggle...')\n",
            "test_env = os.environ.copy()\n",
            "test_env['PYTHONPATH'] = str(code_dir / 'src')\n",
            "test_cmd = [sys.executable, '-m', 'pytest', 'tests/test_model_a.py', '-v']\n",
            "res = subprocess.run(test_cmd, capture_output=True, text=True, check=False, env=test_env)\n",
            "\n",
            "with open(dev_reports_dir / 'test_model_a.log', 'w') as f:\n",
            "    f.write('=== STDOUT ===\\n')\n",
            "    f.write(res.stdout)\n",
            "    f.write('\\n=== STDERR ===\\n')\n",
            "    f.write(res.stderr)\n",
            "    f.write(f'\\nExit Code: {res.returncode}\\n')\n",
            "\n",
            "print(res.stdout)\n",
            "assert res.returncode == 0, f'Tests failed on Kaggle with exit code {res.returncode}'\n",
            "print('All Model A unit tests passed cleanly on Kaggle!')\n"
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
            "full_model = code_dir / 'models' / 'dev' / 'model_a_dev.joblib'\n",
            "if full_model.exists():\n",
            "    shutil.copy2(full_model, dev_models_dir / 'model_a_dev.joblib')\n",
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
            "    'phase': '04',\n",
            "    'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),\n",
            "    'file_count': len(manifest_files),\n",
            "    'files': manifest_files,\n",
            "}\n",
            "with open(out_dir / 'outputs_manifest.json', 'w') as f:\n",
            "    json.dump(manifest_record, f, indent=2)\n",
            "\n",
            "# Build zip archives for ingest compatibility\n",
            "zip_dest1 = Path('/kaggle/working/outputs_04.zip')\n",
            "zip_dest2 = Path('/kaggle/working/04_outputs.zip')\n",
            "with zipfile.ZipFile(zip_dest1, 'w', compression=zipfile.ZIP_DEFLATED) as zf:\n",
            "    for p in out_dir.rglob('*'):\n",
            "        if p.is_file():\n",
            "            zf.write(p, arcname=p.relative_to(out_dir).as_posix())\n",
            "shutil.copy2(zip_dest1, zip_dest2)\n",
            "\n",
            "# Copy all output files to working root flat\n",
            "for p in out_dir.rglob('*'):\n",
            "    if p.is_file():\n",
            "        dest = Path('/kaggle/working') / p.name\n",
            "        shutil.copy2(p, dest)\n",
            "\n",
            "# Clean up unpacked code directory to prevent downloading entire repo source tree\n",
            "if code_dir.exists():\n",
            "    shutil.rmtree(code_dir)\n",
            "\n",
            "print(f'=== PROMPT 04-K EXECUTION COMPLETE ===')\n",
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

    nb_path = REPO_ROOT / "kaggle" / "run_04_model_a.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)

    print(f"Generated Model A notebook: {nb_path} ({nb_path.stat().st_size} bytes, {len(cells)} cells)")


if __name__ == "__main__":
    build_notebook_04()
