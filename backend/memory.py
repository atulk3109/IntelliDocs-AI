
import ollama

from backend.config import LLM_MODEL


def rewrite_question(question, history):

    if not history:
        return question

    conversation = "\n".join(
        f"{message['role']}: {message['content'][:1000]}"
        for message in history
    )

    prompt = f"""
Previous conversation:
{conversation}

Latest question:
{question}

Rewrite the latest question as a standalone
question using the conversation when necessary.
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You rewrite follow-up questions into "
                    "standalone questions for document retrieval. "
                    "Do not answer the question. "
                    "Do not invent details. "
                    "If the question is already standalone, "
                    "return it unchanged. "
                    "Return only the rewritten question."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 128
        }
    )

    rewritten = response["message"]["content"].strip()

    return rewritten or question
