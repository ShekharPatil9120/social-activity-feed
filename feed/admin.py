from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Post, Follow, Like, Block, Activity

User = get_user_model()


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
	list_display = ('id', 'username', 'email', 'role')
	list_filter = ('role',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
	list_display = ('id', 'author', 'created_at')
	search_fields = ('content',)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
	list_display = ('id', 'follower', 'following', 'created_at')


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'post', 'created_at')


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
	list_display = ('id', 'blocker', 'blocked', 'created_at')


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
	list_display = ('id', 'actor', 'action', 'target_user', 'target_post', 'created_at')

