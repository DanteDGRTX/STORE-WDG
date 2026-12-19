"""Run the local Django site and open it once it is ready."""

import argparse
import os
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
URL = 'http://127.0.0.1:8011/'


def store_is_ready():
    try:
        with urlopen(URL, timeout=2) as response:
            return response.status == 200 and b'Zapatillas Willyam Store' in response.read()
    except (OSError, URLError):
        return False


def open_when_ready():
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        if store_is_ready():
            webbrowser.open(URL)
            return
        time.sleep(.5)
    print(f'No se pudo abrir el navegador. Revisa la ventana o visita {URL}', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sin-navegador', action='store_true')
    options = parser.parse_args()
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    if store_is_ready():
        print(f'La tienda ya esta disponible en {URL}', flush=True)
        if not options.sin_navegador:
            webbrowser.open(URL)
        return

    if not options.sin_navegador:
        threading.Thread(target=open_when_ready, daemon=True).start()

    from django.core.management import execute_from_command_line

    execute_from_command_line(['manage.py', 'runserver', '127.0.0.1:8011', '--noreload'])


if __name__ == '__main__':
    main()
