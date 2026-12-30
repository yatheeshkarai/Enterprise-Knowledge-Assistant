
import time

from google import genai
from google.genai import errors

from app.core.config import settings


class GenerationService:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )
        self.model = settings.gemini_model

    def generate_answer(
        self,
        question: str,
        context: str,
        chat_history: list = None
    ):

        if chat_history is None:
            chat_history = []

        # Convert previous conversation into text
        history_text = ""

        for message in chat_history[-10:]:
            history_text += f"""
Previous Question: {message['question']}
Previous Answer: {message['answer']}
"""

        prompt = f"""
You are an Enterprise Knowledge Assistant.

Your task is to answer questions using ONLY
the information available in the retrieved context.

Conversation History:
{history_text}

Current Retrieved Context:
{context}

Current User Question:
{question}

Instructions:

1. Use the conversation history to understand
   follow-up questions and references.

2. Answer using ONLY the current retrieved context.
   Conversation history helps understand intent but
   must not be treated as verified document evidence.

3. If the required information is unavailable
   in the context, clearly say so.

4. Do not invent information.

5. Provide a clear and concise answer.

6. Mention source document and page number
   when available.
"""

        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                if not response.text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                return response.text

            except errors.APIError as e:
                print(f"Gemini API error: {e}")

                if e.code not in (429, 500, 502, 503, 504):
                    raise

                if attempt == 2:
                    raise

                time.sleep(2 ** attempt)


generation_service = GenerationService()
