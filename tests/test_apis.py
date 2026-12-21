import requests

from src.settings import API_URLS


def test_exchange_apis():
    for api in API_URLS:
        r = requests.get(api, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)

        assert r.status_code == 200
        assert isinstance(r.json(), dict)
