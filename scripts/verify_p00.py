import os
import re
import subprocess
import sys

files_17 = [
    'PRD.md', 'AGENTS.md', 'DESIGN.md', 'ARCHITECTURE.md', 'RULES.md',
    'MEMORY.md', 'DECISIONS.md', 'TASKS.md', 'DATA_CARD.md', 'MODEL_CARD.md',
    'TESTING.md', 'SECURITY.md', 'README.md', 'CHANGELOG.md', '.env.example',
    '.gitignore', 'robots.txt'
]

print('=== CHECK 1: File Existence and Non-triviality ===')
all_exist = True
for f in files_17:
    if not os.path.exists(f):
        print(f'FAIL: {f} does not exist')
        all_exist = False
    else:
        sz = os.path.getsize(f)
        if sz < 100:
            print(f'FAIL: {f} is suspiciously small ({sz} bytes)')
            all_exist = False
        else:
            print(f'PASS: {f} exists ({sz} bytes)')

print('\n=== CHECK 2: Requirement IDs & Prompts in TASKS.md ===')
with open('PRD.md', 'r', encoding='utf-8') as fp:
    prd_text = fp.read()
with open('TASKS.md', 'r', encoding='utf-8') as fp:
    tasks_text = fp.read()

req_ids = set(re.findall(r'\b(FR-[A-Z]+-\d+|NFR-[A-Z]+-\d+|SCI-\d+)\b', prd_text))
print(f'Found {len(req_ids)} unique requirement IDs in PRD.md.')

missing_in_tasks = []
for req in sorted(req_ids):
    prefix = req.rsplit('-', 1)[0]
    if req not in tasks_text and prefix not in tasks_text:
        missing_in_tasks.append(req)

if missing_in_tasks:
    print(f'FAIL: Requirement IDs missing in TASKS.md: {missing_in_tasks}')
else:
    print('PASS: All PRD requirement families/IDs are traced in TASKS.md')

prompts = [f'Prompt {i:02d}' for i in range(16)]
missing_prompts = [p for p in prompts if p not in tasks_text]
if missing_prompts:
    print(f'FAIL: Missing prompts in TASKS.md: {missing_prompts}')
else:
    print('PASS: All Prompts 00-15 appear in TASKS.md')

print('\n=== CHECK 3: Secret Detection Scan ===')
secret_patterns = [
    r'(?i)(api[_-]?key\s*=\s*[\'"][a-zA-Z0-9_\-]{16,}[\'"])',
    r'(?i)(secret\s*=\s*[\'"][a-zA-Z0-9_\-]{16,}[\'"])',
    r'AIza[0-9A-Za-z-_]{35}',
    r'sk-[a-zA-Z0-9]{20,}'
]
secret_found = False
for f in files_17:
    with open(f, 'r', encoding='utf-8') as fp:
        content = fp.read()
    for pat in secret_patterns:
        matches = re.findall(pat, content)
        if matches:
            print(f'FAIL: Potential secret pattern matched in {f}: {matches}')
            secret_found = True
if not secret_found:
    print('PASS: Zero secrets detected across all 17 files')

print('\n=== CHECK 4: git check-ignore Verification ===')
def check_ignore(path):
    res = subprocess.run(['git', 'check-ignore', path], check=False, capture_output=True, text=True)
    return res.returncode == 0

ignored_tests = [
    ('data/raw/test.tsv', True),
    ('.env', True),
    ('.venv/test.py', True),
    ('data/raw_manifest/checksums.json', False),
    ('configs/paths.yaml', False),
    ('reports/audit.md', False)
]
all_ignore_pass = True
for path, expected in ignored_tests:
    actual = check_ignore(path)
    status = 'PASS' if actual == expected else 'FAIL'
    if actual != expected:
        all_ignore_pass = False
    print(f'{status}: {path} -> ignored={actual} (expected {expected})')

if all_exist and not missing_in_tasks and not missing_prompts and not secret_found and all_ignore_pass:
    print('\n=============================================')
    print('OVERALL RESULT: ALL TESTS PASSED SUCCESSFULLY!')
    print('=============================================')
    sys.exit(0)
else:
    print('\n=============================================')
    print('OVERALL RESULT: SOME CHECKS FAILED')
    print('=============================================')
    sys.exit(1)
