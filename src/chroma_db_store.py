import chromadb
import os
import uuid
from dotenv import load_dotenv, find_dotenv
from pathlib import Path
from src.config import CONFIG
from src.chunk_text import load_text_from_file, token_chunker
from src.embed_chunks import embed_texts

# Load environment variables from an.env file if it exists
load_dotenv(find_dotenv())
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


chroma_dir = Path.cwd() / "chroma"
chroma_dir.mkdir(parents=True, exist_ok=True)
client = chromadb.PersistentClient(path=str(chroma_dir / "chroma_store"))
collection = client.get_or_create_collection(name=CONFIG.COLLECTION)


def store_embeddings(chunks, embeddings, doc_type):
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        new_id = str(uuid.uuid4())
        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            ids=[new_id],
            metadatas=[{
                "source": doc_type,
                "chunk_index": i,
                "length": len(chunk),
            }]
        )


if __name__ == '__main__':
    data_dir = Path.cwd() / "data"
    metadata_tag = CONFIG.ARTICLE_6
    file_name = f"{metadata_tag}.md"
    input_file_path = data_dir / file_name
    text_from_file = load_text_from_file(file_path=input_file_path)
    chunked_texts = token_chunker(text_from_file)
    embedded_texts = embed_texts(chunked_texts)
    print(embedded_texts)
    store_embeddings(chunks=chunked_texts, embeddings=embedded_texts, doc_type=metadata_tag)
