import os
import time
import json
import sys

import requests

API = 'http://127.0.0.1:8000'

def post(path, data, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    r = requests.post(API + path, json=data, headers=headers)
    return r

def get(path, token=None):
    headers = {}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    r = requests.get(API + path, headers=headers)
    return r

def set_role(username, role):
    # use Django ORM by configuring settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        u = User.objects.get(username=username)
    except User.DoesNotExist:
        print(f'set_role: user {username} not found')
        return None
    u.role = role
    u.save()
    print(f'set_role: {username} -> {role}')
    return u.id

def find_like_id(user_username, post_id):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    from feed.models import Like
    User = get_user_model()
    try:
        u = User.objects.get(username=user_username)
    except Exception:
        return None
    like = Like.objects.filter(user=u, post_id=post_id).first()
    return like.id if like else None

def main():
    print('Starting full smoke test against', API)
    # 1 Register A
    r = post('/auth/register/', {'username': 'usera', 'email': 'a@example.com', 'password': 'Pass12345'})
    print('register usera', r.status_code, r.text[:200])

    # 2 Login A
    r = post('/auth/login/', {'username': 'usera', 'password': 'Pass12345'})
    print('login usera', r.status_code, r.text[:200])
    if r.status_code != 200:
        print('login usera failed'); return
    access_a = r.json().get('access')

    # 3 Create post (A)
    r = post('/posts/', {'content': 'Hello from A'}, token=access_a)
    print('create post', r.status_code, r.text[:200])
    if r.status_code not in (200,201): return
    post_id = r.json().get('id')

    # 4 Like post (A likes own post)
    r = post(f'/posts/{post_id}/like/', {}, token=access_a)
    print('like post by A', r.status_code, r.text[:200])

    # 5 Register B
    r = post('/auth/register/', {'username': 'userb', 'email': 'b@example.com', 'password': 'Pass12345'})
    print('register userb', r.status_code)

    # 6 Login B
    r = post('/auth/login/', {'username': 'userb', 'password': 'Pass12345'})
    print('login userb', r.status_code)
    access_b = r.json().get('access') if r.status_code==200 else None

    # 7 B follows A
    # find usera id via posts list
    r = get('/posts/', token=access_b)
    print('posts list for B', r.status_code)
    # follow
    # need usera id
    # fetch activity or posts to find author id
    r_posts = get('/posts/', token=access_b)
    author_id = None
    if r_posts.status_code==200:
        for p in r_posts.json():
            if p.get('id')==post_id:
                author_id = p.get('author',{}).get('id')
    if not author_id:
        print('could not determine author id'); return
    r = post(f'/users/{author_id}/follow/', {}, token=access_b)
    print('follow result', r.status_code, r.text[:200])

    # 8 B blocks A
    r = post(f'/users/{author_id}/block/', {}, token=access_b)
    print('block result', r.status_code, r.text[:200])

    # 9 Validate B cannot see A's posts or activities
    r = get('/posts/', token=access_b)
    print('posts for B after block', r.status_code, len(r.json()) if r.status_code==200 else 'err')
    r = get('/activity/', token=access_b)
    print('activity for B after block', r.status_code)
    print(r.text[:500])

    # 10 Register owner and adminCandidate
    post('/auth/register/', {'username': 'owneruser', 'email': 'owner@example.com', 'password': 'Pass12345'})
    post('/auth/register/', {'username': 'admincand', 'email': 'admin@example.com', 'password': 'Pass12345'})

    # promote owneruser to OWNER directly in DB
    set_role('owneruser', 'OWNER')
    # 11 login owner
    r = post('/auth/login/', {'username': 'owneruser', 'password': 'Pass12345'})
    print('login owner', r.status_code)
    access_owner = r.json().get('access') if r.status_code==200 else None

    # owner creates admin for admincand
    # find admincand id via ORM
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    User = get_user_model()
    admincand = User.objects.get(username='admincand')
    admincand_id = admincand.id
    r = post(f'/owner/admin/{admincand_id}/create/', {}, token=access_owner)
    print('owner create admin', r.status_code, r.text[:200])

    # 12 Login adminCandidate
    r = post('/auth/login/', {'username': 'admincand', 'password': 'Pass12345'})
    access_admin = r.json().get('access')
    print('admin login', r.status_code)

    # find like id using ORM
    like_id = find_like_id('usera', post_id)
    print('found like id', like_id)
    if like_id:
        r = post(f'/admin/like/{like_id}/delete/', {}, token=access_admin)
        print('admin delete like', r.status_code, r.text[:200])

    # admin deletes post
    r = post(f'/admin/post/{post_id}/delete/', {}, token=access_admin)
    print('admin delete post', r.status_code, r.text[:200])

    # admin deletes userb
    userb = User.objects.get(username='userb')
    r = post(f'/admin/user/{userb.id}/delete/', {}, token=access_admin)
    print('admin delete userb', r.status_code, r.text[:200])

    # owner removes admin status
    r = post(f'/owner/admin/{admincand_id}/delete/', {}, token=access_owner)
    print('owner remove admin', r.status_code, r.text[:200])

    # 12 Validate Activity logs include required actions
    r = get('/activity/', token=access_owner)
    print('final activity list', r.status_code)
    acts = r.json() if r.status_code==200 else []
    actions = [a.get('action') for a in acts]
    print('actions found:', actions)
    required = ['post_created','post_deleted','followed','blocked','user_deleted','liked_post','like_deleted','admin_created','admin_removed']
    for req in required:
        print(req, req in actions)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('Error during smoke test:', e)
        sys.exit(2)
