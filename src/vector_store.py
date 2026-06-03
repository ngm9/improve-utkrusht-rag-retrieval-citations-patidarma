import logging
from typing import Any, Dict

import chromadb

from src.config import CHROMA_HOST, CHROMA_PORT, CHROMA_COLLECTION_NAME

_logger = logging.getLogger(__name__)

_client = None
_collection = None


def get_client() -> chromadb.HttpClient:
    # Return a singleton HTTP client for ChromaDB
    global _client
    if _client is None:
        _logger.info('Creating ChromaDB HttpClient for %s:%s', CHROMA_HOST, CHROMA_PORT)
        _client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    return _client


def get_collection():
    # Return the configured collection used by the RAG application
    global _collection
    if _collection is None:
        client = get_client()
        _logger.info('Fetching ChromaDB collection %s', CHROMA_COLLECTION_NAME)
        _collection = client.get_collection(CHROMA_COLLECTION_NAME)
    return _collection


def query_collection(query_text: str, n_results: int) -> Dict[str, Any]:
    collection = get_collection()
    _logger.debug('Querying ChromaDB collection=%s n_results=%s query=%s', CHROMA_COLLECTION_NAME, n_results, query_text)
    results = collection.query(query_texts=[query_text], n_results=n_results)
    return results
