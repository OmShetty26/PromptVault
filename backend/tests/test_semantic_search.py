
from tests.helpers import login_user, register_and_login
import pytest


def test_similar_prompts_are_ranked_correctly(client, authenticated_user):
    query_embedding = [1.0] + [0.0] * 383
    sim_embedding = [0.9] + [0.0] * 383
    diff_embedding = [0.9] * 384

    prompt_payload1 = {
        "title": "test_prompt_1",
        "content": "This is a sample prompt...",
        "category": "debug",
        "embedding": sim_embedding,
    }

    prompt_payload2 = {
        "title": "test_prompt_2",
        "content": "This is a second sample prompt...",
        "category": "debug",
        "embedding": diff_embedding,
    }

    prompt_response1 = client.post("/api/prompts", json=prompt_payload1)
    prompt_response2 = client.post("/api/prompts", json=prompt_payload2)

    assert prompt_response1.status_code == 200
    assert prompt_response2.status_code == 200

    prompt_1 = prompt_response1.json()
    prompt_2 = prompt_response2.json()

    semantic_response = client.post(
        "/api/prompts/semantic-search",
        json={
            "embedding": query_embedding,
            "limit": 10,
        },
    )

    assert semantic_response.status_code == 200

    search_list = semantic_response.json()["results"]

    assert len(search_list) == 2
    assert search_list[0]["id"] == prompt_1["id"]
    assert search_list[0]["title"] == prompt_1["title"]
    assert search_list[0]["content"] == prompt_1["content"]
    assert search_list[0]["category"] == prompt_1["category"]

    assert search_list[1]["id"] == prompt_2["id"]
    assert search_list[1]["title"] == prompt_2["title"]
    assert search_list[1]["content"] == prompt_2["content"]
    assert search_list[1]["category"] == prompt_2["category"]

    assert search_list[0]["similarity"] > search_list[1]["similarity"]
    assert all("embedding" not in prompt for prompt in search_list)


def test_user_isolation_amongst_similar_prompts(client):
    query_embedding = [1.0] + [0.0] * 383

    # This prompt is less similar to the query.
    curr_embedding = [0.9, 0.8, 1.0] + [0.0] * 381

    # This prompt is more similar, but belongs to another user.
    other_embedding = [0.9] + [0.0] * 383

    prompt_payload1 = {
        "title": "test_prompt_user1",
        "content": "This is a sample prompt...",
        "category": "debug",
        "embedding": curr_embedding,
    }

    prompt_payload2 = {
        "title": "test_prompt_user2",
        "content": "This is a second sample prompt...",
        "category": "debug",
        "embedding": other_embedding,
    }

    register_and_login(client, username="user1")
    prompt_response1 = client.post("/api/prompts", json=prompt_payload1)
    assert prompt_response1.status_code == 200
    prompt_1 = prompt_response1.json()

    client.post("/auth/logout")

    register_and_login(client, username="user2")
    prompt_response2 = client.post("/api/prompts", json=prompt_payload2)
    assert prompt_response2.status_code == 200
    prompt_2 = prompt_response2.json()

    client.post("/auth/logout")

    login_user(client, username="user1")

    semantic_response = client.post(
        "/api/prompts/semantic-search",
        json={
            "embedding": query_embedding,
            "limit": 10,
        },
    )

    assert semantic_response.status_code == 200

    search_list = semantic_response.json()["results"]
    search_ids = [prompt["id"] for prompt in search_list]

    assert prompt_1["id"] in search_ids
    assert prompt_2["id"] not in search_ids


def test_semantic_search_rejects_short_embedding(client, authenticated_user):
    response = client.post(
        "/api/prompts/semantic-search",
        json={"embedding": [0.0] * 383, "limit": 10},
    )

    assert response.status_code == 422


def test_semantic_search_rejects_long_embedding(client, authenticated_user):
    response = client.post(
        "/api/prompts/semantic-search",
        json={"embedding": [0.0] * 385, "limit": 10},
    )

    assert response.status_code == 422


@pytest.mark.parametrize("invalid_value", ["NaN", "Infinity"])
def test_semantic_search_rejects_non_finite_values(
    client,
    authenticated_user,
    invalid_value,
):
    embedding = ["0.0"] * 384
    embedding[0] = invalid_value

    raw_embedding = (
        "[" + ",".join(embedding) + "]"
    )

    response = client.post(
        "/api/prompts/semantic-search",
        content=(
            '{"embedding":' + raw_embedding + ',"limit":10}'
        ),
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize("limit", [0, 51])
def test_semantic_search_rejects_invalid_limit(
    client,
    authenticated_user,
    limit,
):
    response = client.post(
        "/api/prompts/semantic-search",
        json={"embedding": [0.0] * 384, "limit": limit},
    )

    assert response.status_code == 422


def test_semantic_search_success_with_empty_results(client, authenticated_user):
    response = client.post(
        "/api/prompts/semantic-search",
        json={"embedding": [0.0] * 384, "limit": 10},
    )

    assert response.status_code == 200
    assert response.json()["results"] == []
    assert response.json()["count"] == 0


def test_semantic_search_unauthenticated_request(client):
    response = client.post(
        "/api/prompts/semantic-search",
        json={"embedding": [0.0] * 384, "limit": 10},
    )

    assert response.status_code == 401
