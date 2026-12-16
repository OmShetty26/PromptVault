from models import Prompt


def search_similar_prompts(db, user_id, embedding, limit):
    distance = Prompt.embedding.cosine_distance(embedding)

    results = (
        db.query(
            Prompt,
            distance.label("distance")
        )
        .filter(
            Prompt.user_id == user_id,
            Prompt.embedding.isnot(None)
        )
        .order_by(distance)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": prompt.id,
            "title": prompt.title,
            "category": prompt.category,
            "content": prompt.content,
            "similarity": 1.0 - float(distance_value),
        }
        for prompt, distance_value in results
    ]