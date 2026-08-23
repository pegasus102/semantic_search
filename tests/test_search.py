from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.embeddings import get_embedding_model
from app.core.vector_store import get_vector_store
from app.core.cache import get_cache


class FakeHit:
    def __init__(self, text, source_file, doc_type, score):
        self.payload = {"text": text, "source_file": source_file, "doc_type": doc_type}
        self.score = score


@pytest.fixture
def mock_embedder():
    mock = MagicMock()
    mock.encode_single.return_value = [0.1] * 384
    return mock


@pytest.fixture
def mock_store():
    mock = MagicMock()
    mock.search.return_value = [
        FakeHit("Sick leave requires a medical certificate.", "hr-policy-leave.md", "HR_POLICY", 0.87),
    ]
    return mock


@pytest.fixture
def mock_cache():
    mock = MagicMock()
    mock.get.return_value = None  # force cache miss by default
    return mock


@pytest.fixture
def client(mock_embedder, mock_store, mock_cache):
    app.dependency_overrides[get_embedding_model] = lambda: mock_embedder
    app.dependency_overrides[get_vector_store] = lambda: mock_store
    app.dependency_overrides[get_cache] = lambda: mock_cache
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_search_cache_miss_calls_embedder_and_store(client, mock_embedder, mock_store, mock_cache):
    response = client.post("/search", json={"query": "how do I take sick leave", "top_k": 5})

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert len(data["results"]) == 1
    assert data["results"][0]["doc_type"] == "HR_POLICY"

    mock_embedder.encode_single.assert_called_once()
    mock_store.search.assert_called_once()
    mock_cache.set.assert_called_once()


def test_search_cache_hit_skips_embedder_and_store(client, mock_embedder, mock_store, mock_cache):
    mock_cache.get.return_value = [
        {
            "text": "Cached result text",
            "source_file": "hr-policy-leave.md",
            "doc_type": "HR_POLICY",
            "score": 0.9,
        }
    ]

    response = client.post("/search", json={"query": "sick leave", "top_k": 5})

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is True
    assert data["results"][0]["text"] == "Cached result text"

    # Critical assertion: cache hit must bypass expensive embedding + vector search
    mock_embedder.encode_single.assert_not_called()
    mock_store.search.assert_not_called()


def test_search_with_doc_type_filter(client, mock_store):
    response = client.post(
        "/search", json={"query": "rollback strategy", "top_k": 3, "doc_type": "RFC"}
    )
    assert response.status_code == 200
    _, kwargs = mock_store.search.call_args
    assert kwargs["filters"] is not None


def test_search_rejects_empty_query(client):
    response = client.post("/search", json={"query": "", "top_k": 5})
    assert response.status_code == 422


def test_search_rejects_invalid_top_k(client):
    response = client.post("/search", json={"query": "test", "top_k": 100})
    assert response.status_code == 422
