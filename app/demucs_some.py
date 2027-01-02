"""demucs, for the sources named, with the models of a bag that make them: demucs_some.py vocals[,drums...] <demucs's own arguments>.

htdemucs_ft is four models, each the only one heard in one source, and demucs runs all four whatever is asked for. The
vocal of its vocal model alone is the same, sample for sample, for a quarter of the work.  A program of its own, since
demucs is run as one: it can be stopped, and gives its memory back.
"""
import sys
from pathlib import Path

# Run by its path, Python looks for modules beside this file first, where the app has names of its own.
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]


def bag_for(model, wanted):
    """The bag with only the models that have a say in the sources wanted. What it gives for the other sources means nothing."""
    from demucs.apply import BagOfModels

    if not isinstance(model, BagOfModels):
        return model
    wanted = [i for i, source in enumerate(model.sources) if source in wanted]
    keep = [n for n, weights in enumerate(model.weights) if any(weights[i] for i in wanted)]
    if not keep or len(keep) == len(model.models):
        return model
    weights = [list(model.weights[n]) for n in keep]
    for i in range(len(model.sources)):
        if not any(row[i] for row in weights):
            weights[0][i] = 1.0                    # demucs divides by the sum
    return BagOfModels([model.models[n] for n in keep], weights)


def main() -> None:
    from demucs import api, separate

    wanted, whole = sys.argv[1].split(","), api.get_model
    api.get_model = lambda *args, **kwargs: bag_for(whole(*args, **kwargs), wanted)
    separate.main(sys.argv[2:])


if __name__ == "__main__":
    main()
