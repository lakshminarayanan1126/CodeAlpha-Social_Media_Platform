from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from social.models import Profile, Post, PostImage, Comment, Like, Follow, Notification, Message

class Command(BaseCommand):
    help = 'Seeds the database with realistic initial demo data.'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing data...')
        
        # Clear existing models (keep User but recreate profiles clean)
        Message.objects.all().delete()
        Notification.objects.all().delete()
        Like.objects.all().delete()
        Comment.objects.all().delete()
        PostImage.objects.all().delete()
        Post.objects.all().delete()
        Follow.objects.all().delete()
        
        # Keep superusers if they exist, else clean standard users
        User.objects.filter(is_superuser=False).delete()
        
        self.stdout.write('Creating users...')

        # 1. Create Superuser (Admin) if not exists
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            admin_user.first_name = "Platform"
            admin_user.last_name = "Admin"
            admin_user.save()
            
            # Update Admin Profile
            admin_prof = admin_user.profile
            admin_prof.bio = "Platform administrator dashboard controller. 🛠️"
            admin_prof.avatar_url = "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?auto=format&fit=crop&w=150&h=150&q=80"
            admin_prof.cover_url = "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=800&h=300&q=80"
            admin_prof.save()
            self.stdout.write('Created superuser: admin / admin123')

        # 2. Create Standard Demo Users
        users_data = [
            {
                'username': 'john_doe',
                'first_name': 'John',
                'last_name': 'Doe',
                'email': 'john@example.com',
                'bio': 'Travel Blogger & Photographer. Living life out of a backpack! 🎒✈️',
                'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=150&h=150&q=80',
                'cover': 'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=800&h=300&q=80'
            },
            {
                'username': 'sarah_connor',
                'first_name': 'Sarah',
                'last_name': 'Connor',
                'email': 'sarah@example.com',
                'bio': 'Fitness trainer | Health advocate. No fate but what we make. 💪🏋️‍♀️',
                'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=150&h=150&q=80',
                'cover': 'https://images.unsplash.com/photo-1517838277536-f5f99be501cd?auto=format&fit=crop&w=800&h=300&q=80'
            },
            {
                'username': 'tech_guru',
                'first_name': 'Alex',
                'last_name': 'Tech',
                'email': 'alex@example.com',
                'bio': 'Software Engineer. Building beautiful things with Django & JavaScript. 💻✨',
                'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=150&h=150&q=80',
                'cover': 'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=800&h=300&q=80'
            },
            {
                'username': 'nature_lover',
                'first_name': 'Emma',
                'last_name': 'Green',
                'email': 'emma@example.com',
                'bio': 'Plant mom 🌿 | Hiker | Nature photographer. Exploring green spaces.',
                'avatar': 'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?auto=format&fit=crop&w=150&h=150&q=80',
                'cover': 'https://images.unsplash.com/photo-1447752875215-b2761acb3c5d?auto=format&fit=crop&w=800&h=300&q=80'
            }
        ]

        created_users = {}
        for ud in users_data:
            user = User.objects.create_user(ud['username'], ud['email'], 'demo1234')
            user.first_name = ud['first_name']
            user.last_name = ud['last_name']
            user.save()
            
            # Profile is auto-created by signals, let's load and update fields
            profile = user.profile
            profile.bio = ud['bio']
            profile.avatar_url = ud['avatar']
            profile.cover_url = ud['cover']
            profile.save()
            
            created_users[ud['username']] = user
            self.stdout.write(f"Created user: @{ud['username']} / demo1234")

        # 3. Create Posts
        self.stdout.write('Creating posts and uploading images...')
        
        # Post 1: John Doe Travel Post (Multiple Images)
        p1 = Post.objects.create(
            author=created_users['john_doe'],
            caption="Wandering through the gorgeous Alps this morning. Nature never ceases to amaze me! 🏔️✨ #travel #photography #nature"
        )
        PostImage.objects.create(
            post=p1,
            image_url="https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=800&h=500&q=80"
        )
        PostImage.objects.create(
            post=p1,
            image_url="https://images.unsplash.com/photo-1454496522488-7a8e488e8606?auto=format&fit=crop&w=800&h=500&q=80"
        )

        # Post 2: Tech Guru Coding Post (Single Image)
        p2 = Post.objects.create(
            author=created_users['tech_guru'],
            caption="Late night workspace vibes. Cranking out some clean Django models and full-stack modules. 💻🔥 #webdev #django #coding"
        )
        PostImage.objects.create(
            post=p2,
            image_url="https://images.unsplash.com/photo-1587620962725-abab7fe55159?auto=format&fit=crop&w=800&h=500&q=80"
        )

        # Post 3: Nature Lover Forest Post (Single Image)
        p3 = Post.objects.create(
            author=created_users['nature_lover'],
            caption="Getting lost in the deep green quiet. Find a trail and take a deep breath. 🌲🚶‍♀️ #nature #forest #peace"
        )
        PostImage.objects.create(
            post=p3,
            image_url="https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=800&h=500&q=80"
        )

        # Post 4: Sarah Connor Gym Post (Text Only)
        p4 = Post.objects.create(
            author=created_users['sarah_connor'],
            caption="Sweat. Smile. Re-run. Your only competition is the person you were yesterday. Push past your limits! 🏋️‍♀️🦾 #fitness #gym #lifestyle"
        )

        # 4. Create Follows
        self.stdout.write('Connecting follow relationships...')
        # John follows Sarah and Tech Guru
        Follow.objects.create(follower=created_users['john_doe'], following=created_users['sarah_connor'])
        Follow.objects.create(follower=created_users['john_doe'], following=created_users['tech_guru'])
        
        # Sarah follows John and Nature Lover
        Follow.objects.create(follower=created_users['sarah_connor'], following=created_users['john_doe'])
        Follow.objects.create(follower=created_users['sarah_connor'], following=created_users['nature_lover'])
        
        # Tech Guru follows everyone
        Follow.objects.create(follower=created_users['tech_guru'], following=created_users['john_doe'])
        Follow.objects.create(follower=created_users['tech_guru'], following=created_users['sarah_connor'])
        Follow.objects.create(follower=created_users['tech_guru'], following=created_users['nature_lover'])

        # 5. Create Likes
        self.stdout.write('Adding post likes...')
        Like.objects.create(post=p1, user=created_users['sarah_connor'])
        Like.objects.create(post=p1, user=created_users['tech_guru'])
        Like.objects.create(post=p2, user=created_users['john_doe'])
        Like.objects.create(post=p3, user=created_users['john_doe'])
        Like.objects.create(post=p4, user=created_users['tech_guru'])

        # 6. Create Comments
        self.stdout.write('Adding post comments...')
        Comment.objects.create(post=p1, author=created_users['tech_guru'], text="Stunning capture John! Which lens did you use?")
        Comment.objects.create(post=p1, author=created_users['sarah_connor'], text="Wow, makes me want to go hiking right now!")
        Comment.objects.create(post=p2, author=created_users['john_doe'], text="That code setup looks super clean, Alex!")
        Comment.objects.create(post=p4, author=created_users['tech_guru'], text="No excuses! Keep grinding Sarah.")

        # 7. Create Notifications
        self.stdout.write('Generating initial notifications...')
        Notification.objects.create(
            recipient=created_users['john_doe'],
            sender=created_users['tech_guru'],
            notification_type='comment',
            post=p1,
            text='commented: "Stunning capture John! Which lens..."'
        )
        Notification.objects.create(
            recipient=created_users['john_doe'],
            sender=created_users['sarah_connor'],
            notification_type='like',
            post=p1,
            text='liked your post'
        )
        Notification.objects.create(
            recipient=created_users['sarah_connor'],
            sender=created_users['tech_guru'],
            notification_type='follow',
            text='started following you'
        )

        # 8. Create Messages (Conversation between John and Tech Guru)
        self.stdout.write('Seeding chat messages...')
        Message.objects.create(
            sender=created_users['john_doe'],
            receiver=created_users['tech_guru'],
            text="Hey Alex! Are you going to the coding meetup tomorrow?"
        )
        Message.objects.create(
            sender=created_users['tech_guru'],
            receiver=created_users['john_doe'],
            text="Hey John! Yes, absolutely. I plan to present my new Django project there."
        )
        Message.objects.create(
            sender=created_users['john_doe'],
            receiver=created_users['tech_guru'],
            text="Awesome! I'd love to check it out. Let's grab a coffee beforehand."
        )
        # Unread message
        Message.objects.create(
            sender=created_users['tech_guru'],
            receiver=created_users['john_doe'],
            text="Sounds like a plan. Let's meet at 10 AM!",
            is_read=False
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with premium social media data!'))
