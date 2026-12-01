from unittest.mock import Mock

import pytest

from app.embeddings.local import (
    LocalEmbeddingProvider,
    EmbeddingProviderError,
)


class FakeTokenizer:

    model_max_length = 256

    def __call__(self, text, **kwargs):

        return {
            "input_ids": [101] + [1] * len(text) + [102]
        }


@pytest.fixture
def model():

    instance = Mock()

    instance.max_seq_length = 256
    instance.tokenizer = FakeTokenizer()

    instance.get_sentence_embedding_dimension.return_value = 384

    instance.encode.return_value.tolist.return_value = (
        [1.0] + [0.0] * 383
    )

    return instance


def test_valid_embedding(model):

    provider = LocalEmbeddingProvider(model=model)

    vector = provider.embed("Kubernetes")

    assert len(vector) == 384

    model.encode.assert_called_once_with(
        "Kubernetes",
        normalize_embeddings=True,
    )


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        None,
        "!" * 255,
        "x" * 1001,
    ],
)
def test_rejected_input_never_reaches_model(model, text):

    provider = LocalEmbeddingProvider(model=model)

    with pytest.raises(EmbeddingProviderError):
        provider.embed(text)

    model.encode.assert_not_called()


def test_exact_token_boundary(model):

    provider = LocalEmbeddingProvider(model=model)

    provider.embed("!" * 254)

    model.encode.assert_called_once()


def test_incompatible_dimensions(model):

    model.get_sentence_embedding_dimension.return_value = 768

    with pytest.raises(EmbeddingProviderError):
        LocalEmbeddingProvider(model=model)


def test_unverified_model_identity(model):

    provider = LocalEmbeddingProvider(model=model)

    with pytest.raises(
        EmbeddingProviderError,
        match="Unverified embedding model identity",
    ):
        _ = provider.model_identity


def test_inference_error_sanitization(model):

    model.encode.side_effect = RuntimeError(
        "Synthetic sensitive internal error"
    )

    provider = LocalEmbeddingProvider(model=model)

    with pytest.raises(EmbeddingProviderError) as error:
        provider.embed("Kubernetes")

    assert str(error.value) == "Embedding generation failed"
