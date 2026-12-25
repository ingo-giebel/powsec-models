"""Round 13: common settings."""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import json, re; from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parents[1]; D = HERE / "data"; H, DEPTH = 63, .10; STEP = 5
