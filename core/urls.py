from django.urls import path
from . import views, admin_views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('create-summary/', views.create_summary_view, name='create_summary'),
    path('my-summaries/', views.my_summaries_view, name='my_summaries'),
    path('chatbot/', views.chatbot_view, name='chatbot'),
    
    # Custom Admin Routes
    path('admin-dash/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', admin_views.admin_users, name='admin_users'),
    path('admin-users/toggle-status/<int:user_id>/', admin_views.toggle_user_status, name='toggle_user_status'),
    path('admin-users/soft-delete/<int:user_id>/', admin_views.soft_delete_user, name='soft_delete_user'),
    path('admin-summaries/', admin_views.admin_summaries, name='admin_summaries'),
    path('admin-summaries/delete/<int:summary_id>/', admin_views.delete_summary, name='delete_summary'),
    path('admin-chats/', admin_views.admin_chats, name='admin_chats'),
    path('export-pdf/<int:summary_id>/', views.export_summary_pdf, name='export_pdf'),
    path('retry-summary/<int:summary_id>/', views.retry_summary_view, name='retry_summary'),
    path('summary-detail/<int:summary_id>/', views.view_summary_detail, name='view_summary_detail'),
    path('delete-my-summary/<int:summary_id>/', views.delete_my_summary, name='delete_my_summary'),
]
