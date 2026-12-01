import pytest

from app.embeddings.guard import (
    EmbeddingGuard,
    EmbeddingGuardError,
)


class FakeTokenizer:

    model_max_length = 256

    def __call__(self, text, **kwargs):

        assert kwargs["truncation"] is False
        assert kwargs["add_special_tokens"] is True

        return {
            "input_ids": [101] + [1] * len(text) + [102]
        }


class FakeModel:

    max_seq_length = 256
    tokenizer = FakeTokenizer()


@pytest.fixture
def guard():
    return EmbeddingGuard(FakeModel())


@pytest.mark.parametrize(
    "size,expected",
    [
        (10, True),
        (253, True),
        (254, True),
        (255, False),
        (400, False),
    ],
)
def test_token_budget(guard, size, expected):

    result = guard.inspect("x" * size)

    assert result.allowed == expected
    assert result.token_count == size + 2
    assert result.token_limit == 256


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        None,
        123,
        b"invalid",
        "x" * 1001,
    ],
)
def test_invalid_input(guard, text):

    with pytest.raises(EmbeddingGuardError):
        guard.inspect(text)


def test_enforce_allowed(guard):

    result = guard.enforce("Kubernetes")

    assert result.allowed is True


def test_enforce_rejected(guard):

    with pytest.raises(
        EmbeddingGuardError,
        match="Embedding token limit exceeded",
    ):
        guard.enforce("x" * 255)


def test_missing_tokenizer():

    model = FakeModel()
    model.tokenizer = None

    with pytest.raises(EmbeddingGuardError):
        EmbeddingGuard(model)


@pytest.mark.parametrize(
    "limit",
    [0, -1, 512, None, True],
)
def test_invalid_model_limit(limit):

    model = FakeModel()
    model.max_seq_length = limit

    with pytest.raises(EmbeddingGuardError):
        EmbeddingGuard(model)


def test_incompatible_tokenizer():

    model = FakeModel()
    model.tokenizer = FakeTokenizer()
    model.tokenizer.model_max_length = 128

    with pytest.raises(EmbeddingGuardError):
        EmbeddingGuard(model)


def test_tokenizer_failure():

    class BrokenTokenizer(FakeTokenizer):

        def __call__(self, text, **kwargs):
            raise RuntimeError(
                "Synthetic sensitive internal error"
            )

    model = FakeModel()
    model.tokenizer = BrokenTokenizer()

    guard = EmbeddingGuard(model)

    with pytest.raises(EmbeddingGuardError) as error:
        guard.inspect("Kubernetes")

    assert str(error.value) == (
        "Embedding tokenization failed"
    )


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"input_ids": []},
        {"input_ids": "invalid"},
        {"input_ids": [True]},
        {"input_ids": [-1]},
    ],
)
def test_malformed_tokenizer_response(response):

    class BrokenTokenizer(FakeTokenizer):

        def __call__(self, text, **kwargs):
            return response

    model = FakeModel()
    model.tokenizer = BrokenTokenizer()

    guard = EmbeddingGuard(model)

    with pytest.raises(EmbeddingGuardError):
        guard.inspect("Kubernetes")
