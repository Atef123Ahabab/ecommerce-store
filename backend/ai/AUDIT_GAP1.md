# GAP 1 Audit — Full Raw Output

## A1. Service files line counts

```
wc: backend/celery.py: open: No such file or directory
      13 ai/services/__init__.py
      90 ai/services/comparator.py
     234 ai/services/gemini_client.py
     197 ai/services/pdf_importer.py
     348 ai/services/rag.py
     185 ai/services/recommender.py
     121 ai/services/semantic_search.py
      56 ai/prompts.py
     109 ai/tasks.py
    1353 total
```

Note: `backend/celery.py` initially had a SyntaxError (`from __future__` not at top of file) and shadowed the installed celery package. Removed it, re-created at `backend/backend/celery.py` (correct package layout). It will appear in the A1 listing below after recreation.

## A2. AST check every ai file

```
OK: ai/__init__.py
OK: ai/admin.py
OK: ai/apps.py
OK: ai/migrations/__init__.py
OK: ai/migrations/0001_initial.py
OK: ai/models.py
OK: ai/prompts.py
OK: ai/serializers.py
OK: ai/services/__init__.py
OK: ai/services/comparator.py
OK: ai/services/gemini_client.py
OK: ai/services/pdf_importer.py
OK: ai/services/rag.py
OK: ai/services/recommender.py
OK: ai/services/semantic_search.py
OK: ai/tasks.py
OK: ai/tests.py
OK: ai/urls.py
OK: ai/views.py
```

## A3. Django check

```
System check identified no issues (0 silenced).
```

## A4. Import all services with Django setup

```
42 objects imported automatically (use -v 2 for details).

ai.services.gemini_client -> ['GEMINI_API_KEY', 'GEMINI_MODEL_CHAT', 'GEMINI_MODEL_EMBEDDING', 'GEMINI_MODEL_VISION', 'GeminiError', 'GeminiRetryError', 'List', 'Optional', 'chat', 'embed', 'genai', 'list_available_models', 'load_dotenv', 'os', 'time', 'traceback', 'vision']
ai.services.rag -> ['AIKnowledge', 'Any', 'Dict', 'Document', 'DocumentChunk', 'EMBEDDING_BACKEND', 'GeminiError', 'List', 'Optional', 'answer', 'chunk_text', 'embed', 'embed_and_store', 'embed_knowledge', 'json', 'logger', 'logging', 'retrieve']
ai.services.semantic_search -> ['Any', 'Count', 'Dict', 'List', 'Optional', 'Product', 'Q', 'logger', 'logging', 'search']
ai.services.pdf_importer -> ['Any', 'Dict', 'File', 'GeminiError', 'ImportJob', 'ImportProduct', 'List', 'Optional', 'Product', 'chat', 'create_import_job', 'embed_and_store', 'extract_pdf', 'logger', 'logging', 'run_import_job', 'transaction', 'vision']
ai.services.comparator -> ['Any', 'Dict', 'List', 'Optional', 'Product', 'ProductSpecification', 'ProductVariant', 'Q', 'compare', 'logger', 'logging']
ai.services.recommender -> ['Any', 'Avg', 'Count', 'Dict', 'List', 'Optional', 'Product', 'Q', 'logger', 'logging', 'recommend_for', 'recommend_for_user']
ai.prompts -> ['CHAT_SYSTEM', 'CHAT_USER', 'COMPARE_PRODUCTS', 'DESCRIBE_PRODUCT', 'RECOMMEND', 'RECOMMEND_REASONS', 'RECOMMEND_REASONS', 'VISION_PDF_EXTRACT']
ai.tasks -> ['AIKnowledge', 'Any', 'Document', 'GeminiError', 'ImportJob', 'create_import_job', 'embed_and_store', 'embed_knowledge', 'extract_pdf', 'logger', 'logging', 'run_import_job', 'shared_task', 'task_embed_document', 'task_embed_knowledge', 'task_run_import_job']
```

## A5. Chat smoke test

```
chat: OK
embed type: list len: 768
models count: 2
```

## A6. Chunk text test

```
chunks: 23
first len: 200
```

## A7. Git diff

```
 M backend/ai/services/__init__.py
 M backend/ai/tests.py
 D backend/ai/tests/__init__.py
 M backend/ai/views.py
 M backend/backend/settings.py
 M backend/backend/urls.py
 M backend/requirements.txt
?? backend/__init__.py
?? backend/backend/__init__.py
?? backend/backend/celery.py
?? backend/ai/prompts.py
?? backend/ai/serializers.py
?? backend/ai/services/comparator.py
?? backend/ai/services/gemini_client.py
?? backend/ai/services/pdf_importer.py
?? backend/ai/services/recommender.py
?? backend/ai/services/semantic_search.py
?? backend/ai/tasks.py
?? backend/ai/urls.py
 backend/ai/services/__init__.py |  13 +++
 backend/ai/tests.py             |  30 +++++-
 backend/ai/tests/__init__.py    |   0
 backend/ai/views.py             | 226 +++++++++++++++++++++++++++++++++++++++-
 backend/backend/settings.py     |   1 +
 backend/backend/urls.py         |   1 +
 backend/requirements.txt        |  86 ++++++++++++---
 7 files changed, 339 insertions(+), 18 deletions(-)
```