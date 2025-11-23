from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class User(AbstractUser):
	ROLE_USER = "USER"
	ROLE_ADMIN = "ADMIN"
	ROLE_OWNER = "OWNER"

	ROLE_CHOICES = (
		(ROLE_USER, "User"),
		(ROLE_ADMIN, "Admin"),
		(ROLE_OWNER, "Owner"),
	)

	role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_USER)

	# Instagram-style profile fields
	profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
	full_name = models.CharField(max_length=255, blank=True, default='')
	bio = models.TextField(blank=True, default='')

	def is_admin(self):
		return self.role in (self.ROLE_ADMIN, self.ROLE_OWNER)

	def is_owner(self):
		return self.role == self.ROLE_OWNER

	def __str__(self):
		return f"{self.username} ({self.role})"


class Post(models.Model):
	author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
	content = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"Post {self.id} by {self.author_id}"


class Follow(models.Model):
	follower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="following")
	following = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="followers")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("follower", "following")

	def __str__(self):
		return f"{self.follower_id} -> {self.following_id}"


class Like(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes")
	post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("user", "post")

	def __str__(self):
		return f"Like {self.id}: user {self.user_id} -> post {self.post_id}"


class Block(models.Model):
	blocker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blocks_made")
	blocked = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blocks_received")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("blocker", "blocked")

	def __str__(self):
		return f"{self.blocker_id} blocked {self.blocked_id}"


class Activity(models.Model):
	ACTION_POST_CREATED = "post_created"
	ACTION_FOLLOWED = "followed"
	ACTION_LIKED = "liked_post"
	ACTION_USER_DELETED = "user_deleted"
	ACTION_POST_DELETED = "post_deleted"
	ACTION_LIKE_DELETED = "like_deleted"
	ACTION_BLOCKED = "blocked"
	ACTION_ADMIN_REMOVED = "admin_removed"
	ACTION_ADMIN_CREATED = "admin_created"

	ACTION_CHOICES = (
		(ACTION_POST_CREATED, "created a post"),
		(ACTION_FOLLOWED, "followed"),
		(ACTION_LIKED, "liked a post"),
		(ACTION_LIKE_DELETED, "like deleted"),
		(ACTION_BLOCKED, "blocked"),
		(ACTION_USER_DELETED, "user deleted"),
		(ACTION_POST_DELETED, "post deleted"),
		(ACTION_ADMIN_CREATED, "admin created"),
		(ACTION_ADMIN_REMOVED, "admin removed"),
	)

	actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="activities")
	action = models.CharField(max_length=32, choices=ACTION_CHOICES)
	target_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="activities_targeted")
	target_post = models.ForeignKey(Post, on_delete=models.SET_NULL, null=True, blank=True, related_name="activities_targeted")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ("-created_at",)

	def __str__(self):
		return f"{self.actor_id} {self.action} {self.target_user_id or self.target_post_id}"

