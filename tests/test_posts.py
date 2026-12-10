import uuid
from datetime import datetime

from fastapi.testclient import TestClient
from sqlmodel import Session

from blog_api.models import Post, PostOut
from blog_api.models.post import CONTENT_MAX_LENGTH, TITLE_MAX_LENGTH
from blog_api.seed import SEED_POSTS, seed_posts


def test_posts_validation_errors(client: TestClient):
    """Verify the possible situations that return 422."""
    valid_body = SEED_POSTS[0].model_dump(mode="json")
    invalid_body = {"Whatever": "Yeah"}
    some_id = uuid.uuid7()
    invalid_id = "not-a-uuid"

    # Test query parameters out of bounds.
    for query in ("limit=101", "limit=0", "offset=-1"):
        response = client.get(f"/posts/?{query}")
        assert response.status_code == 422

    # Test title and content length out of bounds.
    out_of_bounds_bodies = [
        {**valid_body, "title": ""},
        {**valid_body, "title": "x" * (TITLE_MAX_LENGTH + 1)},
        {**valid_body, "content": ""},
        {**valid_body, "content": "x" * (CONTENT_MAX_LENGTH + 1)},
    ]
    for body in out_of_bounds_bodies:
        response = client.post("/posts/", json=body)
        assert response.status_code == 422

        response = client.put(f"/posts/{some_id}", json=body)
        assert response.status_code == 422

    # Test invalid body.
    response = client.post("/posts/", json=invalid_body)
    assert response.status_code == 422

    response = client.put(f"/posts/{some_id}", json=invalid_body)
    assert response.status_code == 422

    # Test invalid id (UUID).
    response = client.put(f"/posts/{invalid_id}", json=valid_body)
    assert response.status_code == 422

    response = client.delete(f"/posts/{invalid_id}")
    assert response.status_code == 422

    response = client.get(f"/posts/{invalid_id}")
    assert response.status_code == 422


def to_json(post: Post) -> dict:
    return PostOut.model_validate(post).model_dump(mode="json")


def test_posts_successful(client: TestClient, session: Session):
    """Verify the possible situations that return 2xx."""
    # Test GET on an empty and populated database.
    response = client.get("/posts/")
    assert response.status_code == 200
    assert response.json() == []

    posts = seed_posts(session)

    response = client.get("/posts/")
    assert response.status_code == 200
    data = response.json()
    assert data == [to_json(post) for post in posts]
    assert all(uuid.UUID(item["id"]).version == 7 for item in data)

    # Test GET pagination with offset and limit.
    for off, lim in [(0, 3), (0, 2), (1, 1), (1, 2), (2, 2)]:
        response = client.get(f"/posts/?offset={off}&limit={lim}")
        assert response.status_code == 200
        assert response.json() == [to_json(post) for post in posts[off : off + lim]]

    # Test PUT to replace a single post.
    original = to_json(posts[0])
    put_body = (
        SEED_POSTS[0]
        .model_copy(update={"title": "Updated title"})
        .model_dump(mode="json")
    )

    response = client.put(f"/posts/{original['id']}", json=put_body)
    assert response.status_code == 200

    updated = response.json()
    assert updated["id"] == original["id"]
    assert updated["title"] == "Updated title"
    assert updated["content"] == original["content"]
    assert updated["created_at"] == original["created_at"]
    assert (
        datetime.fromisoformat(updated["updated_at"]).timestamp()
        > datetime.fromisoformat(original["updated_at"]).timestamp()
    )

    seeded = [
        updated,
        to_json(posts[1]),
        to_json(posts[2]),
    ]  # Expected state after PUT

    # Test POST by appending every seed post.
    created = []
    for post_in in SEED_POSTS:
        body = post_in.model_dump(mode="json")
        response = client.post("/posts/", json=body)
        assert response.status_code == 201

        post = response.json()
        assert {key: post[key] for key in body} == body
        assert uuid.UUID(post["id"]).version == 7

        db_post = session.get(Post, uuid.UUID(post["id"]))
        assert db_post is not None
        assert to_json(db_post) == post

        created.append(post)

    all_ids = [post["id"] for post in seeded + created]
    assert len(set(all_ids)) == len(all_ids)
    assert client.get("/posts/").json() == seeded + created

    # Test GET by ID so every post returns as stored.
    for post in seeded + created:
        response = client.get(f"/posts/{post['id']}")
        assert response.status_code == 200
        assert response.json() == post

    # Test DELETE by removing appended posts one by one while keeping the rest.
    remaining = seeded + created
    assert client.get("/posts/").json() == remaining
    for post in created:
        response = client.delete(f"/posts/{post['id']}")
        assert response.status_code == 204
        assert not response.content

        remaining.remove(post)
        assert client.get("/posts/").json() == remaining

    assert remaining == seeded


def test_posts_not_found(client: TestClient, session: Session):
    """Verify the possible situations that return 404."""
    valid_body = SEED_POSTS[0].model_dump(mode="json")
    not_found = {"detail": "Post not found"}

    def assert_all_404(post_id: uuid.UUID):
        for response in (
            client.get(f"/posts/{post_id}"),
            client.put(f"/posts/{post_id}", json=valid_body),
            client.delete(f"/posts/{post_id}"),
        ):
            assert response.status_code == 404
            assert response.json() == not_found

    # Test missing ID on an empty database.
    missing_id = uuid.uuid7()
    assert_all_404(missing_id)
    assert client.get("/posts/").json() == []

    # Test missing ID on a populated database.
    posts = seed_posts(session)
    before = client.get("/posts/").json()
    assert len(before) == 3

    assert_all_404(missing_id)
    assert client.get("/posts/").json() == before

    # Test a previously valid ID after deletion.
    prev_id = posts[0].id
    response = client.delete(f"/posts/{prev_id}")
    assert response.status_code == 204

    assert_all_404(prev_id)
    assert client.get("/posts/").json() == before[1:]
