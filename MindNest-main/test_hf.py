import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
hf_token = os.getenv("HF_TOKEN")

API_URL = "https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-3B-Instruct"
headers = {"Authorization": f"Bearer {hf_token}"}

prompt = """
You are an emotion analysis AI. 
Analyze the text: "I am feeling a bit stressed from work, but looking forward to the weekend."
Return ONLY valid JSON in this format:
{"primary_emotion": "stressed", "intensity": 0.5, "valence": 0.4}
"""

def query(payload):
	response = requests.post(API_URL, headers=headers, json=payload)
	return response.json()
	
output = query({
	"inputs": prompt,
    "parameters": {"max_new_tokens": 100, "return_full_text": False}
})

print(output)
