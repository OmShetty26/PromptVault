
import numpy as np
import pytest

from services import embedding_service
from services.embedding_service import html_to_text


class FakeModel:
    def __init__(self, output):
        self.output = output

    def encode(self, *args, **kwargs):
        return self.output


def test_generate_embedding_rejects_wrong_dimensions(monkeypatch):
    fake_model = FakeModel(np.zeros(100))

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: fake_model  
    )

    with pytest.raises(ValueError):
        embedding_service.generate_embedding(
            title="Test",
            category="Testing",
            content="Test content"
        )



def test_generate_embedding_rejects_non_finite_values(monkeypatch):
    fake_model = FakeModel(np.full(384, np.nan))

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: fake_model
    )

    with pytest.raises(ValueError):
        embedding_service.generate_embedding(
            title="Test",
            category="Testing",
            content="Test content"
        )



def test_html_to_text_preserves_variable_placeholder():
    html = """
    <p>here is a new <span data-name="audience" data-value="Alex" data-type="variable">{{audience}}</span>. And there is no more. </p>
    """

    result = html_to_text(html)

    assert "{{audience}}" in result
    assert "Alex" not in result


def test_html_to_text_removes_formatting():
    html = "<p>Hello <strong>world</strong>.</p>"

    result = html_to_text(html)

    assert result.strip() == "Hello world."


def test_html_to_text_preserves_paragraph_separation():
    html = "<p>First paragraph.</p><p>Second paragraph.</p>"

    result = html_to_text(html)

    assert "First paragraph." in result
    assert "Second paragraph." in result
    assert "\n" in result


def test_html_to_text_different_variable_values():
    html_1 = """<p>here is a new <span data-name="audience" data-value="student" data-type="variable">{{audience}}</span>. And there is no more.</p>"""

    html_2 = """<p>here is a new <span data-name="audience" data-value="teachers" data-type="variable">{{audience}}</span>. And there is no more.</p>"""

    result_1 = html_to_text(html_1)
    result_2 = html_to_text(html_2)

    assert result_1 == result_2
    assert "{{audience}}" in result_1
    assert "student" not in result_1
    assert "teachers" not in result_2


def test_generate_embedding_returns_none_for_empty_content(monkeypatch):
    def fail_if_called():
        pytest.fail("Model should not load for empty content")

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        fail_if_called
    )

    result = embedding_service.generate_embedding(
        title="",
        category="",
        content=""
    )

    assert result is None