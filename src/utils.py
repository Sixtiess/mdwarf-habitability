import numpy as np

def plain(v):
    """Strip astropy masking and return a plain float numpy array (or scalar)."""
    return np.asarray(getattr(v, "unmasked", v), dtype=float)

