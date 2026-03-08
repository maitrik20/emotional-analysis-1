import os
from dotenv import load_dotenv
load_dotenv()

from services.nlp_analysis import nlp_service
import json

text1 = "I am so angry right now, I want to break everything. My boss screamed at me and it was so unfair!"
print("Testing Text 1 (Angry)...")
try:
    res1 = nlp_service.analyze_text(text1)
    print(json.dumps(res1, indent=2))
except Exception as e:
    print("Error:", e)

print("-" * 40)

text2 = "I feel amazing today, the weather is beautiful and I am so happy!"
print("Testing Text 2 (Happy)...")
try:
    res2 = nlp_service.analyze_text(text2)
    print(json.dumps(res2, indent=2))
except Exception as e:
    print("Error:", e)

