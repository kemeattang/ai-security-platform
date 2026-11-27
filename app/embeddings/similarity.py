import math


def validate_vector(
    vector: list[float],
    expected_dimensions: int,
) -> None:

    if not isinstance(vector, list):
        raise ValueError("Vector must be a list")

    if expected_dimensions < 1:
        raise ValueError("Invalid expected dimensions")

    if len(vector) != expected_dimensions:
        raise ValueError("Invalid vector dimensions")

    for value in vector:

        if type(value) not in (int, float):
            raise ValueError("Invalid vector value")

        try:
            valid = math.isfinite(value)
        except OverflowError:
            valid = False

        if not valid:
            raise ValueError("Non-finite vector value")

    norm = math.hypot(*vector)

    if not math.isfinite(norm) or norm == 0:
        raise ValueError("Invalid vector magnitude")


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:

    validate_vector(vector_a, len(vector_a))
    validate_vector(vector_b, len(vector_a))

    norm_a = math.hypot(*vector_a)
    norm_b = math.hypot(*vector_b)

    similarity = math.fsum(
        (a / norm_a) * (b / norm_b)
        for a, b in zip(vector_a, vector_b)
    )

    return max(-1.0, min(1.0, similarity))
