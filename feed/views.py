from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Post, Like, Follow, Block, Activity
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    PostSerializer,
    LikeSerializer,
    FollowSerializer,
    BlockSerializer,
    ActivitySerializer,
)
from .permissions import IsAdminRole, IsOwnerRole, IsAuthorOrAdmin
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    PostSerializer,
    LikeSerializer,
    FollowSerializer,
    BlockSerializer,
    ActivitySerializer,
)

User = get_user_model()


class RegisterViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('author').prefetch_related('likes').all()
    serializer_class = PostSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        post = serializer.save(author=self.request.user)
        Activity.objects.create(actor=self.request.user, action=Activity.ACTION_POST_CREATED, target_post=post)

    def get_queryset(self):
        # Exclude posts from users who blocked the requesting user or whom the requester blocked
        user = self.request.user
        blocked_by = Block.objects.filter(blocked=user).values_list('blocker_id', flat=True)
        blocked = Block.objects.filter(blocker=user).values_list('blocked_id', flat=True)
        qs = super().get_queryset().exclude(author_id__in=blocked_by)
        qs = qs.exclude(author_id__in=blocked)
        # allow filtering by ?user=<id>
        user_param = self.request.query_params.get('user')
        if user_param:
            try:
                uid = int(user_param)
                qs = qs.filter(author_id=uid)
            except ValueError:
                pass
        return qs

    def get_permissions(self):
        if self.action in ('destroy',):
            return [IsAuthenticated(), IsAuthorOrAdmin()]
        return [IsAuthenticated()]

    def get_permissions(self):
        if self.action in ('destroy',):
            return [IsAuthenticated(), IsAuthorOrAdmin()]
        return [IsAuthenticated()]

    def destroy(self, request, *args, **kwargs):
        # ensure activity logged when a post is deleted (by author or admin)
        instance = self.get_object()
        Activity.objects.create(actor=request.user, action=Activity.ACTION_POST_DELETED, target_post=instance, target_user=instance.author)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            Activity.objects.create(actor=request.user, action=Activity.ACTION_LIKED, target_post=post, target_user=post.author)
            return Response({'status': 'liked'}, status=status.HTTP_201_CREATED)
        return Response({'status': 'already liked'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def follow_user(request, id):
    target = get_object_or_404(User, id=id)
    if target == request.user:
        return Response({'detail': 'cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if created:
        Activity.objects.create(actor=request.user, action=Activity.ACTION_FOLLOWED, target_user=target)
        return Response({'status': 'followed'}, status=status.HTTP_201_CREATED)
    return Response({'status': 'already following'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def block_user(request, id):
    target = get_object_or_404(User, id=id)
    if target == request.user:
        return Response({'detail': 'cannot block yourself'}, status=status.HTTP_400_BAD_REQUEST)
    block, created = Block.objects.get_or_create(blocker=request.user, blocked=target)
    if created:
        Activity.objects.create(actor=request.user, action=Activity.ACTION_BLOCKED, target_user=target)
        return Response({'status': 'blocked'}, status=status.HTTP_201_CREATED)
    return Response({'status': 'already blocked'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request, id):
    user = get_object_or_404(User, id=id)
    serializer = UserSerializer(user, context={'request': request})
    # include user's posts
    posts = Post.objects.filter(author=user).order_by('-created_at')
    posts_ser = PostSerializer(posts, many=True, context={'request': request})
    data = serializer.data
    data['posts'] = posts_ser.data
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_profile(request):
    """Return the authenticated user's profile and posts (convenience endpoint for frontend)."""
    user = request.user
    serializer = UserSerializer(user, context={'request': request})
    posts = Post.objects.filter(author=user).order_by('-created_at')
    posts_ser = PostSerializer(posts, many=True, context={'request': request})
    data = serializer.data
    data['posts'] = posts_ser.data
    return Response(data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_my_profile(request):
    user = request.user
    data = request.data
    user.full_name = data.get('full_name', user.full_name)
    user.bio = data.get('bio', user.bio)
    user.save()
    return Response(UserSerializer(user, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_profile_picture(request):
    user = request.user
    # accept multipart form
    pic = request.FILES.get('picture')
    if not pic:
        return Response({'detail': 'no file uploaded'}, status=status.HTTP_400_BAD_REQUEST)
    user.profile_picture = pic
    user.save()
    return Response(UserSerializer(user, context={'request': request}).data)


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Exclude activities that originate from users blocked by or blocking the requester
        blocked_by = Block.objects.filter(blocked=user).values_list('blocker_id', flat=True)
        blocked = Block.objects.filter(blocker=user).values_list('blocked_id', flat=True)
        qs = Activity.objects.exclude(actor_id__in=blocked_by).exclude(actor_id__in=blocked)
        # also exclude activities targeting blocked users or posts authored by blocked users
        qs = qs.exclude(target_user_id__in=blocked_by).exclude(target_user_id__in=blocked)
        qs = qs.exclude(target_post__author_id__in=blocked_by).exclude(target_post__author_id__in=blocked)
        return qs.select_related('actor', 'target_user', 'target_post')


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminRole])
def admin_delete_user(request, id):
    target = get_object_or_404(User, id=id)
    # create activity before deleting the user to preserve reference
    Activity.objects.create(actor=request.user, action=Activity.ACTION_USER_DELETED, target_user=target)
    target.delete()
    return Response({'status': 'user deleted'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminRole])
def admin_delete_post(request, id):
    post = get_object_or_404(Post, id=id)
    # log activity with target_post before deletion
    Activity.objects.create(actor=request.user, action=Activity.ACTION_POST_DELETED, target_post=post, target_user=post.author)
    post.delete()
    return Response({'status': 'post deleted'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsOwnerRole])
def owner_create_admin(request, id):
    target = get_object_or_404(User, id=id)
    target.role = User.ROLE_ADMIN
    target.save()
    Activity.objects.create(actor=request.user, action=Activity.ACTION_ADMIN_CREATED, target_user=target)
    return Response({'status': 'admin created'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsOwnerRole])
def owner_delete_admin(request, id):
    target = get_object_or_404(User, id=id)
    if target.role != User.ROLE_ADMIN:
        return Response({'detail': 'target is not an admin'}, status=status.HTTP_400_BAD_REQUEST)
    target.role = User.ROLE_USER
    target.save()
    Activity.objects.create(actor=request.user, action=Activity.ACTION_ADMIN_REMOVED, target_user=target)
    return Response({'status': 'admin removed'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminRole])
def admin_delete_like(request, id):
    like = get_object_or_404(Like, id=id)
    # record activity before deletion
    Activity.objects.create(actor=request.user, action=Activity.ACTION_LIKE_DELETED, target_post=like.post, target_user=like.user)
    like.delete()
    return Response({'status': 'like deleted'})
from django.shortcuts import render

# Create your views here.
