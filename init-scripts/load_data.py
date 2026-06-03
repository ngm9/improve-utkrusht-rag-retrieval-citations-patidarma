import json
import logging
import os
import time
from pathlib import Path

import chromadb
import requests

logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

CHROMA_HOST = os.getenv('CHROMA_HOST', 'chromadb')
CHROMA_PORT = int(os.getenv('CHROMA_PORT', '8000'))
COLLECTION_NAME = os.getenv('CHROMA_COLLECTION_NAME', 'utkrusht_docs')
MAX_RETRIES = int(os.getenv('CHROMA_INIT_MAX_RETRIES', '30'))
SLEEP_SECONDS = int(os.getenv('CHROMA_INIT_SLEEP_SECONDS', '2'))


def wait_for_chromadb() -> None:
    base_url = f'http://{CHROMA_HOST}:{CHROMA_PORT}'
    heartbeat_url = f'{base_url}/api/v1/heartbeat'
    logger.info('Waiting for ChromaDB at %s (max %s retries, %ss interval)', base_url, MAX_RETRIES, SLEEP_SECONDS)
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(heartbeat_url, timeout=5)
            if response.status_code == 200:
                logger.info('ChromaDB heartbeat successful on attempt %s: %s', attempt, response.text)
                # Give ChromaDB a bit more time to fully initialize
                time.sleep(2)
                return
            logger.warning('Heartbeat attempt %s returned status %s', attempt, response.status_code)
        except Exception as exc:  # pylint: disable=broad-except
            if attempt % 10 == 0:  # Log every 10th attempt to reduce noise
                logger.info('Still waiting... attempt %s/%s', attempt, MAX_RETRIES)
            logger.debug('Heartbeat attempt %s failed: %s', attempt, exc)
        time.sleep(SLEEP_SECONDS)
    raise RuntimeError('ChromaDB did not become ready in time')


def load_sample_data() -> None:
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    logger.info('Using ChromaDB HttpClient for %s:%s', CHROMA_HOST, CHROMA_PORT)

    try:
        collection = client.get_collection(COLLECTION_NAME)
        logger.info('Found existing collection: %s', COLLECTION_NAME)
    except Exception:  # pylint: disable=broad-except
        logger.info('Collection %s not found, creating a new one', COLLECTION_NAME)
        collection = client.create_collection(COLLECTION_NAME)

    data_path = Path(__file__).with_name('sample_data.json')
    with data_path.open('r', encoding='utf-8') as f:
        payload = json.load(f)

    ids = [str(item['id']) for item in payload]
    documents = [item['text'] for item in payload]
    metadatas = [item.get('metadata', {}) for item in payload]

    logger.info('Adding %s documents to collection %s', len(ids), COLLECTION_NAME)
    collection.add(ids=ids, documents=documents, metadatas=metadatas)

    count = collection.count()
    logger.info('Collection %s now contains %s documents', COLLECTION_NAME, count)

    test_query = 'assessment scoring'
    results = collection.query(query_texts=[test_query], n_results=2)
    logger.info('Test query results for %r: %s', test_query, results.get('ids'))


def main() -> None:
    logger.info('Waiting for ChromaDB to be ready at %s:%s', CHROMA_HOST, CHROMA_PORT)
    wait_for_chromadb()
    load_sample_data()
    logger.info('Data initialisation completed successfully.')


if __name__ == '__main__':
    main()
