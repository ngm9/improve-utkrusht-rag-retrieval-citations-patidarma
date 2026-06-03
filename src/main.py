import logging
import time
from typing import Dict

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.config import (
    CHROMA_STARTUP_MAX_RETRIES,
    CHROMA_STARTUP_SLEEP_SECONDS,
    LOG_LEVEL,
)
from src import vector_store
from src.models import QueryRequest, QueryResponse
from src.rag_pipeline import answer_query

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

app = FastAPI(title='Utkrusht RAG Service', version='1.0.0')


def wait_for_chromadb() -> None:
    # Simple retry loop to wait for ChromaDB and the target collection to be ready
    for attempt in range(1, CHROMA_STARTUP_MAX_RETRIES + 1):
        try:
            collection = vector_store.get_collection()
            count = collection.count()
            logger.info('Connected to ChromaDB collection with %s documents', count)
            if count == 0:
                logger.warning('ChromaDB collection is empty; data may not have been initialised yet.')
            return
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning('Attempt %s to connect to ChromaDB failed: %s', attempt, exc)
            if attempt == CHROMA_STARTUP_MAX_RETRIES:
                logger.error('Giving up waiting for ChromaDB after %s attempts', attempt)
                raise
            time.sleep(CHROMA_STARTUP_SLEEP_SECONDS)


@app.on_event('startup')
def on_startup() -> None:
    wait_for_chromadb()


@app.get('/health')
def health() -> Dict[str, str]:
    # Lightweight health check endpoint
    return {'status': 'ok'}


@app.post('/query', response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    # Handle RAG query requests
    answer, contexts = answer_query(query=request.query, top_k=request.top_k)
    return QueryResponse(answer=answer, contexts=contexts)


@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):  # type: ignore[override]
    logger.error('Unhandled exception while processing request %s: %s', request.url, exc)
    return JSONResponse(status_code=500, content={'detail': 'Internal server error'})
