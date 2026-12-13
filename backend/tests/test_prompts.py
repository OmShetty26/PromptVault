from tests.helpers import create_prompt, login_user, register_and_login
from models import Prompt
import json

def test_create_prompt_success(client, authenticated_user, db_session):
    embedding = [0.1] * 384

    prompt_payload = {
        "title": "test_prompt_1",
        "content": "This is a sample prompt...",
        "category": "debug",
        "embedding": embedding
    }

    prompt_response = client.post(
        "/api/prompts",
        json=prompt_payload
    )

    assert prompt_response.status_code == 200

    prompt_data = prompt_response.json()

    assert prompt_data["id"] is not None
    assert prompt_data["title"] == prompt_payload["title"]
    assert prompt_data["content"] == prompt_payload["content"]
    assert prompt_data["category"] == prompt_payload["category"]

    db_prompt = db_session.get(Prompt, prompt_data["id"])
    db_session.refresh(db_prompt)

    assert db_prompt is not None
    assert db_prompt.embedding is not None
    assert len(db_prompt.embedding) == 384
    assert list(db_prompt.embedding) == embedding



def test_list_prompts_returns_current_users_prompts(client):
    register_and_login(client, username="user_1")
    prompt_1 = create_prompt(client, title="prompt 1")
    client.post("/auth/logout")

    register_and_login(client, username="user_2")
    prompt_2 = create_prompt(client, title="prompt 2")
    client.post("/auth/logout")

    login_user(client, username="user_1")
    prompts_response = client.get("/api/prompts")
    assert prompts_response.status_code == 200

    prompts_list = prompts_response.json()

    prompt_ids = {prompt["id"] for prompt in prompts_list}

    assert prompt_1["id"] in prompt_ids
    assert prompt_2["id"] not in prompt_ids


def test_get_own_prompt_success(client, authenticated_user):
    user_prompt = create_prompt(client, title="test_prompt", content="Sample text")
    db_response = client.get(f"api/prompts/{user_prompt['id']}")
    assert db_response.status_code == 200

    db_prompt = db_response.json()
    assert user_prompt == db_prompt


def test_update_own_prompt_success(client, authenticated_user):
    upd_payload = {
        "title" : "Updated Test Prompt",
        "content" : "New Sample",
        "category" : "debug"
    }

    og_prompt = create_prompt(client)
    update_response = client.put(f"api/prompts/{og_prompt['id']}", json=upd_payload)
    assert update_response.status_code == 200

    updated_prompt = update_response.json()
    assert updated_prompt['id'] == og_prompt['id']
    assert updated_prompt['title'] == upd_payload['title']
    assert updated_prompt['content'] == upd_payload['content']
    assert updated_prompt['category'] == upd_payload['category']


def test_delete_own_prompt_success(client, authenticated_user):
    user_prompt = create_prompt(client)
    delete_response = client.delete(f"api/prompts/{user_prompt['id']}")
    assert delete_response.status_code == 200

    new_response = client.get(f"api/prompts/{user_prompt['id']}")
    assert new_response.status_code == 404


def test_create_prompt_rejects_invalid_payload(client, authenticated_user):
    payload = {
        "title": "Invalid sample",
        "content": "",
        "category": "debug"
    }
    invalid_response = client.post("/api/prompts", json=payload)
    assert invalid_response.status_code == 400


def test_get_missing_prompt_returns_404(client, authenticated_user):
    missing_response = client.get("api/prompts/99999")
    assert missing_response.status_code == 404


def test_user_cannot_get_another_users_prompt(client):
    register_and_login(client, username="user_1")
    prompt_1 = create_prompt(client, title="prompt 1")
    client.post("/auth/logout")

    register_and_login(client, username="user_2")
    unauth_response = client.get(f"api/prompts/{prompt_1['id']}")
    assert unauth_response.status_code == 404


def test_user_cannot_update_another_users_prompt(client):
    update_payload = {
        "title": "Attempted unauthorized update",
        "content": "Updated sample content",
        "category": "debug",
    }

    register_and_login(client, username="user_1")
    prompt_1 = create_prompt(client, title="prompt 1")
    client.post("/auth/logout")

    register_and_login(client, username="user_2")

    response = client.put(
        f"api/prompts/{prompt_1['id']}",
        json=update_payload,
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_prompt(client):
    register_and_login(client, username="user_1")
    prompt_1 = create_prompt(client, title="prompt 1")
    client.post("/auth/logout")

    register_and_login(client, username="user_2")
    unauth_response = client.delete(f"api/prompts/{prompt_1['id']}")
    assert unauth_response.status_code == 404




def test_create_prompt_succeeds_when_embedding_fails(
    client, authenticated_user, db_session
):
    payload = {
        "title": "Prompt without embedding",
        "content": "This prompt should still be saved.",
        "category": "debug",
        "embedding": None
    }

    response = client.post("/api/prompts", json=payload)

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] is not None
    assert response_data["title"] == payload["title"]

    db_prompt = db_session.get(Prompt, response_data["id"])
    db_session.refresh(db_prompt)

    assert db_prompt is not None
    assert db_prompt.embedding is None




