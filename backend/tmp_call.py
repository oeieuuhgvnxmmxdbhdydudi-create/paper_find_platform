import requests
r = requests.get('http://127.0.0.1:8000/api/search?q=copula&size=3', timeout=10)
print(r.status_code)
print(r.text[:2000])
