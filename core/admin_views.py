from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from .models import UserProfile, VideoSummary, ChatMessage
from django.db.models import Count

def staff_check(user):
    return user.is_staff or user.is_superuser

@user_passes_test(staff_check, login_url='login')
def admin_dashboard(request):
    data = {
        'total_users': User.objects.count(),
        'total_summaries': VideoSummary.objects.count(),
        'total_chats': ChatMessage.objects.count(),
        'recent_summaries': VideoSummary.objects.all().order_by('-created_at')[:5],
        'recent_users': User.objects.all().order_by('-date_joined')[:5],
    }
    return render(request, 'admin/dashboard.html', data)

@user_passes_test(staff_check, login_url='login')
def admin_users(request):
    users = User.objects.all().select_related('userprofile').order_by('-date_joined')
    return render(request, 'admin/users.html', {'users': users})

@user_passes_test(staff_check, login_url='login')
def toggle_user_status(request, user_id):
    user = User.objects.get(id=user_id)
    user.is_active = not user.is_active
    user.save()
    return redirect('admin_users')

@user_passes_test(staff_check, login_url='login')
def soft_delete_user(request, user_id):
    user = User.objects.get(id=user_id)
    profile = user.userprofile
    profile.is_deleted = True
    profile.save()
    user.is_active = False # Deactivate on soft delete
    user.save()
    return redirect('admin_users')

@user_passes_test(staff_check, login_url='login')
def admin_summaries(request):
    summaries = VideoSummary.objects.all().select_related('user').order_with_respect_to('created_at') # Standard order
    summaries = VideoSummary.objects.all().order_by('-created_at')
    return render(request, 'admin/summaries.html', {'summaries': summaries})

@user_passes_test(staff_check, login_url='login')
def delete_summary(request, summary_id):
    summary = VideoSummary.objects.get(id=summary_id)
    summary.delete()
    return redirect('admin_summaries')

@user_passes_test(staff_check, login_url='login')
def admin_chats(request):
    chats = ChatMessage.objects.all().select_related('user').order_by('-timestamp')
    return render(request, 'admin/chats.html', {'chats': chats})
