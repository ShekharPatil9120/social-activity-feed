import json
from urllib import request, error

API = 'http://127.0.0.1:8000'

def http_post(path, payload):
    url = API + path
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(url, data=data, headers={'Content-Type':'application/json'})
    try:
        with request.urlopen(req, timeout=5) as resp:
            body = resp.read().decode('utf-8')
            return resp.getcode(), body
    except error.HTTPError as e:
        try:
            return e.code, e.read().decode('utf-8')
        except Exception:
            return e.code, str(e)
    except Exception as e:
        return None, str(e)

def http_get(path, access):
    url = API + path
    headers = {'Authorization': f'Bearer {access}'}
    req = request.Request(url, headers=headers)
    try:
        with request.urlopen(req, timeout=5) as resp:
            body = resp.read().decode('utf-8')
            return resp.getcode(), body
    except error.HTTPError as e:
        try:
            return e.code, e.read().decode('utf-8')
        except Exception:
            return e.code, str(e)
    except Exception as e:
        return None, str(e)

def try_register(username, email, password):
    code, body = http_post('/auth/register/', {'username': username, 'email': email, 'password': password})
    print('REGISTER', code, body)
    return code, body

def try_login(username, password):
    code, body = http_post('/auth/login/', {'username': username, 'password': password})
    print('LOGIN', code, body)
    if code == 200:
        try:
            data = json.loads(body)
            return data.get('access'), data.get('refresh')
        except Exception:
            return None, None
    return None, None

def get_activity(access):
    code, body = http_get('/activity/', access)
    print('ACTIVITY', code)
    print(body[:1000])

if __name__ == '__main__':
    username = 'smoketestuser'
    email = 'smoketest@example.com'
    password = 'TestPass123'
    print('Starting smoke test against', API)
    try_register(username, email, password)
    access, refresh = try_login(username, password)
    if access:
        print('Got access token, fetching activity...')
        get_activity(access)
    else:
        print('Login failed, cannot fetch activity')
