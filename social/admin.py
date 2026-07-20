from django.contrib import admin
from .models import Profile, Post, PostImage, Comment, Like, Follow, Notification, Message

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio', 'followers_count', 'following_count')
    search_fields = ('user__username', 'bio')


class PostImageInline(admin.TabularInline):
    model = PostImage
    extra = 1


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('author', 'caption_excerpt', 'likes_count', 'comments_count', 'created_at')
    search_fields = ('author__username', 'caption', 'hashtags')
    list_filter = ('created_at',)
    inlines = [PostImageInline]

    def caption_excerpt(self, obj):
        return obj.caption[:50]
    caption_excerpt.short_description = 'Caption'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'text_excerpt', 'created_at')
    search_fields = ('author__username', 'text')
    list_filter = ('created_at',)

    def text_excerpt(self, obj):
        return obj.text[:50]
    text_excerpt.short_description = 'Comment Text'


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ('follower', 'following', 'created_at')
    list_filter = ('created_at',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'sender', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'sender__username', 'text')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'text_excerpt', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__username', 'receiver__username', 'text')

    def text_excerpt(self, obj):
        return obj.text[:50]
    text_excerpt.short_description = 'Message Content'
