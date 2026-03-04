from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import traceback
import sys

def debug_load():
    model_name = "google/flan-t5-base"
    print(f"Step 1: Attempting to load tokenizer for {model_name}...")
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        print("SUCCESS: Tokenizer loaded.")
    except Exception as e:
        print(f"FAILED Step 1: {e}")
        traceback.print_exc()
        return

    print("Step 2: Attempting to load model...")
    try:
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        print("SUCCESS: Model loaded.")
    except Exception as e:
        print(f"FAILED Step 2: {e}")
        traceback.print_exc()
        return

    print("Step 3: Attempting to create pipeline...")
    try:
        summarizer = pipeline("summarization", model=model, tokenizer=tokenizer)
        print("SUCCESS: Pipeline created.")
    except Exception as e:
        print(f"FAILED Step 3: {e}")
        traceback.print_exc()
        return

    print("Step 4: Attempting a test summarization...")
    try:
        res = summarizer("summarize: This is a test. It should be summarized properly.", max_length=10)
        print(f"SUCCESS: Result: {res}")
    except Exception as e:
        print(f"FAILED Step 4: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    debug_load()
