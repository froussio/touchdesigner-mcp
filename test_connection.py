import httpx

r = httpx.post("http://localhost:9980/exec", json={"code": "respond('hello')"})
print("Status:", r.status_code)
print("Response:", r.text)
