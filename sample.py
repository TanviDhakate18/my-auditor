import os

password = os.environ.get("APP_PASSWORD", "")
api_token = os.environ.get("APP_API_TOKEN", "")
user = input("Name: ").strip()

query = "SELECT * FROM users WHERE name = %s"
params = (user,)
print(query, params)
