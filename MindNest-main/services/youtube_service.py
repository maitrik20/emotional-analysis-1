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
            {"id": "inpok4MKVLM", "title": "5-Minute Mindfulness Meditation"},
            {"id": "ZToicYcHIOU", "title": "10-Minute Guided Meditation for Stress Relief"},
            {"id": "O-6f5wQXSu8", "title": "Relaxing Music for Stress Relief"},
            {"id": "1ZYbU82GVz4", "title": "Breathing Exercises for Anxiety Relief"},
            {"id": "aXItOY0sLRY", "title": "Guided Meditation for Inner Peace"},
        ]

    def get_dynamic_videos(self, categories: list[str]) -> list[dict]:
        if not self.api_key:
            logger.warning("YOUTUBE_API_KEY is not set. Using fallback videos.")
            return self._get_fallback_videos(categories)

        if not categories:
            categories = ["mindfulness meditation", "calming music"]
            
        videos = []
        seen_ids = set()
        # Try to fetch up to 5 results per category and pick randomly, max 2 categories
        for category in categories[:2]:
            try:
                params = {
                    "part": "snippet",
                    "q": category,
                    "type": "video",
                    "videoEmbeddable": "true",
                    "maxResults": 5,
                    "regionCode": "IN",
                    "key": self.api_key
                }
                response = requests.get(self.base_url, params=params, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    items = data.get("items", [])
                    # Filter duplicates and pick randomly
                    valid_items = [i for i in items if i["id"].get("videoId") and i["id"]["videoId"] not in seen_ids]
                    if valid_items:
                        item = random.choice(valid_items)
                        video_id = item["id"]["videoId"]
                        seen_ids.add(video_id)
                        videos.append({
                            "id": video_id,
                            "title": item["snippet"]["title"]
                        })
                else:
                    logger.error(f"YouTube API failed with {response.status_code}: {response.text}")
                    
            except Exception as e:
                logger.error(f"Error fetching YouTube video for '{category}': {str(e)}")
                
        if not videos:
            return self._get_fallback_videos(categories)
            
        return videos

    def _get_fallback_videos(self, categories=None):
        """Emotion-aware offline YouTube fallbacks."""
        fallback_db = {
            "happy": [
                {"id": "ZbZSe6N_BXs", "title": "Happy - Pharrell Williams"},
                {"id": "ru0K8uYEZWw", "title": "Can't Stop the Feeling - Justin Timberlake"},
                {"id": "pXRviuL6vMY", "title": "Stressed Out - Twenty One Pilots"},
                {"id": "09R8_2nJtjg", "title": "Sugar - Maroon 5"}
            ],
            "calm": [
                {"id": "inpok4MKVLM", "title": "5-Minute Mindfulness Meditation"},
                {"id": "ZToicYcHIOU", "title": "10-Minute Guided Meditation for Stress Relief"},
                {"id": "eKFTSSKCzWA", "title": "Relaxing Nature Sounds"},
                {"id": "1ZYbU82GVz4", "title": "Breathing Exercises for Anxiety Relief"},
                {"id": "aXItOY0sLRY", "title": "Guided Meditation for Inner Peace"}
            ],
            "sad": [
                {"id": "hLQl3WQQoQ0", "title": "Someone Like You - Adele"},
                {"id": "k4V3Mo61fJM", "title": "Fix You - Coldplay"},
                {"id": "WpYeekQkAdc", "title": "The Scientist - Coldplay"},
                {"id": "QGJuMBdaqIw", "title": "Katy Perry - Firework"}
            ]
        }
        
        selected_category = "calm"
        if categories:
            query_str = " ".join(categories).lower()
            if any(w in query_str for w in ["happy", "upbeat", "joy", "positive", "energy", "party", "dance"]):
                selected_category = "happy"
            elif any(w in query_str for w in ["sad", "gentle", "comforting", "hopeful", "healing", "lonely"]):
                selected_category = "sad"
            elif any(w in query_str for w in ["anger", "calming", "peaceful", "relaxing", "anxiety", "focus"]):
                selected_category = "calm"
                
        return random.sample(fallback_db[selected_category], min(2, len(fallback_db[selected_category])))

youtube_service = YouTubeService()
