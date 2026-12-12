from sentence_transformers import SentenceTransformer
from functools import lru_cache
from html.parser import HTMLParser
import numpy as np


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )


class PromptHTMLParser(HTMLParser):
    BLOCK_TAGS = {
        "p", "div", "li", "h1", "h2", "h3",
        "h4", "h5", "h6", "blockquote"
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)

        # Handle a Tiptap variable node specially.
        if attributes.get("data-type") == "variable":
            variable_name = attributes.get("data-name")

            if variable_name:
                self.parts.append(f" {{{{{variable_name}}}}} ")

            # Ignore the variable's displayed value and its child text.
            self.skip_depth += 1
            return

        # Ignore script/style content if present.
        if tag in {"script", "style"}:
            self.skip_depth += 1
            return

        if self.skip_depth:
            return

        if tag in self.BLOCK_TAGS or tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.skip_depth:
            if tag in {"script", "style"}:
                self.skip_depth -= 1
            elif tag not in {"br", "img", "hr"}:
                self.skip_depth -= 1
            return

        if tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)

    def get_text(self):
        text = "".join(self.parts)

        # Normalize whitespace without destroying paragraph boundaries.
        lines = [line.strip() for line in text.splitlines()]
        lines = [line for line in lines if line]

        return "\n".join(lines)


def html_to_text(content: str) -> str:
    if not content:
        return ""

    parser = PromptHTMLParser()
    parser.feed(content)
    parser.close()

    return parser.get_text()


def build_prompt_embedding_text(
    title: str,
    category: str,
    content: str
) -> str:

    clean_content = html_to_text(content)

    parts = [
        f"Title: {title.strip()}" if title else "",
        f"Category: {category.strip()}" if category else "",
        f"Content: {clean_content}" if clean_content else ""
    ]

    return "\n".join(part for part in parts if part)


def generate_embedding(title, category, content):
    text = build_prompt_embedding_text(title, category, content)

    if not text.strip():
        return None

    model = get_embedding_model()

    embedding = model.encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    if len(embedding) != 384:
        raise ValueError("Expected a 384-dimensional embedding")

    if not np.isfinite(embedding).all():
        raise ValueError("Embedding contains invalid values")

    return embedding.tolist()


embedding = generate_embedding(
    title="Password Reset",
    category="Account Management",
    content="<p>How can I reset my password?</p>"
)

print(len(embedding))
print(embedding[:5])