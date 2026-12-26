import logging
from typing import Any

from celery import shared_task

from ai.models import ImportJob, Document, AIKnowledge
from ai.services.pdf_importer import extract_pdf, create_import_job, run_import_job
from ai.services.rag import embed_and_store, embed_knowledge
from ai.services.gemini_client import GeminiError

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
)
def task_run_import_job(self, job_id: int) -> str:
    """Celery task to run an import job asynchronously.

    Args:
        job_id: The ImportJob primary key.

    Returns:
        Status string.
    """
    try:
        result = run_import_job(job_id)
        return f"completed_{result}_products"
    except ImportJob.DoesNotExist:
        return f"job_{job_id}_not_found"
    except GeminiError as e:
        logger.error(f"Gemini error in task_run_import_job {job_id}: {e}")
        raise self.retry(countdown=60)
    except Exception as e:
        logger.error(f"Unexpected error in task_run_import_job {job_id}: {e}")
        raise self.retry(countdown=120, max_retries=3)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    retry_backoff_max=120,
    retry_jitter=True,
)
def task_embed_document(self, document_id: int) -> str:
    """Celery task to embed and store a document's content.

    Args:
        document_id: The Document primary key.

    Returns:
        Number of chunks processed as string.
    """
    try:
        from ai.models import Document

        doc = Document.objects.get(pk=document_id)
        if doc.status != "READY":
            return f"document_{document_id}_not_ready"

        chunks = embed_and_store(doc)
        return f"embedded_{chunks}_chunks"
    except Document.DoesNotExist:
        return f"document_{document_id}_not_found"
    except GeminiError as e:
        logger.error(f"Gemini error in task_embed_document {document_id}: {e}")
        raise self.retry(countdown=60)
    except Exception as e:
        logger.error(f"Unexpected error in task_embed_document {document_id}: {e}")
        raise self.retry(countdown=120, max_retries=3)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True,
    retry_backoff_max=120,
    retry_jitter=True,
)
def task_embed_knowledge(self, knowledge_id: int) -> str:
    """Celery task to embed and store AI knowledge base content.

    Args:
        knowledge_id: The AIKnowledge primary key.

    Returns:
        Number of chunks processed as string.
    """
    try:
        from ai.models import AIKnowledge

        knowledge = AIKnowledge.objects.get(pk=knowledge_id)
        chunks = embed_knowledge(knowledge)
        return f"embedded_{chunks}_chunks"
    except AIKnowledge.DoesNotExist:
        return f"knowledge_{knowledge_id}_not_found"
    except GeminiError as e:
        logger.error(f"Gemini error in task_embed_knowledge {knowledge_id}: {e}")
        raise self.retry(countdown=60)
    except Exception as e:
        logger.error(f"Unexpected error in task_embed_knowledge {knowledge_id}: {e}")
        raise self.retry(countdown=120, max_retries=3)