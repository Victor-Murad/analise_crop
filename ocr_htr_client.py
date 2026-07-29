"""
Clientes finos para os serviços de transcrição ja validados (ec2-ocr-service
e ec2-htr-api). So extraem o texto bruto de uma imagem -- nenhuma logica de
analise entra aqui, isso fica nas etapas 1 e 2.
"""
import os

import requests

import config


def call_ocr(image_path: str, client_id: str = "analise-crop") -> str:
    """Chama /ocr-auto do ec2-ocr-service. Retorna o texto bruto reconhecido."""
    with open(image_path, "rb") as f:
        resp = requests.post(
            f"{config.OCR_URL}/ocr-auto",
            headers={"X-API-KEY": config.OCR_API_KEY, "X-Client-ID": client_id},
            files={"file": (os.path.basename(image_path), f)},
            timeout=300,
        )
    resp.raise_for_status()
    return resp.json()["texto"]


def call_htr(image_path: str, mode: str = "auto", correct: bool = True, client_id: str = "analise-crop") -> str:
    """Chama /api/v1/transcribe do ec2-htr-api. Retorna o texto bruto reconhecido."""
    with open(image_path, "rb") as f:
        resp = requests.post(
            f"{config.HTR_URL}/api/v1/transcribe",
            headers={"X-API-KEY": config.HTR_API_KEY, "X-Client-ID": client_id},
            files={"image": (os.path.basename(image_path), f)},
            data={"mode": mode, "correct": str(correct).lower()},
            timeout=300,
        )
    resp.raise_for_status()
    body = resp.json()
    if body.get("requires_ocr"):
        return call_ocr(image_path, client_id=client_id)
    return body.get("transcription") or ""


def extract_raw_text(image_path: str, engine: str, htr_mode: str = "auto") -> str:
    if engine == "ocr":
        return call_ocr(image_path)
    if engine == "htr":
        return call_htr(image_path, mode=htr_mode)
    raise ValueError(f"engine desconhecido: {engine!r} (use 'ocr' ou 'htr')")
