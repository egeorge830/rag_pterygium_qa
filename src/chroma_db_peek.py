import chromadb
from pathlib import Path
from src.config import CONFIG

# Set up ChromaDB connection
chroma_dir = Path.cwd() / "chroma"
client = chromadb.PersistentClient(path=str(chroma_dir / "chroma_store"))
collection = client.get_collection(name=CONFIG.COLLECTION)


def get_distinct_sources(collection, sample_limit=1000):
    """
    Returns a sorted list of distinct 'source' metadata values from the given ChromaDB collection.
    """
    results = collection.get(limit=sample_limit)

    sources = {
        meta["source"] for meta in results["metadatas"]
        if "source" in meta
    }

    return sorted(sources)


# Example usage
if __name__ == "__main__":
    _sources = get_distinct_sources(collection)
    print("Sources used in ChromaDB:")
    for src in _sources:
        print("-", src)
