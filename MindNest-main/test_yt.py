import os
from dotenv import load_dotenv

load_dotenv()

from services.youtube_service import youtube_service

print("Testing YouTube Service...")
res = youtube_service.get_dynamic_videos(["happy dance", "uplifting vlog"])
print(res)
