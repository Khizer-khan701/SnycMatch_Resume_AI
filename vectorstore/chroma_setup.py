from functools import lru_cache
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from utils.config import settings

@lru_cache(maxsize=1)
def get_embeddings()->GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=settings.GOOGLE_API_KEY,
    )

@lru_cache(maxsize=1)
def get_vector_store():
    return Chroma(
        persist_directory="./chroma_db",
        collection_name="my_resumes",
        embedding_function=get_embeddings()
    )