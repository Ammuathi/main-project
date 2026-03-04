from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import traceback

def test_load():
    model_name = "google/flan-t5-base"
    print(f"Testing load for {model_name}...")
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        print("Tokenizer loaded.")
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        print("Model loaded.")
    except Exception as e:
        print(f"FAILED: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_load()
