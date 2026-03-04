from ml.summarizer import VidSummarizer
import traceback

def test_summarization():
    print("Initializing summarizer...")
    try:
        s = VidSummarizer()
        if not s.summarizer:
            print("FAILED: Summarizer model not initialized.")
            return

        text = "Organic chemistry is the study of the structure, properties, composition, reactions, and preparation of carbon-containing compounds. Most organic compounds contain carbon and hydrogen, but they may also include any number of other elements (e.g., nitrogen, oxygen, halogens, phosphorus, silicon, sulfur)."
        print(f"Testing summarization on text: {text[:50]}...")
        summary = s.generate_summary(text)
        print(f"SUMMARY RESULT: {summary}")
    except Exception as e:
        print(f"EXCEPTION: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_summarization()
