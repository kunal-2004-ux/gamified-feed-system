from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from feed.models import Post, Comment, Like
from django.contrib.contenttypes.models import ContentType
import random

class Command(BaseCommand):
    help = 'Seeds the database with users, posts, and comments'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')
        
        # 1. Create Users
        users = []
        names = ['alice', 'bob', 'charlie', 'dave', 'eve']
        for name in names:
            user, created = User.objects.get_or_create(username=name, defaults={'email': f'{name}@example.com'})
            if created:
                user.set_password('password')
                user.save()
            users.append(user)
        
        self.stdout.write(f'Created {len(users)} users.')

        # 2. Create Posts
        posts = []
        for i in range(10):
            author = random.choice(users)
            post = Post.objects.create(
                author=author,
                content=f"This is a sample post #{i+1} by {author.username}. #backend #django"
            )
            posts.append(post)
            # Add some likes
            for u in random.sample(users, k=random.randint(0, len(users))):
                try:
                    ct = ContentType.objects.get_for_model(Post)
                    Like.objects.create(user=u, content_type=ct, object_id=post.id)
                    post.like_count += 1
                    post.save()
                except:
                    pass
        
        self.stdout.write(f'Created {len(posts)} posts.')

        # 3. Create Nested Comments
        # Structure: Post -> Comment -> Reply -> Reply
        for post in posts:
            # Top level comments
            for i in range(3):
                author = random.choice(users)
                c1 = Comment.objects.create(
                    author=author,
                    root_post=post,
                    content=f"Top level comment {i+1} on Post {post.id}."
                )
                
                # Nested Replies
                for j in range(2):
                    author2 = random.choice(users)
                    c2 = Comment.objects.create(
                        author=author2,
                        root_post=post,
                        parent=c1,
                        content=f"Reply {j+1} to Comment {c1.id}."
                    )
                    
                    # Deeply Nested
                    if random.choice([True, False]):
                        author3 = random.choice(users)
                        Comment.objects.create(
                            author=author3,
                            root_post=post,
                            parent=c2,
                            content=f"Deep reply to {c2.id}."
                        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
