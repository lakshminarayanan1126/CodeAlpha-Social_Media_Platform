import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.db.models import Q, Count
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

from .models import Profile, Post, PostImage, Comment, Like, Follow, Notification, Message
from .forms import LoginForm, SignUpForm, ProfileForm, PostForm, CommentForm

# --- Authentication Views ---

def register_view(request):
    if request.user.is_authenticated:
        return redirect('feed')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to SocialSphere, @{user.username}!")
            return redirect('feed')
    else:
        form = SignUpForm()
    return render(request, 'social/auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('feed')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, @{user.username}!")
            return redirect('feed')
    else:
        form = LoginForm()
    return render(request, 'social/auth/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        try:
            user = User.objects.get(email=email)
            if not new_password or new_password != confirm_password:
                messages.error(request, "Passwords must match and cannot be empty.")
            else:
                user.set_password(new_password)
                user.save()
                # Update session to keep user logged out/in cleanly
                messages.success(request, "Password reset successfully. Please log in.")
                return redirect('login')
        except User.DoesNotExist:
            messages.error(request, "No user found with that email address.")
            
    return render(request, 'social/auth/forgot_password.html')


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile', username=user.username)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'social/auth/change_password.html', {'form': form})


# --- Home Feed & Timeline ---

@login_required
def feed_view(request):
    # Fetch posts along with authors, profiles, images, comments and likes counts
    posts_list = Post.objects.all().prefetch_related('images', 'likes', 'comments').select_related('author__profile')
    
    # Paginate posts for infinite scroll (5 posts per page)
    paginator = Paginator(posts_list, 5)
    page_number = request.GET.get('page', 1)
    posts = paginator.get_page(page_number)
    
    # If AJAX request, return only the post card list partial
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/post_list_partial.html', {'posts': posts})
    
    # Get suggested users (not the current user and not currently followed)
    followed_users = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
    suggested_users = User.objects.exclude(
        id=request.user.id
    ).exclude(
        id__in=followed_users
    )[:5]
    
    # Trending Hashtags (Mock aggregation or real from post model)
    # We can fetch hashtags and parse them, but for sidebar we can mock or do real counting:
    trending_hashtags = [
        {'name': 'photography', 'count': 42},
        {'name': 'webdev', 'count': 28},
        {'name': 'nature', 'count': 19},
        {'name': 'explore', 'count': 15},
        {'name': 'django', 'count': 11},
    ]

    # Latest Activity (mock notifications or activities from followed users)
    recent_activities = Notification.objects.filter(recipient=request.user)[:5]
    
    form = PostForm()
    comment_form = CommentForm()

    context = {
        'posts': posts,
        'suggested_users': suggested_users,
        'trending_hashtags': trending_hashtags,
        'recent_activities': recent_activities,
        'form': form,
        'comment_form': comment_form,
    }
    return render(request, 'social/feed.html', context)


# --- Create, Edit & Delete Post ---

@login_required
@require_POST
def create_post_view(request):
    form = PostForm(request.POST)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        
        # Handle multiple file uploads
        files = request.FILES.getlist('images')
        for f in files:
            PostImage.objects.create(post=post, image=f)
            
        messages.success(request, "Post shared successfully!")
    else:
        messages.error(request, "Unable to share post. Invalid content.")
        
    return redirect('feed')


@login_required
def edit_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('post_detail', post_id=post.id)
    else:
        form = PostForm(instance=post)
    return render(request, 'social/edit_post.html', {'form': form, 'post': post})


@login_required
def delete_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    # Check authorization (post author or staff/admin)
    if post.author == request.user or request.user.is_staff:
        post.delete()
        messages.success(request, "Post deleted successfully.")
    else:
        messages.error(request, "You are not authorized to delete this post.")
    return redirect('feed')


@login_required
def post_detail_view(request, post_id):
    post = get_object_or_404(Post.objects.prefetch_related('images', 'comments__author__profile', 'likes'), id=post_id)
    comment_form = CommentForm()
    return render(request, 'social/post_detail.html', {'post': post, 'comment_form': comment_form})


# --- Like and Save Actions (AJAX) ---

@login_required
@require_POST
def toggle_like_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like_obj = Like.objects.filter(post=post, user=request.user)
    
    if like_obj.exists():
        like_obj.delete()
        liked = False
    else:
        Like.objects.create(post=post, user=request.user)
        liked = True
        # Send Notification (if not liking own post)
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='like',
                post=post,
                text='liked your post'
            )
            
    return JsonResponse({
        'liked': liked,
        'likes_count': post.likes.count()
    })


@login_required
@require_POST
def toggle_save_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    profile = request.user.profile
    
    if profile.saved_posts.filter(id=post.id).exists():
        profile.saved_posts.remove(post)
        saved = False
    else:
        profile.saved_posts.add(post)
        saved = True
        
    return JsonResponse({
        'saved': saved
    })


# --- Comments System (AJAX-supported) ---

@login_required
@require_POST
def add_comment_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        
        # Send Notification (if not commenting own post)
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='comment',
                post=post,
                text=f'commented: "{comment.text[:30]}..."'
            )
            
        # Return AJAX response
        return JsonResponse({
            'success': True,
            'comment_id': comment.id,
            'author': comment.author.username,
            'avatar_url': comment.author.profile.get_avatar,
            'text': comment.text,
            'created_at': comment.created_at.strftime('%b %d, %Y, %I:%M %p'),
            'comments_count': post.comments.count(),
            'can_delete': True
        })
        
    return JsonResponse({'success': False, 'errors': form.errors})


