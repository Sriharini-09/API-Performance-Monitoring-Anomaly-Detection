
from monitor import check_api


def test_successful_api():

    result = check_api(
        "Test API",
        "https://jsonplaceholder.typicode.com/posts/1"
    )

    assert result["outcome"] in ["ok", "slow"]
    assert result["status_code"] == 200


def test_server_error():

    result = check_api(
        "Server Error",
        "https://httpbin.org/status/500"
    )

    assert result["outcome"] == "server_error"
    assert result["status_code"] == 500


def test_client_error():

    result = check_api(
        "Client Error",
        "https://httpbin.org/status/404"
    )

    assert result["outcome"] == "client_error"
    assert result["status_code"] == 404
