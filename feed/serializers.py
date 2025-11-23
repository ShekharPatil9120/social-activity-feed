from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Post, Like, Follow, Block, Activity

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    profile_picture = serializers.ImageField(read_only=True)
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "role", "full_name", "profile_picture")


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    likes_count = serializers.IntegerField(source="likes.count", read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    author_full_name = serializers.CharField(source='author.full_name', read_only=True)
    author_profile_picture = serializers.ImageField(source='author.profile_picture', read_only=True)

    class Meta:
        model = Post
        fields = ("id", "author", "author_username", "author_full_name", "author_profile_picture", "content", "created_at", "likes_count")


class LikeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Like
        fields = ("id", "user", "post", "created_at")


class FollowSerializer(serializers.ModelSerializer):
    follower = UserSerializer(read_only=True)
    following = UserSerializer(read_only=True)

    class Meta:
        model = Follow
        fields = ("id", "follower", "following", "created_at")


class BlockSerializer(serializers.ModelSerializer):
    blocker = UserSerializer(read_only=True)
    blocked = UserSerializer(read_only=True)

    class Meta:
        model = Block
        fields = ("id", "blocker", "blocked", "created_at")


class ActivitySerializer(serializers.ModelSerializer):
    actor = UserSerializer(read_only=True)
    actor_display_name = serializers.CharField(source='actor.full_name', read_only=True)
    actor_profile_picture = serializers.ImageField(source='actor.profile_picture', read_only=True)
    target_user = UserSerializer(read_only=True)
    target_post = PostSerializer(read_only=True)
    target_post_content = serializers.SerializerMethodField()
    action_display = serializers.SerializerMethodField()

    class Meta:
        model = Activity
        fields = ("id", "actor", "actor_display_name", "actor_profile_picture", "action", "action_display", "target_user", "target_post", "target_post_content", "created_at")

    def get_action_display(self, obj):
        return obj.get_action_display()

    def get_target_post_content(self, obj):
        if obj.target_post:
            return obj.target_post.content
        return None
