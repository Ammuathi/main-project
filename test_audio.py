import os
import yt_dlp
import whisper
import traceback
from static_ffmpeg import add_paths as ffmpeg_add_paths

ffmpeg_add_paths()

def test_transcription(url):
    temp_file_base = 'test_audio_temp'
    
    try:
        print(f"Starting processing for video: {url}")
        ydl_opts = {
            'format': 'm4a/bestaudio/best',
            'outtmpl': temp_file_base + '.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Downloading audio...")
            info = ydl.extract_info(url, download=True)
            actual_audio_path = temp_file_base + '.mp3'
        
        print(f"Audio downloaded to {actual_audio_path}. Size: {os.path.getsize(actual_audio_path)} bytes")
        
        print("Loading Whisper model...")
        model = whisper.load_model("base")
        print("Starting transcription...")
        result = model.transcribe(actual_audio_path)
        print("Transcription successful:")
        print(result['text'][:200] + "...")
        
    except Exception as e:
        print(f"CRITICAL ERROR: {str(e)}")
        traceback.print_exc()

if __name__ == "__main__":
    # URL from the screenshot
    test_url = "https://youtu.be/SbO8N_tD1ic"
    test_transcription(test_url)
