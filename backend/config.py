import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client
from langchain_ollama import OllamaEmbeddings

load_dotenv(Path(__file__).with_name(".env"))

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"]
)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)
