import pytest

from unittest.mock import Mock

from app.security.token_guard import (
    count_tokens,
    inspect_token_budget,
)
from app.llm.service import (
    LLMService,
    TokenBudgetExceeded,
)
from app.llm.mock import MockLLMProvider


def test_token_count():
    assert count_tokens("Hello world") == 2


def test_empty_text_token_count():
    assert count_tokens("") == 0


def test_unicode_tokenization():
    assert count_tokens("🚀🔐🤖") > 0


def test_normal_prompt_allowed():
    result = inspect_token_budget(
        "Explain Kubernetes",
        50,
    )

    assert result["allowed"] is True


def test_input_token_limit():
    result = inspect_token_budget(
        "hello " * 2500,
        50,
    )

    assert result["allowed"] is False
    assert result["reason"] == "input token limit exceeded"


def test_combined_token_limit():
    result = inspect_token_budget(
        "hello " * 1950,
        200,
    )

    assert result["allowed"] is False
    assert result["reason"] == "total token budget exceeded"


def test_input_budget_boundary():
    prompt = "hello" + " hello" * 1999

    assert count_tokens(prompt) == 2000

    result = inspect_token_budget(prompt, 100)

    assert result["allowed"] is True
    assert result["total_token_budget"] == 2100


def test_total_budget_boundary_exceeded():
    prompt = "hello" + " hello" * 1999

    result = inspect_token_budget(prompt, 101)

    assert result["allowed"] is False


@pytest.mark.parametrize("value", [
    0,
    201,
    -1,
    True,
    1.5,
    "50",
])
def test_invalid_output_token_limits(value):
    with pytest.raises(ValueError):
        inspect_token_budget("Hello", value)


def test_empty_prompt_rejected():
    with pytest.raises(ValueError):
        inspect_token_budget("   ", 50)


def test_service_returns_token_budget():
    service = LLMService(MockLLMProvider())

    result = service.generate("Hello world", 50)

    assert result["token_budget"]["input_tokens"] == 2
    assert result["token_budget"]["allowed"] is True


def test_provider_not_called_when_budget_exceeded():
    provider = Mock()
    service = LLMService(provider)

    with pytest.raises(TokenBudgetExceeded):
        service.generate(
            "hello " * 2500,
            50,
        )

    provider.generate.assert_not_called()


def test_provider_called_when_budget_allowed():
    provider = Mock()
    provider.generate.return_value = "Test response"

    service = LLMService(provider)

    service.generate("Hello world", 50)

    provider.generate.assert_called_once_with(
        prompt="Hello world",
        max_new_tokens=50,
    )
