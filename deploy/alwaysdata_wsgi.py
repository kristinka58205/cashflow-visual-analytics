"""WSGI alwaysdata; секреты хранятся вне Git в приватном файле сервера."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
config_path = ROOT / '.local' / 'alwaysdata.json'
values = json.loads(config_path.read_text())
if not isinstance(values, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in values.items()):
    raise RuntimeError('Некорректная конфигурация alwaysdata')
os.environ.update(values)
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
