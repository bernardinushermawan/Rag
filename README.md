# RAG Document Assistant

A Retrieval-Augmented Generation (RAG) application that enables users to ask questions about PDF documents using locally hosted Large Language Models (LLMs).

The application uses LangChain for document processing and LLM orchestration, Ollama for local inference and embedding generation, and Supabase pgvector for vector storage and semantic similarity search.

## Features

- PDF document loading and text extraction
- Recursive text chunking with overlapping context
- Local embedding generation using Nomic Embed Text
- Persistent vector storage using Supabase pgvector
- Semantic similarity search using cosine similarity
- Configurable top-k document retrieval
- Context-aware answer generation using Llama 3.2
- Prompt engineering using LangChain
- LangChain Expression Language (LCEL) pipelines
- Interactive command-line chatbot
- Modular and extensible Python architecture

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | RAG pipeline and LLM orchestration |
| Ollama | Local AI model inference |
| Llama 3.2 | Large Language Model |
| Nomic Embed Text | Embedding model |
| Supabase | Database platform |
| PostgreSQL | Relational database |
| pgvector | Vector storage and similarity search |
| PyPDF | PDF text extraction |
| python-dotenv | Environment variable management |

## System Architecture

The application consists of three main stages: indexing, retrieval and generation.

### 1. Indexing

```mermaid
flowchart TD
    A[PDF Documents] --> B[Document Loader]
    B --> C[Recursive Text Splitter]
    C --> D[Ollama Embedding Model]
    D --> E[(Supabase pgvector)]
```

- Extract text from PDF documents using PyPDFLoader.
- Split documents into chunks of up to 1,000 characters with 200-character overlap.
- Generate 768-dimensional vector embeddings using Nomic Embed Text.
- Store text chunks, embeddings and metadata in Supabase.

### 2. Retrieval

```mermaid
flowchart TD
    A[User Question] --> B[Ollama Embedding Model]
    B --> C[Query Embedding]
    C --> D[Cosine Similarity Search]
    E[(Supabase pgvector)] --> D
    D --> F[Top-K Relevant Chunks]
```

- Convert the user's question into a vector embedding.
- Compare the query embedding with stored document embeddings.
- Retrieve the most relevant document chunks using cosine similarity.

### 3. Generation

```mermaid
flowchart TD
    A[User Question] --> C[Prompt Template]
    B[Retrieved Document Chunks] --> C
    C --> D[Ollama - Llama 3.2]
    D --> E[Output Parser]
    E --> F[Generated Answer]
```

- Combine retrieved document chunks with the user's question.
- Construct a structured prompt using LangChain.
- Generate a context-aware response using Llama 3.2.
- Extract and return the generated answer.

## Project Structure

```text
rag-project/
├── data/
│   └── document.pdf
├── config.py
├── index.py
├── retrieve.py
├── generate.py
├── main.py
├── test_connection.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

| File | Description |
|---|---|
| `config.py` | Initializes Supabase and Ollama connections |
| `index.py` | Handles document loading, chunking and indexing |
| `retrieve.py` | Performs vector similarity search |
| `generate.py` | Handles prompt construction and answer generation |
| `main.py` | Connects the retrieval and generation pipelines |
| `test_connection.py` | Tests database and embedding model connections |
| `requirements.txt` | Lists Python dependencies |
| `.env` | Stores environment variables locally |

## Installation and Setup

### 1. Prerequisites

- Python 3.10 or above
- Ollama
- Supabase account
- Git

### 2. Clone the Repository

```bash
git clone <repository-url>
cd rag-project
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Download Ollama Models

