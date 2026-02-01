from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError

class Post(models.Model):
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='posts'
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Denormalized count for read performance (requires atomic increments)
    like_count = models.PositiveIntegerField(default=0)

    class Meta:
        indexes = [
            # Optimizes "Recent Posts" feed queries
            models.Index(fields=['-created_at']), 
        ]

    def __str__(self):
        return f"Post by {self.author.username} at {self.created_at}"


class Comment(models.Model):
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='comments'
    )
    # Adjacency List pattern for tree structure
    parent = models.ForeignKey(
        'self', 
        null=True, 
        blank=True, 
        on_delete=models.CASCADE, 
        related_name='replies'
    )
    # OPTIMIZATION: 'root_post' allows fetching an entire comment tree 
    # in O(1) queries (e.g. Filter root_post=X) avoiding recursive DB hits.
    root_post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='comments'
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Denormalized count
    like_count = models.PositiveIntegerField(default=0)

    class Meta:
        indexes = [
            # Compound index for efficient fetching of a post's comments tree
            models.Index(fields=['root_post', 'created_at']),
        ]

    def __str__(self):
        return f"Comment by {self.author.username} on {self.root_post_id}"


class Like(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='likes'
    )
    
    # Polymorphic fields (GenericForeignKey)
    content_type = models.ForeignKey(
        ContentType, 
        on_delete=models.CASCADE,
        related_name='likes'  # Improved readability
    )
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # CRITICAL: This is the primary filter for the "24h Leaderboard".
    # db_index=True ensures the database can efficiently slice the last 24h of data.
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        constraints = [
            # CONCURRENCY GUARD: Database-level generic unique constraint.
            # Prevents race conditions where a user might double-like an entity.
            models.UniqueConstraint(
                fields=['user', 'content_type', 'object_id'], 
                name='unique_user_like'
            )
        ]

    def clean(self):
        # NOTE: This method is NOT called automatically on save().
        # It must be invoked explicitly in the View/Serializer layer.
        valid_models = ['post', 'comment']
        if self.content_type.model not in valid_models:
            raise ValidationError("You can only like posts or comments.")
