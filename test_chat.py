import os
from ml.chatbot_model import get_chatbot

def test_chatbot():
    chatbot = get_chatbot()
    context = "Title: How to Make Pancakes\nSummary: To make pancakes, you mix flour, milk, and eggs. Then you cook the batter on a hot pan until golden brown."
    question = "What ingredients do I need?"
    
    print(f"\nQuestion: {question}")
    response = chatbot.get_response(user_input=question, context_text=context)
    print(f"Response: {response}")

if __name__ == "__main__":
    test_chatbot()