Download and install Ollama from [https://ollama.com](https://ollama.com).

Download the language model:

```bash
ollama pull llama3.2
```

Download the embedding model:

```bash
ollama pull nomic-embed-text
```

Verify the installed models:

```bash
ollama list
```

Ensure Ollama is running before starting the application.

### 6. Configure Supabase

Create a new project at [https://supabase.com](https://supabase.com).

Navigate to the SQL Editor and enable the pgvector extension:

```sql
CREATE EXTENSION IF NOT EXISTS vector
WITH SCHEMA extensions;
```

Create the documents table:

```sql
CREATE TABLE public.documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    embedding extensions.vector(768) NOT NULL
);

ALTER TABLE public.documents
ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.documents TO service_role;
```

Create the similarity search function:

```sql
CREATE OR REPLACE FUNCTION public.match_documents (
    query_embedding extensions.vector(768),
    match_count INT DEFAULT 5,
    filter JSONB DEFAULT '{}'
)
RETURNS TABLE (
    id UUID,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE sql
STABLE
SET search_path = public, extensions
AS $$
    SELECT
        d.id,
        d.content,
        d.metadata,
        1 - (d.embedding <=> query_embedding)
            AS similarity
    FROM public.documents AS d
    WHERE d.metadata @> filter
    ORDER BY d.embedding <=> query_embedding
    LIMIT match_count;
$$;

REVOKE EXECUTE ON FUNCTION public.match_documents(
    extensions.vector, integer, jsonb
) FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION public.match_documents(
    extensions.vector, integer, jsonb
) TO service_role;
```

### 7. Configure Environment Variables

Create a `.env` file in the root directory:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_secret_key
```

The Supabase secret key must remain server-side. Never commit the `.env` file to GitHub or expose the secret key in frontend code.

### 8. Test the Connection

```bash
python test_connection.py
```

Expected output:

```text
Supabase connected successfully!
Embedding dimensions: 768
```

### 9. Index Documents

Place a text-based PDF document inside the `data/` directory and name it `document.pdf`.

Run the indexing pipeline:

```bash
python index.py
```

The document will be split into chunks, converted into embeddings and stored in Supabase.

### 10. Run the Application

```bash
python main.py
```

Enter a question related to the indexed document to receive a generated response.

## Example Usage

The following example assumes that the indexed document contains information about machine learning.

```text
RAG Document Assistant
Type 'exit' to quit.

You: What is supervised learning?

AI: Supervised learning is a machine learning
approach that trains models using labelled data.

You: What are the types of supervised learning?

AI: The two main types are classification
and regression.

You: exit
```

## Retrieval Method

The application uses cosine similarity to measure the semantic relevance between the user's question and stored document chunks.

Cosine similarity is calculated as:

$$
\text{similarity}(A,B)=
\frac{A \cdot B}{\|A\|\|B\|}
$$

Supabase pgvector performs similarity search using the cosine distance operator (`<=>`).

By default, the application retrieves the three most relevant document chunks and passes them to the LLM as additional context.

## LangChain Pipeline

The generation pipeline is implemented using LangChain Expression Language (LCEL):

```python
chain = prompt | llm | StrOutputParser()
```

This approach connects prompt construction, LLM inference and output parsing into a single reusable pipeline.

## Privacy and Cost

Both the language model and embedding model run locally through Ollama, eliminating the need for paid external LLM APIs.

When using cloud-hosted Supabase, document chunks, metadata and embeddings are stored remotely. Supabase can also be self-hosted for a fully local implementation.

## Current Limitations

- Supports text-based PDF documents.
- Does not currently retain conversation history.
- Repeated indexing may create duplicate document chunks.
- Retrieval does not yet apply a minimum similarity threshold.
- Generated answers may still contain inaccuracies.
- The application currently uses a command-line interface.

## Development Roadmap

- [x] PDF document loading
- [x] Recursive text chunking
- [x] Local embedding generation
- [x] Supabase pgvector integration
- [x] Semantic similarity search
- [x] Local LLM integration
- [x] Basic RAG pipeline
- [ ] Source citations and page references
- [ ] Similarity threshold filtering
- [ ] Multi-document management
- [ ] Conversational RAG and chat history
- [ ] Hybrid search (keyword and semantic search)
- [ ] Document reranking
- [ ] RAG evaluation and performance benchmarking
- [ ] Streaming responses
- [ ] FastAPI backend
- [ ] Next.js frontend
- [ ] User authentication using Supabase Auth
- [ ] Docker containerization and deployment

## Learning Objectives

This project explores the practical implementation of Generative AI and Retrieval-Augmented Generation, including:

- Large Language Model integration
- Natural language processing
- Vector embeddings and semantic search
- Vector database design
- PostgreSQL and pgvector
- Prompt engineering
- Local AI model inference
- Modular software engineering

## Author

**Bernardinus Gabriel Hermawan**

Information Engineering and Media  
Second Major in Data Analytics  
Nanyang Technological University, Singapore

## Acknowledgements

- [LangChain](https://www.langchain.com/)
- [Ollama](https://ollama.com/)
- [Supabase](https://supabase.com/)
- [pgvector](https://github.com/pgvector/pgvector)
- [Meta Llama](https://www.llama.com/)
