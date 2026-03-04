import os
import sys

# Add project root to path
sys.path.append(os.getcwd())

from ml.summarizer import VidSummarizer
import traceback

def test_summarization():
    print("Initializing summarizer...")
    try:
        s = VidSummarizer()
        # Updated check for new implementation
        if not s.model or not s.tokenizer:
            print("FAILED: Summarizer model or tokenizer not initialized. Check logs above for errors.")
            return

        text = "This is a long test text about organic chemistry. Carbon is a versatile element that forms the basis of all life on Earth. Organic chemistry focuses on carbon-containing compounds and their reactions. It is a fundamental branch of science that overlaps with biology, medicine, and materials science."
        print(f"Testing summarization on text: {text[:50]}...")
        summary = s.generate_summary(text)
        print(f"\nSUMMARY RESULT: {summary}")
        
        if summary and "Error" not in summary:
            print("\nVerification: SUCCESS")
        else:
            print("\nVerification: FAILED")
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_summarization()
