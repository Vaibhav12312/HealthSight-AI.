import pytest
from apps.rag.services.chroma_service import ChromaService
from apps.rag.services.embedding_service import EmbeddingService


@pytest.mark.integration
class TestChromaDBVectorStore:
    def test_upsert_query_metadata_filter_and_delete(self, tmp_path):
        chroma = ChromaService(mode="persistent", persist_directory=str(tmp_path), collection_name="test_hs_col")
        emb = EmbeddingService(provider="mock")
        docs = [
            "Resting blood pressure measurement requires five minutes of quiet rest.",
            "Sepsis triage evaluates hypotension, tachycardia, and low oxygen saturation.",
        ]
        vecs = emb.embed_texts(docs)
        count = chroma.upsert_chunks(
            ids=["doc1_c0", "doc2_c0"], documents=docs, embeddings=vecs,
            metadatas=[
                {"document_id": "doc1", "source_title": "BP Guide", "source_type": "txt"},
                {"document_id": "doc2", "source_title": "Sepsis Guide", "source_type": "pdf"},
            ],
        )
        assert count == 2
        hits = chroma.query_similar(query_embedding=emb.embed_query("blood pressure"), top_k=2, where={"source_type": "txt"})
        assert len(hits) == 1 and hits[0]["metadata"]["document_id"] == "doc1"
        chroma.delete_by_document_id("doc1")
        assert chroma.collection_stats()["vector_count"] == 1
