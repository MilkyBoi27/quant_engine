from pathlib import Path


def ensure_directory(path):

    Path(path).mkdir(
        parents=True,
        exist_ok=True
    )


def flatten(dictionary):

    result = {}

    for k, v in dictionary.items():

        if isinstance(v, dict):

            for kk, vv in v.items():

                result[f"{k}_{kk}"] = vv

        else:

            result[k] = v

    return result