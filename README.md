### Task Overview
Utkrusht uses a Retrieval-Augmented Generation (RAG) service to answer internal questions about its proof-of-skill assessments, proctoring policies, and candidate profiles. The current system is already containerized and deployed with a FastAPI application talking to a ChromaDB vector database that is pre-populated with documentation using ChromaDB's default embeddings. However, for more complex questions the RAG layer often retrieves too few context chunks and the answers do not show which document snippets were actually used, making it hard for teams to trust and debug responses. In this task you will refine the existing deployment and RAG behaviour so that retrieval covers richer context while responses include clear, traceable source references, without breaking the existing Docker-based architecture.

### Objectives
- Locate the retrieval configuration in the RAG pipeline and increase the default `top_k` value from 3 to 7 documents so that more context is available for complex or multi-part questions.
- Modify the answer builder to include citation markers like `[Source 1]`, `[Source 2]`, `[Source 3]`, etc. that reference the retrieved document chunks.
- Update the context builder to format retrieved chunks with their source identifiers, prefixing each context chunk with its corresponding citation marker so users can trace which document snippets contributed to the final answer.
- Ensure the RAG application can successfully retrieve relevant information from the ChromaDB collection for typical Utkrusht documentation queries.
- Verify that the FastAPI RAG application connects to the ChromaDB container using the service name "chromadb" on the internal Docker network.
- Test with 2-3 queries to verify that answers now include traceable citations and improved context coverage.

### Application Access

- RAG API base URL: http://<DROPLET_IP>:8000
- Health check endpoint: GET /health
- Query endpoint: POST /query
- Interactive API docs: GET /docs
- ChromaDB heartbeat (for debugging): GET http://<DROPLET_IP>:8001/api/v1/heartbeat

### How to Verify
- Verify that `DEFAULT_TOP_K` is configured to 7 in the RAG pipeline configuration and that queries without an explicit `top_k` parameter retrieve 7 document chunks by default.
- Test the system with domain-specific questions to confirm that answers include citation markers like `[Source 1]`, `[Source 2]`, `[Source 3]`, etc. in the response text.
- Check that the retrieved context for complex queries uses 7 document chunks so that important details are not missed.
- Confirm that responses expose which sources were used by.
- Verify that the ChromaDB service is running by calling its heartbeat and collections endpoints and confirming that the expected collection is present.

### Helpful Tips
- Consider how the RAG app discovers ChromaDB using the service name "chromadb" on the internal Docker network rather than using localhost.
- Think about the startup order of services: ChromaDB should be ready before the initialization container loads data, and the RAG app should wait until data is available.
- Review how to verify that ChromaDB is accepting requests.
- Explore how ChromaDB persists data under /data inside the container using the named chroma_data Docker volume and what that means for restarts.
- Think about what happens if the initialization service runs more than once and how the script can safely handle repeated executions without corrupting data.
