import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from feed.models import Activity, Post, Like

User = get_user_model()

client = Client()
client.defaults['HTTP_HOST'] = '127.0.0.1'

def json_post(path, data, token=None):
    headers = {'content_type': 'application/json'}
    if token:
        client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {token}'
    resp = client.post(path, data=json.dumps(data), content_type='application/json')
    # clear auth header after request
    client.defaults.pop('HTTP_AUTHORIZATION', None)
    return resp

def main():
    import json
    print('Running Django internal smoke tests')
    # 1 Register A
    resp = client.post('/auth/register/', json.dumps({'username':'usera','email':'a@example.com','password':'Pass12345'}), content_type='application/json')
    print('register A', resp.status_code)
    # 2 Login A
    resp = client.post('/auth/login/', json.dumps({'username':'usera','password':'Pass12345'}), content_type='application/json')
    print('login A', resp.status_code, resp.content[:200])
    access_a = resp.json().get('access')
    # 3 Create post A
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_a}'
    resp = client.post('/posts/', json.dumps({'content':'Hello from A'}), content_type='application/json')
    print('create post A', resp.status_code, resp.content[:200])
    post_id = resp.json().get('id')
    # 4 Like post A
    resp = client.post(f'/posts/{post_id}/like/', content_type='application/json')
    print('like by A', resp.status_code, resp.content[:200])
    client.defaults.pop('HTTP_AUTHORIZATION', None)

    # 5 Register B
    resp = client.post('/auth/register/', json.dumps({'username':'userb','email':'b@example.com','password':'Pass12345'}), content_type='application/json')
    print('register B', resp.status_code)
    # 6 Login B
    resp = client.post('/auth/login/', json.dumps({'username':'userb','password':'Pass12345'}), content_type='application/json')
    access_b = resp.json().get('access')
    print('login B', resp.status_code)
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_b}'
    # 7 follow A
    author = Post.objects.get(id=post_id).author
    resp = client.post(f'/users/{author.id}/follow/', content_type='application/json')
    print('follow', resp.status_code)
    # 8 block A
    resp = client.post(f'/users/{author.id}/block/', content_type='application/json')
    print('block', resp.status_code)
    # 9 ensure B cannot see A posts
    resp = client.get('/posts/')
    print('posts for B', resp.status_code, resp.json())
    resp = client.get('/activity/')
    print('activity for B', resp.status_code, len(resp.json()))
    client.defaults.pop('HTTP_AUTHORIZATION', None)

    # 10 Create owner and admin candidate
    resp = client.post('/auth/register/', json.dumps({'username':'owneruser','email':'owner@example.com','password':'Pass12345'}), content_type='application/json')
    resp = client.post('/auth/register/', json.dumps({'username':'admincand','email':'admin@example.com','password':'Pass12345'}), content_type='application/json')
    # set owner role in DB
    owner = User.objects.get(username='owneruser')
    owner.role = User.ROLE_OWNER
    owner.save()
    # login owner
    resp = client.post('/auth/login/', json.dumps({'username':'owneruser','password':'Pass12345'}), content_type='application/json')
    access_owner = resp.json().get('access')
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_owner}'
    # find admincand id
    admincand = User.objects.get(username='admincand')
    resp = client.post(f'/owner/admin/{admincand.id}/create/', content_type='application/json')
    print('owner create admin', resp.status_code)
    # admin login
    client.defaults.pop('HTTP_AUTHORIZATION', None)
    resp = client.post('/auth/login/', json.dumps({'username':'admincand','password':'Pass12345'}), content_type='application/json')
    access_admin = resp.json().get('access')
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_admin}'
    # find like id
    like = Like.objects.filter(user__username='usera', post_id=post_id).first()
    if like:
        resp = client.post(f'/manage/like/{like.id}/delete/', content_type='application/json')
        print('admin delete like', resp.status_code)
    # admin deletes post
    resp = client.post(f'/manage/post/{post_id}/delete/', content_type='application/json')
    print('admin delete post', resp.status_code)
    # admin deletes userb
    userb = User.objects.get(username='userb')
    resp = client.post(f'/manage/user/{userb.id}/delete/', content_type='application/json')
    print('admin delete userb', resp.status_code)
    # owner remove admin
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_owner}'
    resp = client.post(f'/owner/admin/{admincand.id}/delete/', content_type='application/json')
    print('owner remove admin', resp.status_code)

    # final activity checks
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {access_owner}'
    resp = client.get('/activity/')
    acts = resp.json()
    actions = [a.get('action') for a in acts]
    print('actions in activity:', actions)
    required = ['post_created','post_deleted','followed','blocked','user_deleted','liked_post','like_deleted','admin_created','admin_removed']
    for req in required:
        print(req, req in actions)

if __name__ == '__main__':
    main()
