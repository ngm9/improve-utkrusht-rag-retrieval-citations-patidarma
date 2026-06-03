import os

CHROMA_HOST: str = os.getenv('CHROMA_HOST', 'chromadb')
CHROMA_PORT: int = int(os.getenv('CHROMA_PORT', '8000'))
CHROMA_COLLECTION_NAME: str = os.getenv('CHROMA_COLLECTION_NAME', 'utkrusht_docs')

CHROMA_STARTUP_MAX_RETRIES: int = int(os.getenv('CHROMA_STARTUP_MAX_RETRIES', '30'))
CHROMA_STARTUP_SLEEP_SECONDS: int = int(os.getenv('CHROMA_STARTUP_SLEEP_SECONDS', '2'))

LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
