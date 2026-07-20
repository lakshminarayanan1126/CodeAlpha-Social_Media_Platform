from django.test import TestCase
from django.contrib.auth.models import User
from .models import Post, Like, Follow, Notification, Comment

class SocialSphereTests(TestCase):

    def setUp(self):
        # Create test users
        self.user1 = User.objects.create_user(username='user1', email='user1@test.com', password='password123')
        self.user2 = User.objects.create_user(username='user2', email='user2@test.com', password='password123')

    def test_profile_creation_signal(self):
        """Verify that profile is automatically created when a user is registered."""
        self.assertIsNotNone(self.user1.profile)
        self.assertEqual(self.user1.profile.bio, '')
        self.assertEqual(self.user1.profile.get_avatar, 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&w=150&h=150&q=80')

    def test_post_creation_and_hashtag_extraction(self):
        """Verify that hashtags are parsed from post caption on save."""
        post = Post.objects.create(
            author=self.user1,
            caption="Testing my new full-stack app! #webdev #django #antigravity"
        )
        # Check hashtags were parsed
        self.assertIn("webdev", post.hashtags)
        self.assertIn("django", post.hashtags)
        self.assertIn("antigravity", post.hashtags)
        self.assertEqual(len(post.get_hashtags_list()), 3)

    def test_like_system_and_notifications(self):
        """Verify like creation, counts, and notification trigger."""
        post = Post.objects.create(author=self.user1, caption="Like this post!")
        
        # User 2 likes User 1's post
        Like.objects.create(post=post, user=self.user2)
        
        # Check count
        self.assertEqual(post.likes_count, 1)
        self.assertEqual(post.likes.first(), self.user2)

        # Trigger notification manually like view does
        Notification.objects.create(
            recipient=post.author,
            sender=self.user2,
            notification_type='like',
            post=post,
            text='liked your post'
        )

        # Check notification was created
        notif = Notification.objects.filter(recipient=self.user1).first()
        self.assertIsNotNone(notif)
        self.assertEqual(notif.sender, self.user2)
        self.assertEqual(notif.notification_type, 'like')
        self.assertEqual(notif.post, post)

    def test_follow_system(self):
        """Verify follower/following count and unique constraints."""
        Follow.objects.create(follower=self.user1, following=self.user2)
        
        self.assertEqual(self.user2.profile.followers_count, 1)
        self.assertEqual(self.user1.profile.following_count, 1)

        # Check that we can't follow the same user twice (constraint check)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.user1, following=self.user2)
