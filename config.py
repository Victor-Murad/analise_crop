import os

from dotenv import load_dotenv

load_dotenv()

OCR_URL = os.environ.get("OCR_URL", "http://localhost:8080")
OCR_API_KEY = os.environ.get("OCR_API_KEY", "")

HTR_URL = os.environ.get("HTR_URL", "http://localhost:8000")
HTR_API_KEY = os.environ.get("HTR_API_KEY", "")

LLAMA_PROXY_URL = os.environ.get("LLAMA_PROXY_URL", "http://localhost:8000")
LLAMA_PROXY_API_KEY = os.environ.get("LLAMA_PROXY_API_KEY", "")
LLAMA_MODEL = os.environ.get("LLAMA_MODEL", "qwen2.5:3b")
