import requests
r = requests.post("http://127.0.0.1:5000/roundup_payment", json={"user_id":1,"amount":3})
print(r.status_code, r.text)