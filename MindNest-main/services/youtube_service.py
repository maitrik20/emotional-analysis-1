import os
import requests
import random
import logging

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        self.base_url = "https://www.googleapis.com/youtube/v3/search"

        self.fallback_videos = [
            {"id": "R0iB6oD6a_E", "title": "Anulom Vilom Pranayama (Hindi)"},
            {"id": "jIDcQRLyLiE", "title": "Guided Meditation for Sadness (Hindi)"},
            {"id": "BsVq5R_F6RA", "title": "Processing Anger (Hindi)"}
        ]

    def get_dynamic_videos(self, categories: list[str]) -> list[dict]:
        if not self.api_key:
            logger.warning("YOUTUBE_API_KEY is not set. Using fallback videos.")
            return random.sample(self.fallback_videos, min(2, len(self.fallback_videos)))

        if not categories:
            categories = ["mindfulness meditation", "calming music"]
            
        videos = []
        # Try to fetch 1 video per category, max 2
        for category in categories[:2]:
            try:
                params = {
                    "part": "snippet",
                    "q": category,
                    "type": "video",
                    "videoEmbeddable": "true",
                    "maxResults": 1,
                    "key": self.api_key
                }
                response = requests.get(self.base_url, params=params, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("items"):
                        item = data["items"][0]
                        videos.append({
                            "id": item["id"]["videoId"],
                            "title": item["snippet"]["title"]
                        })
                else:
                    logger.error(f"YouTube API failed with {response.status_code}: {response.text}")
                    
            except Exception as e:
                logger.error(f"Error fetching YouTube video for '{category}': {str(e)}")
                
        if not videos:
            return random.sample(self.fallback_videos, min(2, len(self.fallback_videos)))
            
        return videos

youtube_service = YouTubeService()
