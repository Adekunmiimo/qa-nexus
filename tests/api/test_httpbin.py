from requests import Session


def test_get_echoes_query_parameters(api_client: Session):
    # GET asks for information without a browser. params lets Requests encode
    # the query string rather than us joining values into the URL by hand.
    parameters = {"project": "qa-nexus", "test_type": "api"}
    response = api_client.get(
        "https://httpbin.org/get", params=parameters, timeout=(5, 15)
    )

    # Check status and media type before parsing the response body. JSON parsing
    # alone would not prove success: an error response can contain valid JSON too.
    assert response.status_code == 200, response.text[:300]
    media_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip()
    assert media_type == "application/json"
    body = response.json()
    assert isinstance(body, dict)

    # HTTPBin echoes our request. Compare controlled inputs, avoiding unstable
    # fields such as client IP or headers added by intermediate network services.
    assert body["args"] == parameters
    assert body["headers"]["Accept"] == "application/json"


def test_expected_not_found_response(api_client: Session):
    # This public test endpoint deliberately returns 404; no resource is deleted.
    # It demonstrates a negative response without modifying any server data.
    # Disable redirects so a different route cannot supply the expected status.
    response = api_client.get(
        "https://httpbin.org/status/404", timeout=(5, 15), allow_redirects=False
    )

    # An expected HTTP error is a passing test. Requests does not automatically
    # raise for HTTP 404; raise_for_status() would, so we assert the exact code.
    assert response.status_code == 404, response.text[:300]


def test_post_echoes_json_payload(api_client: Session):
    # A payload is data sent in the request body. These are Python values:
    # Requests encodes True as JSON true and None as JSON null automatically.
    payload = {
        "project": "qa-nexus",
        "test_run": {"name": "API practice", "passed": 3},
        "tags": ["api", "learning"],
        "completed": True,
        "failure": None,
    }
    # json= serializes the dictionary and sets the request Content-Type to
    # application/json. data= with a dictionary would send form fields instead.
    # HTTPBin echoes the request; it does not store a test run in a database.
    response = api_client.post(
        "https://httpbin.org/post", json=payload, timeout=(5, 15)
    )

    # POST does not always mean 201 Created. This endpoint's successful echo
    # response is 200 OK because it does not create a persistent resource.
    assert response.status_code == 200, response.text[:300]
    media_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip()
    assert media_type == "application/json"
    body = response.json()
    assert isinstance(body, dict)

    # Check the entire echoed payload, including nested data, rather than just
    # one field. Ignore unrelated server-generated metadata such as client IP.
    assert body["json"] == payload
    assert body["headers"]["Content-Type"] == "application/json"
    assert body["form"] == {}
