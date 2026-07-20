from django.urls import path
from . import views

urlpatterns = [
    # Auth paths
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('change-password/', views.change_password_view, name='change_password'),

    # Feed paths
    path('', views.feed_view, name='feed'),

    # Post paths
    path('post/create/', views.create_post_view, name='create_post'),
    path('post/<int:post_id>/', views.post_detail_view, name='post_detail'),
    path('post/<int:post_id>/edit/', views.edit_post_view, name='edit_post'),
    path('post/<int:post_id>/delete/', views.delete_post_view, name='delete_post'),

    # Interactive AJAX paths
    path('post/<int:post_id>/like/', views.toggle_like_view, name='toggle_like'),
    path('post/<int:post_id>/save/', views.toggle_save_view, name='toggle_save'),
    path('post/<int:post_id>/comment/', views.add_comment_view, name='add_comment'),
    path('comment/<int:comment_id>/delete/', views.delete_comment_view, name='delete_comment'),
    path('user/<str:username>/follow/', views.toggle_follow_view, name='toggle_follow'),

    # Profile paths
    path('user/<str:username>/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),

    # Other systems
    path('search/', views.search_view, name='search'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/clear/', views.clear_notifications_view, name='clear_notifications'),
    
    # Message paths
    path('messages/', views.messages_view, name='messages'),
    path('messages/send/', views.send_message_view, name='send_message'),
    path('messages/get/<int:user_id>/', views.get_messages_view, name='get_messages'),

    # Admin Panel
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
]
