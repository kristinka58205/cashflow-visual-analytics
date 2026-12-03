"""Команды Django с тем же закрытым конфигом, что использует сайт."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.update(json.loads((ROOT / '.local' / 'alwaysdata.json').read_text()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.core.management import execute_from_command_line

if __name__ == '__main__':
    execute_from_command_line(sys.argv)
