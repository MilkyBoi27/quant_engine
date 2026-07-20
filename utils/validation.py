def ensure_keys(data, required):

    for key in required:

        if key not in data:

            raise ValueError(
                f"Missing {key}"
            )