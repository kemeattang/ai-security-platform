from dataclasses import dataclass


MAX_EMBEDDING_CHARS = 1000
EXPECTED_MODEL_TOKEN_LIMIT = 256


class EmbeddingGuardError(ValueError):
    pass


@dataclass(frozen=True)
class EmbeddingBudget:

    allowed: bool
    token_count: int
    token_limit: int
    reason: str


class EmbeddingGuard:

    def __init__(self, model):

        tokenizer = getattr(model, "tokenizer", None)
        model_limit = getattr(model, "max_seq_length", None)

        if tokenizer is None:
            raise EmbeddingGuardError(
                "Embedding tokenizer unavailable"
            )

        tokenizer_limit = getattr(
            tokenizer,
            "model_max_length",
            None,
        )

        if (
            type(model_limit) is not int
            or model_limit != EXPECTED_MODEL_TOKEN_LIMIT
        ):
            raise EmbeddingGuardError(
                "Unexpected model token limit"
            )

        if (
            type(tokenizer_limit) is not int
            or tokenizer_limit < model_limit
        ):
            raise EmbeddingGuardError(
                "Incompatible tokenizer limit"
            )

        self.tokenizer = tokenizer
        self.token_limit = model_limit

    def inspect(self, text: str) -> EmbeddingBudget:

        if not isinstance(text, str) or not text.strip():
            raise EmbeddingGuardError(
                "Invalid embedding input"
            )

        if len(text) > MAX_EMBEDDING_CHARS:
            raise EmbeddingGuardError(
                "Embedding character limit exceeded"
            )

        try:

            tokens = self.tokenizer(
                text,
                add_special_tokens=True,
                truncation=False,
                verbose=False,
            )["input_ids"]

            if (
                not isinstance(tokens, list)
                or not tokens
                or any(
                    type(token) is not int or token < 0
                    for token in tokens
                )
            ):
                raise ValueError("Invalid token response")

            token_count = len(tokens)

        except Exception:
            raise EmbeddingGuardError(
                "Embedding tokenization failed"
            ) from None

        allowed = token_count <= self.token_limit

        return EmbeddingBudget(
            allowed=allowed,
            token_count=token_count,
            token_limit=self.token_limit,
            reason=(
                "within token budget"
                if allowed
                else "embedding token limit exceeded"
            ),
        )

    def enforce(self, text: str) -> EmbeddingBudget:

        budget = self.inspect(text)

        if not budget.allowed:
            raise EmbeddingGuardError(
                "Embedding token limit exceeded"
            )

        return budget
