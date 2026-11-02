from collections.abc import Iterator

import pytest
from requests import Session


@pytest.fixture
def api_client() -> Iterator[Session]:
    # A Requests Session reuses connections and common configuration. Function
    # scope gives each API test its own cookies and client state.
    with Session() as client:
        # Accept describes the response format we prefer. It is different from
        # Content-Type, which describes the format of a message's actual body.
        client.headers.update({"Accept": "application/json"})
        yield client
        # The context manager closes the session even when an assertion fails.
