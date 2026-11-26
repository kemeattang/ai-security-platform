import tiktoken

from functools import lru_cache


MAX_INPUT_TOKENS = 2000
MAX_OUTPUT_TOKENS = 200
MAX_TOTAL_TOKENS = 2100


@lru_cache(maxsize=1)
def get_tokenizer():
    return tiktoken.get_encoding("o200k_base")


def count_tokens(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    tokenizer = get_tokenizer()

    return len(
        tokenizer.encode(
            text,
            disallowed_special=()
        )
    )


def inspect_token_budget(
    prompt: str,
    max_new_tokens: int = 50,
) -> dict:

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    if (
        type(max_new_tokens) is not int
        or not 1 <= max_new_tokens <= MAX_OUTPUT_TOKENS
    ):
        raise ValueError("Invalid output token limit")

    input_tokens = count_tokens(prompt)
    total_tokens = input_tokens + max_new_tokens

    result = {
        "allowed": True,
        "input_tokens": input_tokens,
        "requested_output_tokens": max_new_tokens,
        "total_token_budget": total_tokens,
        "reason": "within token budget",
    }

    if input_tokens > MAX_INPUT_TOKENS:
        result["allowed"] = False
        result["reason"] = "input token limit exceeded"

    elif total_tokens > MAX_TOTAL_TOKENS:
        result["allowed"] = False
        result["reason"] = "total token budget exceeded"

    return result
