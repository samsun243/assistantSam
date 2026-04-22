"""Small script to test key API endpoints quickly.
Usage: python3 scripts/api_test.py
Requiert `requests` (pip install requests).
"""
import requests

BASE = 'http://127.0.0.1:5000'

def check(path, method='get', json=None, headers=None):
    url = BASE + path
    try:
        r = getattr(requests, method)(url, json=json, headers=headers, timeout=3)
        print(path, r.status_code, r.text[:200])
    except Exception as e:
        print(path, 'ERROR', e)

def main():
    print('Testing basic endpoints...')
    check('/api/status')
    check('/api/voice/status')
    check('/api/profiles')
    check('/api/macros')
    check('/api/system/media')

if __name__ == '__main__':
    main()
