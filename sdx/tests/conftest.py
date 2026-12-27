import os
import warnings

import numpy as np
import pytest

os.environ.setdefault("MNE_LOGGING_LEVEL", "WARNING")
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)


@pytest.fixture
def rng():
    return np.random.default_rng(12345)
