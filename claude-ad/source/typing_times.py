import numpy as np
TEXT = "make an ad for yourself"
_r = np.random.default_rng(21); _g = _r.uniform(.07, .15, len(TEXT)); _g[[i for i, c in enumerate(TEXT) if c == ' ']] += .09; _g[8] += .25
TYPE = list(1.7 + np.cumsum(_g)); ENTER = 9.15
STEPS = [89.45 + i * .3125 for i in range(8)]
