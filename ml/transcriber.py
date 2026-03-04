import os
import threading
import whisper
from static_ffmpeg import add_paths as ffmpeg_add_paths

# Ensure ffmpeg is available for whisper
ffmpeg_add_paths()

class VidTranscriber:
    def __init__(self, model_size="base"):
        """
        Initializes the Whisper transcriber. 
        model_size can be 'tiny', 'base', 'small', 'medium', 'large'.
        'base' is a good balance for local performance.
        """
        print(f"Loading Whisper model ({model_size})...")
        self.model = whisper.load_model(model_size)
        self.lock = threading.Lock()
        print("Whisper model loaded.")

    def transcribe(self, audio_path):
        if not os.path.exists(audio_path):
            return "Error: Audio file not found."

        try:
            print(f"Transcribing {audio_path}...")
            with self.lock:
                result = self.model.transcribe(audio_path)
            return result['text']
        except Exception as e:
            return f"Error during transcription: {str(e)}"

# Singleton instance
transcriber_instance = None

def get_transcriber():
    global transcriber_instance
    if transcriber_instance is None:
        # Defaulting to 'base' for better accuracy than 'tiny' while staying efficient
        transcriber_instance = VidTranscriber(model_size="base")
    return transcriber_instance
