import os
from dotenv import load_dotenv

load_dotenv()

from services.spotify_service import spotify_service
import json

print("Testing Spotify Service Search...")
res = spotify_service.get_dynamic_recommendations(["uplifting happy pop hindi", "relaxing acoustic sad indian", "focus ambient study beats"])
print(json.dumps(res, indent=2))
