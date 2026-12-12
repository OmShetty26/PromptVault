
import logging

from database import SessionLocal
from models import Prompt
from services.embedding_service import generate_embedding

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BATCH_SIZE = 8


def backfill_embeddings():
    db = SessionLocal()

    total_found = 0
    successful = 0
    failed = 0
    last_processed_id = None

    try:
        while True:
            query = db.query(Prompt).filter(
                Prompt.embedding.is_(None)
            )

            # Move past records already processed in this run.
            if last_processed_id is not None:
                query = query.filter(Prompt.id > last_processed_id)

            prompts = (
                query
                .order_by(Prompt.id)
                .limit(BATCH_SIZE)
                .all()
            )

            if not prompts:
                break

            total_found += len(prompts)

            logger.info(
                "Processing batch of %s prompts",
                len(prompts)
            )

            for prompt in prompts:
                try:
                    embedding = generate_embedding(
                        title=prompt.title,
                        category=prompt.category,
                        content=prompt.content
                    )

                    if embedding is None:
                        failed += 1
                        logger.warning(
                            "No embedding generated for prompt %s",
                            prompt.id
                        )
                        continue

                    prompt.embedding = embedding
                    successful += 1

                except Exception:
                    failed += 1
                    logger.exception(
                        "Failed to generate embedding for prompt %s",
                        prompt.id
                    )

                    prompt.embedding = None

            # Remember the last ID, including failed records.
            last_processed_id = prompts[-1].id

            # Save this batch.
            db.commit()

            logger.info(
                "Processed through prompt ID %s",
                last_processed_id
            )

        logger.info("Backfill complete")
        logger.info("Total found: %s", total_found)
        logger.info("Successfully embedded: %s", successful)
        logger.info("Failed: %s", failed)

    except Exception:
        db.rollback()
        logger.exception("Backfill failed unexpectedly")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    backfill_embeddings()
