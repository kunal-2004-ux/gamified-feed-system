from django.db import transaction, IntegrityError
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.contrib.contenttypes.models import ContentType
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Like, Post
from .services import fetch_post_data, get_daily_leaderboard
from .serializers import PostDetailSerializer

class PostRetrieveView(APIView):
    """
    Returns a single Post with its fully nested comment tree.
    Optimized to use exactly 2 DB queries.
    """
    permission_classes = [AllowAny]

    def get(self, request, pk=None):
        # 1. Fetch Post + Flat Comments (2 Queries)
        post, flat_comments = fetch_post_data(pk)
        
        # 2. Attach for Serializer usage
        post.prefetched_comments = flat_comments
        
        serializer = PostDetailSerializer(post)
        return Response(serializer.data)

class LikeCreateView(APIView):
    """
    Creates a 'Like' on a Post or Comment.
    Concurrency safe: Uses DB UniqueConstraint and Atomic updates.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        content_type_str = request.data.get('content_type') # 'post' or 'comment'
        object_id = request.data.get('object_id')

        if content_type_str not in ['post', 'comment']:
            return Response(
                {"error": "Invalid content_type. Must be 'post' or 'comment'."}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            content_type = ContentType.objects.get(model=content_type_str)
            model_class = content_type.model_class()
            # Verify existence
            get_object_or_404(model_class, id=object_id)
        except ContentType.DoesNotExist:
             return Response(
                {"error": "Invalid content type."}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        user = request.user

        try:
            with transaction.atomic():
                # 1. Create Like (DB constraint prevents duplicates)
                Like.objects.create(
                    user=user,
                    content_type=content_type,
                    object_id=object_id
                )

                # 2. Atomic Increment
                model_class.objects.filter(id=object_id).update(like_count=F('like_count') + 1)
                
                return Response({'status': 'liked'}, status=status.HTTP_201_CREATED)

        except IntegrityError:
            return Response(
                {"error": "You have already liked this item."}, 
                status=status.HTTP_409_CONFLICT
            )

class LeaderboardView(APIView):
    """
    Returns Top 5 Users by Karma (Last 24h).
    Dynamically calculated.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        results = get_daily_leaderboard()
        return Response(results)

class PostListView(APIView):
    """
    Returns a list of all posts (summary only).
    """
    permission_classes = [AllowAny]

    def get(self, request):
        posts = Post.objects.all().order_by('-created_at')[:20]
        # We can reuse the same serializer or a lighter one. 
        # Reusing PostDetailSerializer but without 'comments' avoids overhead 
        # because get_comments checks for 'prefetched_comments'.
        serializer = PostDetailSerializer(posts, many=True)
        return Response(serializer.data)
