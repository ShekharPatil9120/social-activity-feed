from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import (
    RegisterViewSet,
    PostViewSet,
    follow_user,
    block_user,
    ActivityViewSet,
    admin_delete_user,
    admin_delete_post,
    admin_delete_like,
    owner_create_admin,
    owner_delete_admin,
    get_user_profile,
    get_my_profile,
    update_my_profile,
    upload_profile_picture,
)

router = DefaultRouter()
router.register(r'auth/register', RegisterViewSet, basename='register')
router.register(r'posts', PostViewSet, basename='posts')
router.register(r'activity', ActivityViewSet, basename='activity')

urlpatterns = [
    path('', include(router.urls)),
    # router will provide the detail 'posts/{pk}/like/' from the @action in PostViewSet
    path('users/<int:id>/follow/', follow_user, name='user-follow'),
    path('users/<int:id>/block/', block_user, name='user-block'),
    path('manage/user/<int:id>/delete/', admin_delete_user, name='admin-delete-user'),
    path('manage/post/<int:id>/delete/', admin_delete_post, name='admin-delete-post'),
    path('manage/like/<int:id>/delete/', admin_delete_like, name='admin-delete-like'),
    path('owner/admin/<int:id>/create/', owner_create_admin, name='owner-create-admin'),
    path('owner/admin/<int:id>/delete/', owner_delete_admin, name='owner-delete-admin'),
    path('users/<int:id>/profile/', get_user_profile, name='user-profile'),
    path('users/me/', get_my_profile, name='user-me'),
    path('users/me/update/', update_my_profile, name='user-update'),
    path('users/me/upload-picture/', upload_profile_picture, name='upload-picture'),
]
