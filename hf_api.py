import json
import requests

url = "https://huggingface.co/docs/hub/en/api"
response = requests.get(url)

data = response.json()
output_file = "hugging_face_models.json"
with open(output_file, "w") as f:
    json.dump(data, f, indent=4)

print(f"Data saved to {output_file}")
