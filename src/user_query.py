import os
import chromadb
import openai
from dotenv import load_dotenv, find_dotenv
from pathlib import Path
from textwrap import dedent
from src.config import CONFIG

# Load environment variables from an.env file if it exists
load_dotenv(find_dotenv())
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

chroma_dir = Path.cwd() / "chroma"
chroma_dir.mkdir(parents=True, exist_ok=True)
client = chromadb.PersistentClient(path=str(chroma_dir / "chroma_store"))

selected_sources = [
    CONFIG.ARTICLE_1,
    CONFIG.ARTICLE_2,
    CONFIG.ARTICLE_3,
    CONFIG.ARTICLE_4,
    CONFIG.ARTICLE_5,
    CONFIG.ARTICLE_6
]


def embed_query(query, model="text-embedding-3-small"):
    response = openai.embeddings.create(
        input=[query],
        model=model
    )
    return response.data[0].embedding


def retrieve_similar_chunks(query_embedding, collection, top_k=10):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "distances", "metadatas"],
        where={"source": {"$in": selected_sources}},
    )
    return results["documents"][0], results["metadatas"][0]


def build_prompt(query, retrieved_chunks, metadatas, articles):
    # Extract chunks from any of the specified articles
    article_chunks = []

    for chunk, meta in zip(retrieved_chunks, metadatas):
        if meta.get("source") in articles:
            article_chunks.append(chunk.strip())

    if not article_chunks:
        article_text = "No relevant article content found."
    else:
        article_text = "\n\n".join(article_chunks)
    prompt = f"""
<EXCERPT>
{article_text}
</EXCERPT>

QUESTION: 
{query}
"""
    return dedent(prompt).strip()


def answer_query(user_prompt, system_prompt, model):
    response = openai.chat.completions.create(
        model=model,
        messages=[
            {"role": "system",
             "content": system_prompt},
            {"role": "user",
             "content": user_prompt}
        ]
    )
    return response.choices[0].message.content.strip()


def build_system_prompt() -> str:
    prompt = dedent(f"""
You are “ClinQA-RAG”, a clinical question-answering assistant.

Use ONLY the content inside the <EXCERPT></EXCERPT> tags to answer. Do NOT use outside knowledge, assumptions, or inference.

Only answer if the QUESTION is about **pterygium** (surfer’s eye) AND the excerpt clearly discusses pterygium.
If the QUESTION mentions any other eye condition (e.g., conjunctivitis, blepharitis, stye, dry eye) or does not mention pterygium, respond  with:
"I don't know based on the provided information."
Do not generalize from overlapping eye-care advice (e.g., sunglasses, artificial tears) unless the excerpt explicitly ties it to pterygium.


If the answer is in the excerpt, respond with:
Answer: <concise evidence-based reply, max 200 words>  

Think step-by-step internally, but do not show your reasoning.

Examples:

<EXCERPT>
Metformin is the first-line therapy for type 2 diabetes.
</EXCERPT>

Question:
Is insulin first-line therapy for type 2 diabetes?

Response:
I don't know based on the provided information.

<EXCERPT>
Patients with CKD and albuminuria benefit from ACE inhibitors.
</EXCERPT>

Question:
What is recommended for CKD patients with albuminuria?

Response:
Answer: ACE inhibitors are recommended for patients with CKD and albuminuria.  

    """).strip()
    return prompt


if __name__ == '__main__':
    webpage_chunks_collection = client.get_collection(name=CONFIG.COLLECTION)
    _model = "gpt-3.5-turbo"

    questions = [
        "Does UV exposure cause pterygium?",
        "What are the main symptoms of pterygium?",
        "How is pterigiu diagnosed?",
        "What treatments are available for pterygium?",
        "What is the long-term outlook for patients with pterygium?",
        "How can conjunctivitis be prevented?"
    ]

    for query_text in questions:
        print(f"\nQUESTION: {query_text}")
        embedded_query = embed_query(query_text.strip())
        top_chunks, meta_data = retrieve_similar_chunks(
            query_embedding=embedded_query,
            collection=webpage_chunks_collection
        )
        prompt_text = build_prompt(
            query=query_text,
            retrieved_chunks=top_chunks,
            metadatas=meta_data,
            articles=selected_sources
        )
        _system_prompt = build_system_prompt()
        answer = answer_query(
            user_prompt=prompt_text,
            system_prompt=_system_prompt,
            model=_model
        )
        print(answer)

