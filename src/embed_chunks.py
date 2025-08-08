import openai
import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
from src.config import CONFIG
from src.chunk_text import load_text_from_file, token_chunker

# Load environment variables from a .env file if it exists
load_dotenv(find_dotenv())

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

"""
https://platform.openai.com/docs/guides/embeddings/embedding-models
"""

def embed_texts(texts, model="text-embedding-3-small"):
    response = openai.embeddings.create(
        input=texts,
        model=model
    )
    return [d.embedding for d in response.data]


if __name__ == '__main__':
    data_dir = Path.cwd() / "data"
    file_name = f"{CONFIG.ARTICLE_1}.md"
    input_file_path = data_dir / file_name
    text_from_file = load_text_from_file(file_path=input_file_path)
    chunked_texts = token_chunker(text_from_file)
    embedded_texts = embed_texts(chunked_texts)
    print(embedded_texts)
