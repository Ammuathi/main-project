import os
import traceback
import threading
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

class VidSummarizer:
    def __init__(self, model_path=None):
        """
        Initializes the summarizer using FLAN-T5-base. 
        """
        self.model_name = "google/flan-t5-base"
        if model_path and os.path.exists(model_path):
            self.model_name = model_path
        
        print(f"Loading summarization model: {self.model_name}...")
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
            # Move to GPU if available
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model.to(self.device)
            self.lock = threading.Lock()
            print(f"Summarization model loaded successfully on {self.device}.")
        except Exception as e:
            print(f"CRITICAL ERROR loading summarizer model: {e}")
            traceback.print_exc()
            self.tokenizer = None
            self.model = None

    def generate_summary(self, text, max_length=150, min_length=30):
        if not self.model or not self.tokenizer:
            return "Error: Summarizer model not initialized."
        
        if not text or len(text.strip()) < 50:
            return "Transcript too short for summarization."

        try:
            input_text = "summarize: " + text
            inputs = self.tokenizer(input_text, return_tensors="pt", max_length=1024, truncation=True).to(self.device)
            
            with self.lock:
                outputs = self.model.generate(
                    inputs["input_ids"], 
                    max_length=max_length, 
                    min_length=min_length, 
                    length_penalty=2.0, 
                    num_beams=4, 
                    early_stopping=True
                )
            
            summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return summary
        except Exception as e:
            print(f"Error during summarization execution: {e}")
            traceback.print_exc()
            return f"Error during summarization: {str(e)}"

# Singleton instance
summarizer_instance = None

def get_summarizer():
    global summarizer_instance
    if summarizer_instance is None or summarizer_instance.model is None:
        summarizer_instance = VidSummarizer()
    return summarizer_instance
