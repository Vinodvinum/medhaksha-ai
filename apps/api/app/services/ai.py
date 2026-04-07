from app.core.config import get_settings


def build_ai_prompt(context: str, question: str, code: str | None = None) -> str:
    settings = get_settings()
    prompt = [
        f'Model: {settings.openai_model}',
        f'Context: {context}',
        f'Question: {question}',
    ]
    if code:
        prompt.append(f'Code: {code}')
    return '\n'.join(prompt)
