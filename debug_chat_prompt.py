import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import ChatMessage, VideoSummary, UserProfile
from django.contrib.auth.models import User

# Get the first user
user = User.objects.first()

# Same logic from views.py
history = ChatMessage.objects.filter(user=user).order_by('-timestamp')[:3]
context_history = []
for h in reversed(history):
    context_history.append(f"User: {h.message}")
    context_history.append(f"AI: {h.response}")

summary_text = ""
summaries = VideoSummary.objects.filter(user=user, status='COMPLETED').order_by('-created_at')[:1]
if summaries.exists():
    s = summaries[0]
    summary_text = f"Title: {s.video_title}\nSummary: {s.summary}"

prompt = "System: You are an AI assistant for VidGist, an intelligent video summarizer. "
prompt += "Answer the following question based strictly on the provided video context. "
prompt += "Stay helpful, concise, and accurate.\n\n"

if summary_text:
    prompt += f"Video Context:\n{summary_text}\n\n"

if context_history:
    prompt += "Conversation History:\n"
    for turn in context_history:
        prompt += f"{turn}\n"
    prompt += "\n"
    
user_input = "who is lakshmi?"
prompt += f"Question: {user_input}\n"
prompt += "Answer:"

with open("prompt_output.txt", "w", encoding="utf-8") as f:
    f.write("---- EXACT PROMPT ----\n")
    f.write(prompt + "\n")
    f.write("----------------------\n")
