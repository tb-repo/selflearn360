from typing import Protocol


class ModelAdapter(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class LiteLLMAdapter:
    """Provider-neutral adapter. Configure model using LiteLLM's model syntax."""
    def __init__(self, model: str):
        if not model:
            raise ValueError("Set AIPLF_MODEL in .env. Example: openai/<model>, anthropic/<model>, gemini/<model>, ollama/<model>.")
        self.model = model

    def complete(self, system: str, user: str) -> str:
        try:
            from litellm import completion
        except ImportError as exc:
            raise RuntimeError("Install project dependencies first: pip install -e .") from exc
        response = completion(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
        )
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("The configured model returned an empty or unsupported response.")
        return content.strip()
