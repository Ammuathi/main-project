from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.conf import settings
import os
import threading
import yt_dlp
import traceback
from .forms import UserSignupForm, UserProfileForm
from .models import UserProfile, VideoSummary, ChatMessage
from .utils import render_to_pdf
from ml.transcriber import get_transcriber
from ml.summarizer import get_summarizer
from ml.chatbot_model import get_chatbot
from static_ffmpeg import add_paths as ffmpeg_add_paths

# Ensure ffmpeg is available in the PATH for this process
ffmpeg_add_paths()

def home_view(request):
    return render(request, 'home.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            password = form.cleaned_data.get('password')
            user.set_password(password)
            user.save()
            UserProfile.objects.get_or_create(user=user)
            auth_login(request, user)
            return redirect('home')
    else:
        form = UserSignupForm()
    return render(request, 'registration/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'profile.html', {'form': form, 'profile': profile})

def process_video_stt(summary_id):
    """
    Actual video processing using yt-dlp for downloading and Whisper for STT.
    Then calls the integrated ML summarizer.
    """
    summary_obj = VideoSummary.objects.get(id=summary_id)
    url = summary_obj.youtube_url
    
    # Create temp directory for audio
    audio_dir = os.path.join(settings.MEDIA_ROOT, 'temp_audio')
    os.makedirs(audio_dir, exist_ok=True)
    temp_file_base = os.path.join(audio_dir, f"temp_{summary_id}")
    
    try:
        print(f"Starting processing for video: {url}")
        # 1. Download Audio & Metadata
        ydl_opts = {
            'format': 'm4a/bestaudio/best',
            'outtmpl': temp_file_base + '.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': False, # Increased verbosity for debugging
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Downloading audio...")
            info = ydl.extract_info(url, download=True)
            summary_obj.video_title = info.get('title', 'Unknown YouTube Video')
            summary_obj.save()
            actual_audio_path = temp_file_base + '.mp3'
        
        if not os.path.exists(actual_audio_path):
            raise Exception(f"Audio file not found at {actual_audio_path} after download.")

        # 2. Transcribe
        print("Starting transcription...")
        transcriber = get_transcriber()
        transcript = transcriber.transcribe(actual_audio_path)
        summary_obj.transcript = transcript
        summary_obj.status = 'TRANSCRIPT_DONE'
        summary_obj.save()
        
        # 3. Summarize
        print("Starting summarization...")
        summarizer = get_summarizer()
        summary_text = summarizer.generate_summary(transcript)
        summary_obj.summary = summary_text
        summary_obj.status = 'COMPLETED'
        summary_obj.save()
        print(f"Processing completed for: {summary_obj.video_title}")
        
        # Cleanup
        if os.path.exists(actual_audio_path):
            os.remove(actual_audio_path)
            
    except Exception as e:
        print(f"CRITICAL ERROR in process_video_stt: {str(e)}")
        traceback.print_exc()
        summary_obj.status = 'ERROR'
        summary_obj.summary = f"Error during processing: {str(e)}"
        summary_obj.save()


@login_required
def create_summary_view(request):
    if request.method == 'POST':
        youtube_url = request.POST.get('youtube_url')
        if youtube_url:
            summary = VideoSummary.objects.create(
                user=request.user,
                youtube_url=youtube_url,
                status='PROCESSING'
            )
            # Run in background to prevent browser timeouts
            thread = threading.Thread(target=process_video_stt, args=(summary.id,))
            thread.start()
            return redirect('my_summaries')
    return render(request, 'create_summary.html')


@login_required
def retry_summary_view(request, summary_id):
    summary = get_object_or_404(VideoSummary, id=summary_id, user=request.user)
    summary.status = 'PROCESSING'
    summary.save()
    
    # Re-run in background
    thread = threading.Thread(target=process_video_stt, args=(summary.id,))
    thread.start()
    messages.success(request, f"Processing restarted for: {summary.video_title or 'Video'}")
    return redirect('my_summaries')

@login_required
def view_summary_detail(request, summary_id):
    summary = get_object_or_404(VideoSummary, id=summary_id, user=request.user)
    return render(request, 'summary_detail.html', {'summary': summary})

@login_required
def export_summary_pdf(request, summary_id):
    summary = get_object_or_404(VideoSummary, id=summary_id, user=request.user)
    data = {
        'summary': summary,
    }
    pdf = render_to_pdf('pdf_template.html', data)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"Summary_{summary_id}.pdf"
        content = f"inline; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Error generating PDF", status=400)

@login_required
def my_summaries_view(request):
    summaries = VideoSummary.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_summaries.html', {'summaries': summaries})

@login_required
def delete_my_summary(request, summary_id):
    summary = get_object_or_404(VideoSummary, id=summary_id, user=request.user)
    if request.method == 'POST':
        summary.delete()
        messages.success(request, f"Summary deleted successfully.")
    return redirect('my_summaries')


@login_required
def chatbot_view(request):
    if request.method == 'POST':
        user_message = request.POST.get('message')
        if user_message:
            # Interleave history for T5
            history = ChatMessage.objects.filter(user=request.user).order_by('-timestamp')[:3]
            context_history = []
            for h in reversed(history):
                context_history.append(f"User: {h.message}")
                context_history.append(f"AI: {h.response}")

            # Always fetch latest summary for context
            summary_text = ""
            summaries = VideoSummary.objects.filter(user=request.user, status='COMPLETED').order_by('-created_at')[:1]
            if summaries.exists():
                s = summaries[0]
                summary_text = f"Title: {s.video_title}\nSummary: {s.summary}"
            
            try:
                chatbot = get_chatbot()
                bot_response = chatbot.get_response(
                    user_input=user_message, 
                    history_context=context_history if context_history else None,
                    context_text=summary_text
                )
                
                # Save to DB
                ChatMessage.objects.create(
                    user=request.user,
                    message=user_message,
                    response=bot_response
                )
                return JsonResponse({'status': 'success', 'response': bot_response})
            except Exception as e:
                import traceback
                print(f"Chatbot Error: {str(e)}")
                traceback.print_exc()
                return JsonResponse({'status': 'error', 'response': f"AI Error: {str(e)}"}, status=500)
    
    chat_history = ChatMessage.objects.filter(user=request.user).order_by('timestamp')
    return render(request, 'chatbot.html', {'chat_history': chat_history})
