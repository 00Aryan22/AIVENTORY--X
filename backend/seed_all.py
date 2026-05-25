"""Run all seed scripts. Usage: python seed_all.py"""
import os
import subprocess
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

for script in ('seed_users.py', 'seed_data.py'):
    print(f'\n=== {script} ===')
    subprocess.run([sys.executable, script], check=True)

print('\nAll seeds complete.')
