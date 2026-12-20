import os
from functools import lru_cache

from groq import Groq


@lru_cache(maxsize=1)
def _client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Set GROQ_API_KEY in the environment.")
    return Groq(api_key=api_key)


def generate_model_answer(query):
    response = _client().chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "Answer the user's question naturally, accurately, and concisely.",
            },
            {"role": "user", "content": query},
        ],
        temperature=0,
        reasoning_effort="low",
        max_completion_tokens=512,
    )
    return response.choices[0].message.content
