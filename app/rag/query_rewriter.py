
from google import genai

from app.core.config import settings


class QueryRewriter:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )
        self.model = settings.gemini_model

    def rewrite_query(
        self,
        question: str,
        chat_history: list = None
    ):

        if not chat_history:
            return question

        history_text = ""

        for message in chat_history[-5:]:
            history_text += (
                f"User: {message['question']}\n"
                f"Assistant: {message['answer']}\n"
            )

        prompt = f"""
You are a search query rewriting assistant.

Convert the user's latest question into a
standalone search query using the conversation
history to understand references.

Do not answer the question.

Keep the original meaning.

Conversation history:
{history_text}

Latest question:
{question}

Return only the rewritten search query.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        if not response.text:
            return question

        return response.text.strip()


query_rewriter = QueryRewriter()
