import requests
import sys

try:
    r = requests.get('http://127.0.0.1:8000/api/health', timeout=2)
    print('OK', r.status_code)
    print(r.text)
    sys.exit(0)
except Exception as e:
    print('DOWN', e)
    sys.exit(1)
