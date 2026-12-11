from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import supabase, embeddings

# 1. Load document
loader = PyPDFLoader("data/transformer.pdf")
documents = loader.load()

# 2. Split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

chunks = splitter.split_documents(documents)

print("Total pages:", len(documents))
print("Total chunks:", len(chunks))

# 3. Generate embeddings
texts = [chunk.page_content for chunk in chunks]

vectors = embeddings.embed_documents(texts)

# 4. Prepare database rows
rows = []

for chunk, vector in zip(chunks, vectors):
    rows.append({
        "content": chunk.page_content,
        "metadata": chunk.metadata,
        "embedding": vector
    })

# 5. Insert into Supabase
for i in range(0, len(rows), 50):
    supabase.table("documents").insert(
        rows[i:i + 50]
    ).execute()

print("Indexing completed!")