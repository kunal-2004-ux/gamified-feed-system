from django.test import TestCase
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from datetime import timedelta
from .models import Post, Comment, Like
from .services import get_daily_leaderboard

class LeaderboardTestCase(TestCase):
    def setUp(self):
        # Create Users
        self.alice = User.objects.create_user(username='alice', password='password')
        self.bob = User.objects.create_user(username='bob', password='password')
        self.charlie = User.objects.create_user(username='charlie', password='password')
        
        # Create ContentTypes
        self.post_ct = ContentType.objects.get_for_model(Post)
        self.comment_ct = ContentType.objects.get_for_model(Comment)

    def test_leaderboard_scoring_and_window(self):
        """
        Test that:
        1. Posts get 5 points.
        2. Comments get 1 point.
        3. Likes older than 24h are IGNORED.
        """
        now = timezone.now()
        yesterday = now - timedelta(hours=25) # 25 hours ago (outside window)

        # ---------------------------------------------------------
        # ALICE: 1 Post Like (Recent) = 5 pts
        # ---------------------------------------------------------
        p1 = Post.objects.create(author=self.alice, content="Alice Post")
        Like.objects.create(user=self.bob, content_type=self.post_ct, object_id=p1.id) # +5

        # ---------------------------------------------------------
        # BOB: 2 Comment Likes (Recent) = 2 pts
        # ---------------------------------------------------------
        # Bob needs a post to comment on (doesn't matter whose)
        c1 = Comment.objects.create(author=self.bob, root_post=p1, content="Bob Comment 1")
        c2 = Comment.objects.create(author=self.bob, root_post=p1, content="Bob Comment 2")
        
        Like.objects.create(user=self.alice, content_type=self.comment_ct, object_id=c1.id) # +1
        Like.objects.create(user=self.alice, content_type=self.comment_ct, object_id=c2.id) # +1

        # ---------------------------------------------------------
        # CHARLIE: 100 Post Likes (BUT ALL OLD) = 0 pts
        # ---------------------------------------------------------
        p2 = Post.objects.create(author=self.charlie, content="Charlie Old Post")
        # Creating a like in the past
        old_like = Like.objects.create(user=self.bob, content_type=self.post_ct, object_id=p2.id)
        # Manually force the timestamp to be old (since auto_now_add=True sets it to NOW initially)
        Like.objects.filter(id=old_like.id).update(created_at=yesterday)

        # ---------------------------------------------------------
        # Execution & Assertion
        # ---------------------------------------------------------
        leaderboard = get_daily_leaderboard()
        
        # Expected: 
        # 1. Alice (5 pts)
        # 2. Bob (2 pts)
        # Charlie should not be on the list (0 pts) OR be last if we returned all (but we filter > 0 usually)
        
        # Convert to a dict for easy lookup: {username: score}
        scores = {entry['username']: entry['total_karma'] for entry in leaderboard}
        
        self.assertEqual(scores.get('alice'), 5, "Alice should have 5 points from 1 Post Like")
        self.assertEqual(scores.get('bob'), 2, "Bob should have 2 points from 2 Comment Likes")
        self.assertTrue('charlie' not in scores or scores['charlie'] == 0, "Charlie should have 0 points (Old likes ignored)")

