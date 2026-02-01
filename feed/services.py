from django.shortcuts import get_object_or_404
from django.db.models import Count
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth.models import User
from collections import defaultdict
from datetime import timedelta
from .models import Post, Comment, Like

# -------------------------------------------------------------------
# 1. Efficient Comment Tree Fetching (Prompt 2)
# -------------------------------------------------------------------

def fetch_post_data(post_id):
    """
    Fetches the Post and ALL its comments in exactly 2 DB queries.
    """
    # Query 1: Fetch the Post
    post = get_object_or_404(Post.objects.select_related('author'), id=post_id)
    
    # Query 2: Fetch ALL comments in one flat list
    # select_related('author') prevents N+1 when serializing author names
    # Filtering by root_post_id ensures we get the whole tree at once
    # Ordering by parent_id helps slightly with deterministic processing, 
    # but created_at is key for display order.
    comments = Comment.objects.filter(root_post=post)\
        .select_related('author')\
        .order_by('parent_id', 'created_at')
        
    return post, comments

def build_comment_tree(comments) -> list:
    """
    Transforms a flat list of comments into a nested tree.
    Time Complexity: O(N)
    Memory Complexity: O(N)
    """
    comment_map = {}
    root_comments = []

    # Pass 1: Initialize all nodes and map ID -> dict
    for comment in comments:
        comment_dict = {
            'id': comment.id,
            'author': comment.author.username,
            'content': comment.content,
            'created_at': comment.created_at,
            'like_count': comment.like_count,
            'parent_id': comment.parent_id,
            'replies': [] 
        }
        comment_map[comment.id] = comment_dict

    # Pass 2: Link children to parents
    for comment in comments:
        node = comment_map[comment.id]
        if comment.parent_id:
            parent = comment_map.get(comment.parent_id)
            if parent:
                parent['replies'].append(node)
            else:
                # Orphaned comment logic: Log this in production.
                # Here we treat as root to prevent data loss.
                root_comments.append(node)
        else:
            root_comments.append(node)

    return root_comments


# -------------------------------------------------------------------
# 2. Leaderboard Aggregation (Prompt 4)
# -------------------------------------------------------------------

def get_daily_leaderboard():
    """
    Returns Top 5 users by karma earned in the last 24 hours.
    
    Logic:
    - Post Like = 5 Karma (to Author)
    - Comment Like = 1 Karma (to Author)
    - Efficient 5-Query Strategy
    """
    cutoff = timezone.now() - timedelta(hours=24)

    # Resolve ContentTypes once
    post_ct = ContentType.objects.get_for_model(Post)
    comment_ct = ContentType.objects.get_for_model(Comment)

    user_scores = defaultdict(int)

    # 1. Aggregate Post Likes (last 24h)
    post_like_counts = (
        Like.objects
        .filter(created_at__gte=cutoff, content_type=post_ct)
        .values('object_id')
        .annotate(cnt=Count('id'))
    )

    # 2. Map Posts to Authors
    if post_like_counts:
        post_author_map = dict(
            Post.objects
            .filter(id__in=[p['object_id'] for p in post_like_counts])
            .values_list('id', 'author_id')
        )

        for row in post_like_counts:
            author_id = post_author_map.get(row['object_id'])
            if author_id:
                user_scores[author_id] += row['cnt'] * 5

    # 3. Aggregate Comment Likes (last 24h)
    comment_like_counts = (
        Like.objects
        .filter(created_at__gte=cutoff, content_type=comment_ct)
        .values('object_id')
        .annotate(cnt=Count('id'))
    )

    # 4. Map Comments to Authors
    if comment_like_counts:
        comment_author_map = dict(
            Comment.objects
            .filter(id__in=[c['object_id'] for c in comment_like_counts])
            .values_list('id', 'author_id')
        )

        for row in comment_like_counts:
            author_id = comment_author_map.get(row['object_id'])
            if author_id:
                user_scores[author_id] += row['cnt']

    # 5. Top 5 users
    # Sort by score descending
    top_users = sorted(
        user_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]

    if not top_users:
        return []

    # Fetch Usernames
    user_map = {
        u.id: u.username
        for u in User.objects.filter(id__in=[uid for uid, _ in top_users])
    }

    return [
        {
            "user_id": uid,
            "username": user_map.get(uid),
            "total_karma": score
        }
        for uid, score in top_users
    ]