@login_required
def delete_comment_view(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post_id = comment.post.id
    # Can delete if comment writer or post author
    if comment.author == request.user or comment.post.author == request.user or request.user.is_staff:
        comment.delete()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'comments_count': Post.objects.get(id=post_id).comments.count()})
        messages.success(request, "Comment deleted.")
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        messages.error(request, "Unauthorized request.")
        
    return redirect('post_detail', post_id=post_id)


# --- Follow System (AJAX-supported) ---

@login_required
@require_POST
def toggle_follow_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({'success': False, 'error': 'You cannot follow yourself.'})
        
    follow_obj = Follow.objects.filter(follower=request.user, following=target_user)
    if follow_obj.exists():
        follow_obj.delete()
        following = False
    else:
        Follow.objects.create(follower=request.user, following=target_user)
        following = True
        # Send Notification
        Notification.objects.create(
            recipient=target_user,
            sender=request.user,
            notification_type='follow',
            text='started following you'
        )
        
    return JsonResponse({
        'success': True,
        'following': following,
        'followers_count': target_user.followers.count(),
        'following_count': target_user.following.count(),
    })


# --- Profile Views ---

def profile_view(request, username):
    user = get_object_or_404(User.objects.prefetch_related('posts__images', 'profile'), username=username)
    profile = user.profile
    posts = user.posts.all()
    saved_posts = profile.saved_posts.all().prefetch_related('images', 'author__profile')
    
    # Check follow status
    is_following = False
    if request.user.is_authenticated and request.user != user:
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()
        
    # Get followers & following lists
    followers = User.objects.filter(following__following=user).select_related('profile')
    following = User.objects.filter(followers__follower=user).select_related('profile')

    context = {
        'profile_user': user,
        'profile': profile,
        'posts': posts,
        'saved_posts': saved_posts,
        'is_following': is_following,
        'followers': followers,
        'following': following,
    }
    return render(request, 'social/profile.html', context)


@login_required
def edit_profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'social/edit_profile.html', {'form': form})


# --- Search View ---

@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    users_results = []
    posts_results = []
    
    if query:
        if query.startswith('#'):
            # Hashtag search
            hashtag = query[1:]
            posts_results = Post.objects.filter(hashtags__icontains=hashtag).prefetch_related('images', 'author__profile')
        else:
            # Multi-word user search and posts text search
            users_results = User.objects.filter(
                Q(username__icontains=query) | Q(first_name__icontains=query) | Q(last_name__icontains=query)
            ).select_related('profile')
            
            posts_results = Post.objects.filter(
                Q(caption__icontains=query) | Q(hashtags__icontains=query)
            ).prefetch_related('images', 'author__profile')
            
    context = {
        'query': query,
        'users_results': users_results,
        'posts_results': posts_results,
    }
    return render(request, 'social/search.html', context)


# --- Notifications System ---

@login_required
def notifications_view(request):
    # Fetch user's notifications and mark all as read
    notifications = Notification.objects.filter(recipient=request.user).select_related('sender__profile', 'post')
    notifications.update(is_read=True)
    return render(request, 'social/notifications.html', {'notifications_list': notifications})


@login_required
@require_POST
def clear_notifications_view(request):
    Notification.objects.filter(recipient=request.user).delete()
    messages.success(request, "All notifications cleared.")
    return redirect('notifications')


