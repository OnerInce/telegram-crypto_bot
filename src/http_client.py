import requests

# Seconds for one HTTP call. The function times out after 10 seconds in total.
HTTP_TIMEOUT = 3


def get_json_response(request_url):
    # return json response from request url
    r = requests.get(request_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.json()
