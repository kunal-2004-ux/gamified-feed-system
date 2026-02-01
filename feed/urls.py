from django.urls import path
from .views import PostRetrieveView, LikeCreateView, LeaderboardView, PostListView

urlpatterns = [
    path('posts/', PostListView.as_view(), name='post-list'),
    path('posts/<int:pk>/', PostRetrieveView.as_view(), name='post-detail'),
    path('like/', LikeCreateView.as_view(), name='like-create'),
    path('leaderboard/', LeaderboardView.as_view(), name='leaderboard'),
]