def test_update_prompt_stores_new_embedding_when_content_changes(
    client, authenticated_user, db_session
):
    original_embedding = [0.1] * 384

    original_payload = {
        "title": "Original title",
        "content": "Original content",
        "category": "debug",
        "embedding": original_embedding
    }

    create_response = client.post(
        "/api/prompts",
        json=original_payload
    )

    assert create_response.status_code == 200

    prompt_id = create_response.json()["id"]

    updated_embedding = [0.2] * 384

    update_payload = {
        "title": "Updated title",
        "content": "Updated content",
        "category": "debug",
        "embedding": updated_embedding
    }

    update_response = client.put(
        f"/api/prompts/{prompt_id}",
        json=update_payload
    )

    assert update_response.status_code == 200

    updated_prompt = db_session.get(Prompt, prompt_id)
    db_session.refresh(updated_prompt)

    assert updated_prompt.title == "Updated title"
    assert updated_prompt.content == "Updated content"
    assert list(updated_prompt.embedding) == updated_embedding
    assert list(updated_prompt.embedding) != original_embedding





def test_pinned_update_does_not_change_embedding(
    client, authenticated_user, db_session
):
    original_embedding = [0.1] * 384

    create_response = client.post(
        "/api/prompts",
        json={
            "title": "Test prompt",
            "content": "Original content",
            "category": "debug",
            "embedding": original_embedding
        }
    )

    assert create_response.status_code == 200

    prompt_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/prompts/{prompt_id}/pin",
        json={"is_pinned": True}
    )

    assert update_response.status_code == 200

    updated_prompt = db_session.get(Prompt, prompt_id)
    db_session.refresh(updated_prompt)

    assert updated_prompt.is_pinned is True
    assert list(updated_prompt.embedding) == original_embedding





def test_update_prompt_clears_embedding_when_regeneration_fails(
    client, authenticated_user, db_session
):
    original_embedding = [0.1] * 384

    create_response = client.post(
        "/api/prompts",
        json={
            "title": "Original title",
            "content": "Original content",
            "category": "debug",
            "embedding": original_embedding
        }
    )

    assert create_response.status_code == 200

    prompt_id = create_response.json()["id"]

    original_prompt = db_session.get(Prompt, prompt_id)
    db_session.refresh(original_prompt)

    assert original_prompt.embedding is not None

    update_response = client.put(
        f"/api/prompts/{prompt_id}",
        json={
            "title": "Updated title",
            "content": "Updated content",
            "category": "debug",
            "embedding": None
        }
    )

    assert update_response.status_code == 200

    updated_prompt = db_session.get(Prompt, prompt_id)
    db_session.refresh(updated_prompt)

    assert updated_prompt.title == "Updated title"
    assert updated_prompt.content == "Updated content"
    assert updated_prompt.embedding is None



def test_create_prompt_rejects_wrong_embedding_dimension(
    client, authenticated_user
):
    payload = {
        "title": "Invalid embedding",
        "content": "Sample content",
        "category": "debug",
        "embedding": [0.1] * 383
    }

    response = client.post("/api/prompts", json=payload)

    assert response.status_code == 422


def test_create_prompt_rejects_non_finite_embedding(
    client, authenticated_user
):
    payload = {
        "title": "Invalid embedding",
        "content": "Sample content",
        "category": "debug",
        "embedding": [0.1] * 383 + [float("nan")]
    }

    response = client.post(
        "/api/prompts",
        data=json.dumps(payload, allow_nan=True),
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422



def test_update_without_embedding_changes_preserves_existing_embedding(
    client, authenticated_user, db_session
):
    original_embedding = [0.1] * 384

    create_response = client.post(
        "/api/prompts",
        json={
            "title": "Original title",
            "content": "Original content",
            "category": "debug",
            "embedding": original_embedding
        }
    )

    assert create_response.status_code == 200

    prompt_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/prompts/{prompt_id}",
        json={
            "title": "Original title",
            "content": "Original content",
            "category": "debug",
            "embedding": None
        }
    )

    assert update_response.status_code == 200

    updated_prompt = db_session.get(Prompt, prompt_id)
    db_session.refresh(updated_prompt)

    assert list(updated_prompt.embedding) == original_embedding
