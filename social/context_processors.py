from .models import Notification, Message

def notification_count(request):
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(recipient=request.user, is_read=False).count()
        # Find distinct senders who have sent unread messages to this user
        unread_messages_count = Message.objects.filter(receiver=request.user, is_read=False).values('sender').distinct().count()
        return {
            'unread_notifications_count': unread_notifications,
            'unread_messages_count': unread_messages_count,
        }
    return {
        'unread_notifications_count': 0,
        'unread_messages_count': 0,
    }
