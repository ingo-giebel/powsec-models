"""Lock one candidate using only completed pre-1990 outcomes."""

from data15 import HERE, NEW, equities, archive, predict, scores, save, options
import numpy as np


def main(a):
    p = equities(a, 1990)
    out = archive(a, p, "val")
    new, _, audit = predict(a, p, "val", range(1960, 1990, 5), 5, NEW)
    out.update(new)
    mask = (p.days.year >= 1960) & np.isfinite(p.X).all(2) & np.isfinite(p.Y)
    mask[50:] = False
    result = scores(out, mask, p)
    result["refits"] = audit
    result["candidate"] = min(NEW, key=lambda k: result["models"][k]["bits"])
    save(HERE / "val15.json", result)
    print(result)


if __name__ == "__main__" and (args := options()):
    main(args)
