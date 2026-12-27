import os
import json
import glob
import requests

meta_files = sorted(glob.glob("output/meta_*.json"))
if not meta_files:
    print("No files to publish.")
    exit(0)

latest_meta = meta_files[-1]
with open(latest_meta, "r", encoding="utf-8") as f:
    data = json.load(f)

access_token = os.environ["GUMROAD_ACCESS_TOKEN"]
product_id = os.environ["GUMROAD_PRODUCT_ID"]
repo = os.environ["GITHUB_REPOSITORY"]
pdf_path = data["file"]

download_url = "https://" + "https://githubusercontent.com" + repo + "/main/" + pdf_path

updated_description = f"""
Latest Edition: {data['title']}

{data['description']}

Direct Download Link for the Latest PDF Edition:
{download_url}
"""

api_url = "https://" + "https://gumroad.com" + product_id
payload = {
    "access_token": access_token,
    "description": updated_description.strip()
}

response = requests.put(api_url, data=payload)

if response.status_code == 200 and response.json().get("success"):
    print("Product updated successfully via API:", data["title"])
else:
    print("Failed to update product:", response.text)
    exit(1)