# --- Private Chat & Messaging (AJAX) ---

@login_required
def messages_view(request):
    # Find all users current user has messages with
    msgs = Message.objects.filter(Q(sender=request.user) | Q(receiver=request.user))
    chat_users_ids = set()
    for m in msgs:
        if m.sender != request.user:
            chat_users_ids.add(m.sender.id)
        if m.receiver != request.user:
            chat_users_ids.add(m.receiver.id)
            
    chat_users = User.objects.filter(id__in=chat_users_ids).select_related('profile')
    
    # Active conversation
    active_chat_user = None
    chat_messages = []
    active_user_id = request.GET.get('user_id')
    
    if active_user_id:
        active_chat_user = get_object_or_404(User, id=active_user_id)
        # Fetch thread
        chat_messages = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=active_chat_user)) |
            (Q(sender=active_chat_user) & Q(receiver=request.user))
        ).order_by('created_at').select_related('sender__profile')
        
        # Mark unread messages from this user as read
        Message.objects.filter(sender=active_chat_user, receiver=request.user, is_read=False).update(is_read=True)
    elif chat_users.exists():
        # Default to first thread user if no active user specified
        active_chat_user = chat_users.first()
        chat_messages = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=active_chat_user)) |
            (Q(sender=active_chat_user) & Q(receiver=request.user))
        ).order_by('created_at').select_related('sender__profile')
        
        Message.objects.filter(sender=active_chat_user, receiver=request.user, is_read=False).update(is_read=True)
        
    context = {
        'chat_users': chat_users,
        'active_chat_user': active_chat_user,
        'chat_messages': chat_messages,
    }
    return render(request, 'social/messages.html', context)


@login_required
@require_POST
def send_message_view(request):
    try:
        data = json.loads(request.body)
        receiver_id = data.get('receiver_id')
        text = data.get('text', '').strip()
    except json.JSONDecodeError:
        receiver_id = request.POST.get('receiver_id')
        text = request.POST.get('text', '').strip()

    if not receiver_id or not text:
        return JsonResponse({'success': False, 'error': 'Missing recipient or text.'})
        
    receiver = get_object_or_404(User, id=receiver_id)
    message = Message.objects.create(sender=request.user, receiver=receiver, text=text)
    
    # Create notification for new message
    Notification.objects.create(
        recipient=receiver,
        sender=request.user,
        notification_type='message',
        text='sent you a message'
    )
    
    return JsonResponse({
        'success': True,
        'message_id': message.id,
        'sender': message.sender.username,
        'avatar_url': message.sender.profile.get_avatar,
        'text': message.text,
        'created_at': message.created_at.strftime('%I:%M %p')
    })


@login_required
def get_messages_view(request, user_id):
    """AJAX endpoint for polling new messages in active thread."""
    chat_partner = get_object_or_404(User, id=user_id)
    
    # Fetch all unread messages from chat partner to current user
    new_messages = Message.objects.filter(
        sender=chat_partner,
        receiver=request.user,
        is_read=False
    ).order_by('created_at')
    
    # Format messages and mark as read
    data = []
    for m in new_messages:
        data.append({
            'id': m.id,
            'sender': m.sender.username,
            'avatar_url': m.sender.profile.get_avatar,
            'text': m.text,
            'created_at': m.created_at.strftime('%I:%M %p')
        })
    new_messages.update(is_read=True)
    
    return JsonResponse({'messages': data})


# --- Custom Premium Admin Panel ---

@user_passes_test(lambda u: u.is_staff)
def admin_dashboard_view(request):
    # Calculations for stats
    users_count = User.objects.count()
    posts_count = Post.objects.count()
    likes_count = Like.objects.count()
    comments_count = Comment.objects.count()
    
    # Top active users based on post count
    top_users = User.objects.annotate(posts_cnt=Count('posts')).order_by('-posts_cnt')[:5]
    
    # Recent users
    recent_users = User.objects.order_by('-date_joined')[:5]
    
    # Custom dashboard mock reports (reports on posts with flagged or high comment ratios)
    flagged_posts = Post.objects.annotate(comments_cnt=Count('comments')).filter(comments_cnt__gt=5)[:5]
    
    context = {
        'users_count': users_count,
        'posts_count': posts_count,
        'likes_count': likes_count,
        'comments_count': comments_count,
        'top_users': top_users,
        'recent_users': recent_users,
        'flagged_posts': flagged_posts
    }
    return render(request, 'social/admin_dashboard.html', context)
