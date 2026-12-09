import requests
from datetime import datetime


def check_api(name, url, timeout=5, slow_ms=1000):

    result = {
        "name": name,
        "url": url,
        "checked_at": datetime.now().isoformat(),
        "status_code": None,
        "response_ms": None,
        "outcome": None,
        "error": None
    }

    try:
        response = requests.get(url, timeout=timeout)

        response_ms = response.elapsed.total_seconds() * 1000

        result["status_code"] = response.status_code
        result["response_ms"] = round(response_ms, 2)

        if response.status_code >= 500:
            result["outcome"] = "server_error"

        elif response.status_code >= 400:
            result["outcome"] = "client_error"

        elif response_ms > slow_ms:
            result["outcome"] = "slow"

        else:
            result["outcome"] = "ok"

    except requests.exceptions.Timeout:
        result["outcome"] = "timeout"
        result["error"] = "API request timed out"

    except requests.exceptions.ConnectionError:
        result["outcome"] = "connection_error"
        result["error"] = "Unable to connect to API"

    except requests.exceptions.RequestException as error:
        result["outcome"] = "error"
        result["error"] = str(error)

    return result