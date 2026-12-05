import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from fake_server import KEY, FakeServer  # noqa: E402

from lumantir import Lumantir  # noqa: E402


@pytest.fixture
def server():
    s = FakeServer()
    yield s
    s.close()


@pytest.fixture
def paid_server():
    s = FakeServer(plan="agents")
    yield s
    s.close()


@pytest.fixture
def lm(server):
    c = Lumantir(KEY, base_url=server.url)
    yield c
    c.close()
