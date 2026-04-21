from lrz_docs.search import search_chunks


def test_hybrid_search_combines_keyword_and_semantic():
    chunks = [
        {
            "chunk_id": "a#0001",
            "title": "Access",
            "url": "https://doku.lrz.de/access.html",
            "heading_path": ["Login"],
            "text": "2FA recovery token via TAN list",
        },
        {
            "chunk_id": "b#0001",
            "title": "Jobs",
            "url": "https://doku.lrz.de/jobs.html",
            "heading_path": ["Slurm"],
            "text": "Submit serial jobs with sbatch",
        },
    ]
    vectors = {"a#0001": [1.0, 0.0], "b#0001": [0.0, 1.0]}
    results = search_chunks("2FA recovery", chunks, query_vector=[1.0, 0.0], vectors=vectors, mode="hybrid")
    assert results[0]["chunk_id"] == "a#0001"
    assert results[0]["keyword_score"] > 0
    assert results[0]["semantic_score"] == 1.0


def test_hybrid_search_does_not_drop_keyword_hit_for_negative_semantic_score():
    chunks = [
        {
            "chunk_id": "a#0001",
            "title": "Access",
            "url": "https://doku.lrz.de/access.html",
            "heading_path": ["Login"],
            "text": "2FA recovery token via TAN list",
        },
        {
            "chunk_id": "b#0001",
            "title": "Jobs",
            "url": "https://doku.lrz.de/jobs.html",
            "heading_path": ["Slurm"],
            "text": "Submit serial jobs with sbatch",
        },
    ]
    vectors = {"a#0001": [-1.0, 0.0], "b#0001": [1.0, 0.0]}

    results = search_chunks("2FA recovery", chunks, query_vector=[1.0, 0.0], vectors=vectors, mode="hybrid")

    assert any(result["chunk_id"] == "a#0001" for result in results)
