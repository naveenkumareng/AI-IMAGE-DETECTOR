import urllib.request

routes = ["http://localhost:8000/login", "http://localhost:8000/register"]

for url in routes:
    try:
        req = urllib.request.Request(url, method='GET')
        with urllib.request.urlopen(req) as response:
            print(f"{url}: {response.status}")
    except Exception as e:
        print(f"{url}: Failed - {e}")
