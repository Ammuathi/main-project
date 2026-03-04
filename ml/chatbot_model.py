from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import threading

class VidChatbot:
    def __init__(self, model_name="google/flan-t5-base"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        self.lock = threading.Lock()

    def get_response(self, user_input, history_context=None, context_text=""):
        """
        Generates a grounded response using FLAN-T5 (Seq2Seq).
        Focuses on using the provided context while maintaining conversation flow.
        """
        # Structured instructions for better reasoning
        prompt = "System: You are an AI assistant for VidGist, an intelligent video summarizer. "
        prompt += "Answer the following question based strictly on the provided video context. "
        prompt += "Stay helpful, concise, and accurate.\n\n"

        if context_text:
            prompt += f"Video Context:\n{context_text}\n\n"
        
        if history_context:
            prompt += "Conversation History:\n"
            for turn in history_context:
                prompt += f"{turn}\n"
            prompt += "\n"
            
        prompt += f"Question: {user_input}\n"
        prompt += "Answer:"
        
        # Increase max length for the full prompt including context
        inputs = self.tokenizer(prompt, return_tensors='pt', truncation=True, max_length=1024)
        
        # Debugging
        print(f"--- DEBUG CHATBOT PROMPT ---\n{prompt}\n----------------------------")

        # Enhanced generation parameters for better reasoning
        with self.lock:
            output_ids = self.model.generate(
                inputs["input_ids"],
                max_new_tokens=150,     # Allow for more detailed answers
                do_sample=True,         # Enable sampling for more natural text
                temperature=0.3,       # Keep it focused and grounded
                top_p=0.9,             # Nucleus sampling
                repetition_penalty=1.5  # Prevent repetitive loops
            )

        response = self.tokenizer.decode(output_ids[0], skip_special_tokens=True)
        return response.strip()

# Singleton for chatbot
chatbot_instance = None

def get_chatbot():
    global chatbot_instance
    if chatbot_instance is None:
        chatbot_instance = VidChatbot()
    return chatbot_instance
