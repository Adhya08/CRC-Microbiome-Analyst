"""Build standalone Kaggle runner notebook for Prompt 06-K Stage B (Final Test Evaluation).

Encodes code and locked model artifacts into kaggle/run_06b_final_eval.ipynb, keeping
kernel size under the Kaggle API 1 MB limit by reading data from attached Kaggle dataset.
"""

from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

# Ensure src and scripts are in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from crc_analyst.config import REPO_ROOT
from package_for_kaggle import package_artifacts, package_code


def build_notebook_06b():
    print("Building Prompt 06-K Stage B Kaggle Runner Notebook (< 1 MB)...")
    packages_dir = REPO_ROOT / "kaggle" / "packages"
    packages_dir.mkdir(parents=True, exist_ok=True)

    # 1. Package code (includes eval_final_test, split_manifest.csv, test_lock.json)
    code_zip_path, _ = package_code(packages_dir)
    print(f"Code package: {code_zip_path} ({code_zip_path.stat().st_size} bytes)")
    with open(code_zip_path, "rb") as f:
        b64_code = base64.b64encode(f.read()).decode("ascii")

    # 2. Package artifacts (model + lock)
    artifacts_files = [
        str(REPO_ROOT / "models" / "dev" / "final_model_pipeline.joblib"),
        str(REPO_ROOT / "configs" / "final_model_lock.yaml"),
    ]
    artifacts_zip_path, _ = package_artifacts(packages_dir, artifacts_files)
    print(f"Artifacts package: {artifacts_zip_path} ({artifacts_zip_path.stat().st_size} bytes)")
    with open(artifacts_zip_path, "rb") as f:
        b64_artifacts = base64.b64encode(f.read()).decode("ascii")

    cells = []

    # Cell 0: Header Markdown
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# CRC Microbiome Analyst — Prompt 06-K Stage B: Locked Final Test Evaluation\n",
            "\n",
            "**Phase:** Prompt 06-K Stage B (Kaggle Cloud Locked Test Evaluation)\n",
            "**Goal:** Open test partition ONCE, evaluate locked Model A on 391 held-out test samples, produce final metrics & figures\n",
            "**Partition:** Final Test Partition ($N=391$, 20% of cohort)\n",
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
            "print('=== CRC Analyst: Prompt 06-K Stage B Execution Starting ===')\n",
            "out_dir = Path('/kaggle/working/outputs/06B')\n",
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
            "import io\n",
            "\n",
            "code_b64 = '''" + b64_code + "'''\n",
            "code_dir = Path('/kaggle/working/code')\n",
            "code_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "raw_zip = base64.b64decode(code_b64)\n",
            "with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:\n",
            "    zf.extractall(code_dir)\n",
            "\n",
            "print(f'Extracted code package to {code_dir}')\n",
            "sys.path.insert(0, str(code_dir / 'src'))\n",
            "sys.path.insert(0, str(code_dir))\n",
            "os.environ['PYTHONPATH'] = f\"{code_dir / 'src'}:{code_dir}:{os.environ.get('PYTHONPATH', '')}\"\n"
        ]
    })

    # Cell 3: Artifacts Extraction (Model Pipeline & Lock)
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "artifacts_b64 = '''" + b64_artifacts + "'''\n",
            "artifacts_dir = Path('/kaggle/working/artifacts')\n",
            "artifacts_dir.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "raw_art_zip = base64.b64decode(artifacts_b64)\n",
            "with zipfile.ZipFile(io.BytesIO(raw_art_zip)) as zf:\n",
            "    zf.extractall(artifacts_dir)\n",
            "\n",
            "print(f'Extracted locked model artifacts to {artifacts_dir}')\n",
            "for p in artifacts_dir.iterdir():\n",
            "    print(f'  Artifact: {p.name} ({p.stat().st_size} bytes)')\n"
        ]
    })

    # Cell 4: Execute Locked Final Evaluation
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from crc_analyst.models.eval_final_test import evaluate_final_test\n",
            "\n",
            "lock_path = artifacts_dir / 'final_model_lock.yaml'\n",
            "test_lock_json_path = code_dir / 'reports' / 'test_lock.json'\n",
            "test_data_dir = Path('/kaggle/input/crc-microbiome-training-data')\n",
            "\n",
            "results = evaluate_final_test(\n",
            "    lock_yaml_path=lock_path,\n",
            "    test_data_dir=test_data_dir,\n",
            "    output_dir=out_dir,\n",
            "    test_lock_json_path=test_lock_json_path,\n",
            ")\n",
            "\n",
            "print('Final Evaluation Finished Successfully!')\n",
            "print(f\"ROC-AUC: {results['metrics']['roc_auc']}\")\n",
            "print(f\"Average Precision: {results['metrics']['average_precision']}\")\n",
            "print(f\"Brier Score: {results['metrics']['brier_score']}\")\n",
            "print(f\"Sensitivity: {results['metrics']['sensitivity']}\")\n",
            "print(f\"Specificity: {results['metrics']['specificity']}\")\n"
        ]
    })

    # Cell 5: Copy test_lock.json with unlock history & In-Container Test Execution
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import shutil\n",
            "\n",
            "# Copy test_lock.json into reports/\n",
            "reports_out = out_dir / 'reports'\n",
            "reports_out.mkdir(parents=True, exist_ok=True)\n",
            "shutil.copy2(test_lock_json_path, reports_out / 'test_lock.json')\n",
            "\n",
            "# In-container pytest execution\n",
            "print('Running in-container test suite on test evaluation logic...')\n",
            "test_log_path = out_dir / 'test_final_eval.log'\n",
            "cmd = [sys.executable, '-m', 'pytest', '-v', str(code_dir / 'tests' / 'test_final_eval.py')]\n",
            "res = subprocess.run(cmd, capture_output=True, text=True)\n",
            "with open(test_log_path, 'w') as f:\n",
            "    f.write(f'EXIT CODE: {res.returncode}\\n')\n",
            "    f.write(res.stdout)\n",
            "    f.write(res.stderr)\n",
            "print(f'Test exit code: {res.returncode}')\n",
            "print(res.stdout[-500:] if len(res.stdout) > 500 else res.stdout)\n"
        ]
    })

    # Cell 6: Manifest Generation & Cleanup
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import shutil\n",
            "\n",
            "# Compute SHA-256 for all outputs\n",
            "manifest = {}\n",
            "for p in sorted(out_dir.rglob('*')):\n",
            "    if p.is_file() and p.name != 'outputs_manifest.json':\n",
            "        rel = str(p.relative_to(out_dir)).replace('\\\\', '/')\n",
            "        h = hashlib.sha256()\n",
            "        with open(p, 'rb') as f:\n",
            "            while chunk := f.read(65536):\n",
            "                h.update(chunk)\n",
            "        manifest[rel] = {\n",
            "            'size_bytes': p.stat().st_size,\n",
            "            'sha256': h.hexdigest(),\n",
            "        }\n",
            "\n",
            "with open(out_dir / 'outputs_manifest.json', 'w') as f:\n",
            "    json.dump({'outputs': manifest}, f, indent=2)\n",
            "\n",
            "print(f'Generated manifest with {len(manifest)} files in {out_dir}')\n",
            "\n",
            "# Clean up temporary unpacked code and artifacts\n",
            "shutil.rmtree(code_dir, ignore_errors=True)\n",
            "shutil.rmtree(artifacts_dir, ignore_errors=True)\n",
            "print('Cleanup complete. Execution successful.')\n"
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
                "name": "python",
                "version": "3.10.13"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }

    nb_path = REPO_ROOT / "kaggle" / "run_06b_final_eval.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)

    print(f"Landed Prompt 06-K Stage B notebook: {nb_path} ({nb_path.stat().st_size} bytes)")
    return nb_path


if __name__ == "__main__":
    build_notebook_06b()
