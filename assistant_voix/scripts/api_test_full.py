"""Script de test API complet pour l'assistant.
Vérifie endpoints GET/POST et le flux token/admin.
Usage: python3 scripts/api_test_full.py
"""
import requests
import time

BASE = 'http://127.0.0.1:5000'

def r(method, path, **kwargs):
    url = BASE + path
    try:
        resp = getattr(requests, method)(url, timeout=5, **kwargs)
        print(f"{path} -> {resp.status_code}")
        try:
            print(resp.json())
        except Exception:
            print(resp.text[:200])
        return resp
    except Exception as e:
        print(f"{path} ERROR: {e}")
        return None

def main():
    print('1) Status')
    r('get', '/api/status')

    print('\n2) Voice status')
    r('get', '/api/voice/status')

    print('\n3) Check profiles (should be empty dict or available)')
    r('get', '/api/profiles')

    print('\n4) Try create profile without token (should fail if server token exists)')
    payload = {'name':'test_profile','commands':{'salut':'echo hello'}}
    r('post', '/api/profiles', json=payload)

    print('\n5) Macros GET')
    r('get', '/api/macros')

    print('\n6) Media control (POST required)')
    r('post', '/api/system/media', json={'action':'playpause'})

    print('\n7) Admin token lifecycle (create -> get -> delete)')
    tok = 'test-token-1234'
    print('POST /api/admin/token')
    r('post', '/api/admin/token', json={'token': tok})
    print('GET /api/admin/token')
    r('get', '/api/admin/token')
    print('DELETE /api/admin/token (will fail without token)')
    # include header to allow delete
    r('delete', '/api/admin/token', headers={'X-API-Token': tok})

    print('\n8) Try start assistant with token header')
    r('post', '/api/voice/start', headers={'X-API-Token': tok})
    time.sleep(1)
    r('get', '/api/voice/status')
    r('post', '/api/voice/stop', headers={'X-API-Token': tok})

if __name__ == '__main__':
    main()
