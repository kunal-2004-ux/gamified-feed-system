from rest_framework import serializers
from .models import Post
from .services import build_comment_tree

class PostDetailSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')
    comments = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'author', 'content', 'like_count', 'created_at', 'comments']

    def get_comments(self, obj):
        # Efficiently build the tree from the pre-fetched list attached in the View
        if hasattr(obj, 'prefetched_comments'):
            return build_comment_tree(obj.prefetched_comments)
        
        # Fallback (safety only, normally not used by retrieve view)
        return []
