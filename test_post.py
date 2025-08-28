import requests

url = "http://127.0.0.1:5000/tickets"
data = {
    "subject": "API test",
    "ticket_status": "open",
    "category": "general"
}

resp = requests.post(url, json=data)
print("Status:", resp.status_code)
print("Response:", resp.json())
