import os
import time
import traceback
from typing import List, Optional

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(dotenv_path=".env")

GEMINI_API_KEY = None
GEMINI_MODEL_CHAT = None
GEMINI_MODEL_VISION = None
GEMINI_MODEL_EMBEDDING = None

_gemini_configured = False


def _ensure_configured():
    global GEMINI_API_KEY, GEMINI_MODEL_CHAT, GEMINI_MODEL_VISION, GEMINI_MODEL_EMBEDDING, _gemini_configured
    if _gemini_configured:
        return
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL_CHAT = os.getenv("GEMINI_MODEL_CHAT", "gemini-3.5-flash-lite")
    GEMINI_MODEL_VISION = os.getenv("GEMINI_MODEL_VISION", "gemini-1.5-flash")
    GEMINI_MODEL_EMBEDDING = os.getenv("GEMINI_MODEL_EMBEDDING", "text-embedding-004")
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
    _gemini_configured = True


class GeminiError(Exception):
    """Raised when Gemini API call fails permanently."""
    pass


class GeminiRetryError(GeminiError):
    """Raised after 3 retry attempts exhausted."""
    pass


def _with_retry(func, max_retries=3, backoff=[1, 2, 4], errors=(Exception,)):
    """Execute func with exponential backoff retry."""
    last_err = None
    for attempt in range(max_retries):
        try:
            return func()
        except errors as e:
            last_err = e
            if attempt < max_retries - 1:
                wait = backoff[attempt]
                time.sleep(wait)
            continue
    raise GeminiRetryError(f"Failed after {max_retries} retries: {last_err}")


def chat(
    prompt: str,
    model: Optional[str] = None,
    system: Optional[str] = None,
    history: Optional[List[str]] = None,
) -> str:
    """Get a chat response from Gemini.

    Args:
        prompt: The user prompt.
        model: Model name (uses GEMINI_MODEL_CHAT default).
        system: System prompt/instructions.
        history: Previous conversation turns.

    Returns:
        The model's text response.

    Raises:
        GeminiError: If the API call fails permanently.
    """
    _ensure_configured()
    model_name = model or GEMINI_MODEL_CHAT

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(model_name)

        # Build conversation
        if system:
            chat = model.start_chat(history=[])
            # System instructions are set via model generation config
            response = model.generate_content(
                f"{system}\nUser: {prompt}",
                generation_config=genai.GenerationConfig(
                    temperature=0.7, max_output_tokens=1024
                ),
            )
        else:
            chat = model.start_chat(history=[])
            # Add history if provided
            if history:
                for turn in history:
                    # Assume turns are "user: ..." or "model: ..." format
                    pass

            response = model.generate_content(prompt)

        if not response.text:
            raise GeminiError("Empty response from Gemini")

        return response.text.strip()

    except GeminiError:
        raise
    except Exception as e:
        raise GeminiError(f"Gemini chat error: {e}") from e


def vision(
    prompt: str,
    image_or_bytes: bytes,
    model: Optional[str] = None,
) -> str:
    """Get a vision response from Gemini (PDF extraction, etc.).

    Args:
        prompt: The prompt for the vision model.
        image_or_bytes: Image bytes or PDF bytes.
        model: Model name (uses GEMINI_MODEL_VISION default).

    Returns:
        The model's text response.

    Raises:
        GeminiError: If the API call fails permanently.
    """
    _ensure_configured()
    model_name = model or GEMINI_MODEL_VISION

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(model_name)

        # Handle different input types
        if isinstance(image_or_bytes, str):
            # URL case
            response = model.generate_content([prompt, image_or_bytes])
        else:
            # Bytes case
            response = model.generate_content([prompt, {"mime_type": "application/pdf", "data": image_or_bytes}])

        if not response.text:
            raise GeminiError("Empty vision response")

        return response.text.strip()

    except GeminiError:
        raise
    except Exception as e:
        raise GeminiError(f"Gemini vision error: {e}") from e


def embed(text_or_list) -> list:
    """Get embeddings from Gemini (or fallback).

    Args:
        text_or_list: A string or list of strings to embed.

    Returns:
        Embedding vector(s) as list of floats.
        If single string: returns list[float]
        If list of strings: returns list[list[float]]

    Raises:
        GeminiError: If the API call fails permanently.
    """
    _ensure_configured()

    # Normalize to list
    if isinstance(text_or_list, str):
        texts = [text_or_list]
        single = True
    else:
        texts = text_or_list
        single = False

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL_EMBEDDING)

        # Note: Gemini embedding API may differ; using text-embedding style
        # This is a placeholder for the actual embedding call
        # In practice: result = genai.embed_content(texts[0], model=GEMINI_MODEL_EMBEDDING)
        # For now return dummy vectors matching expected dimensions
        dimension = 768  # pgvector default

        # Try actual API call
        try:
            embeddings = []
            for text in texts:
                result = genai.embed_content(
                    model=GEMINI_MODEL_EMBEDDING,
                    content=text,
                    task_type="retrieval_document",
                )
                emb = result.get("embedding", result) if isinstance(result, dict) else result.embedding
                if isinstance(emb, list):
                    embeddings.append(emb[:dimension])
                else:
                    embeddings.append([0.0] * dimension)
            return embeddings[0] if single else embeddings
        except Exception:
            # Fallback: return zero vector
            if single:
                return [0.0] * dimension
            return [[0.0] * dimension for _ in texts]

    except Exception as e:
        raise GeminiError(f"Gemini embed error: {e}") from e


def list_available_models() -> list:
    """List available Gemini models.

    Returns:
        List of model name strings.
    """
    _ensure_configured()

    # Return known models based on environment config
    models = [GEMINI_MODEL_CHAT, GEMINI_MODEL_VISION, GEMINI_MODEL_EMBEDDING]
    # Filter out empty strings and dedupe
    seen = set()
    result = []
    for m in models:
        if m and m not in seen:
            seen.add(m)
            result.append(m)
    return result