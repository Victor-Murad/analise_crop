"""
Cliente para o ec2-llama-proxy ja validado (WFQ + Ollama por baixo, API
compativel com OpenAI /v1/chat/completions). Mesmo formato de requisicao
usado hoje pelo aristoteles-core (ChronologyService/TranscriptionService).
"""
import json

import requests

import config


class LlamaCallError(Exception):
    pass


def chat_json(system: str, user: str, temperature: float = 0.2, max_tokens: int = 2048) -> dict:
    """
    Manda um prompt de sistema+usuario pro modelo via ec2-llama-proxy, pedindo
    resposta em JSON (response_format json_object), e devolve o objeto ja
    parseado. Levanta LlamaCallError se a resposta nao vier em JSON valido.
    """
    payload = {
        "model": config.LLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    headers = {"Content-Type": "application/json"}
    if config.LLAMA_PROXY_API_KEY:
        headers["X-API-KEY"] = config.LLAMA_PROXY_API_KEY

    resp = requests.post(
        f"{config.LLAMA_PROXY_URL}/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=300,
    )
    resp.raise_for_status()
    envelope = resp.json()
    try:
        content = envelope["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise LlamaCallError(f"resposta inesperada do llama-proxy: {envelope!r}") from exc

    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise LlamaCallError(f"modelo nao devolveu JSON valido: {content!r}") from exc
