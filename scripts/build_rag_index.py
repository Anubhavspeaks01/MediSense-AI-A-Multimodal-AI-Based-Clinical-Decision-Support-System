"""CLI script to ingest curated knowledge-base documents and build the FAISS index."""

from __future__ import annotations

import argparse
from pathlib import Path

from modules.rag_chatbot.chunking.chunker import chunk_document
from modules.rag_chatbot.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from modules.rag_chatbot.ingestion.loader import load_documents_from_dir
from modules.rag_chatbot.retrieval.faiss_store import VectorIndexStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the MediSense AI RAG vector index.")
    parser.add_argument(
        "--docs-dir",
        type=Path,
        default=Path("knowledge_base/documents"),
        help="Directory containing licensed .md/.txt/.json medical reference documents.",
    )
    parser.add_argument(
        "--index-dir",
        type=Path,
        default=Path("knowledge_base/index"),
        help="Output directory for index.faiss and metadata.json.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="BAAI/bge-m3",
        help="Multilingual Sentence Transformers / BGE embedding model name.",
    )
    parser.add_argument("--chunk-size", type=int, default=600)
    parser.add_argument("--chunk-overlap", type=int, default=100)
    args = parser.parse_args()

    documents = load_documents_from_dir(args.docs_dir)
    if not documents:
        raise SystemExit(
            f"No documents found in '{args.docs_dir}'. Place licensed WHO/MedlinePlus/NHS/ICMR "
            "documents there first."
        )

    chunks = []
    for doc in documents:
        chunks.extend(
            chunk_document(doc, chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)
        )

    embedder = SentenceTransformerEmbeddings(model_name=args.model)
    vectors = embedder.embed_texts([chunk.text for chunk in chunks])

    store = VectorIndexStore(args.index_dir)
    store.build_and_save(chunks, vectors)
    print(
        f"Built RAG index at '{args.index_dir}' with {len(chunks)} chunks "
        f"from {len(documents)} docs."
    )


if __name__ == "__main__":
    main()
