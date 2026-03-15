import os
import logging
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import random

logger = logging.getLogger(__name__)

class SpotifyService:
    def __init__(self):
        self._client = None
        self._client_id = os.getenv("SPOTIFY_CLIENT_ID", "")
        self._client_secret = os.getenv("SPOTIFY_CLIENT_SECRET", "")
        
        if not self._client_id or not self._client_secret:
            logger.warning("Spotify Credentials not found in .env. Dynamic recommendations will use fallbacks.")
        else:
            try:
                auth_manager = SpotifyClientCredentials(
                    client_id=self._client_id, 
                    client_secret=self._client_secret
                )
                self._client = spotipy.Spotify(auth_manager=auth_manager)
                logger.info("SpotifyService authenticated successfully.")
            except Exception as e:
                logger.error(f"Failed to authenticate Spotify Service: {e}")

    def get_dynamic_recommendations(self, queries: list[str]):
        """
        Fetches tracks matching emotional text queries derived from the LLM.
        Uses limit=5 and randomly picks from results so different tracks appear each time.
        """
        if not self._client:
            return self._get_fallback_tracks()

        try:
            tracks = []
            seen_ids = set()
            
            # Use Spotify's search endpoint for each query dynamically
            for query in queries[:3]:
                results = self._client.search(q=query, type='track', limit=5, market='IN')
                items = results.get('tracks', {}).get('items', [])
                
                # Filter out duplicates and pick randomly
                valid_items = [t for t in items if t.get('id') and t.get('id') not in seen_ids]
                if valid_items:
                    track = random.choice(valid_items)
                    seen_ids.add(track.get('id'))
                    tracks.append({
                        "track_name": track.get('name'),
                        "artist": ", ".join(artist['name'] for artist in track.get('artists', [])),
                        "preview_url": track.get('preview_url'),
                        "spotify_link": track.get('external_urls', {}).get('spotify', ''),
                        "id": track.get('id')
                    })

            if not tracks:
                return self._get_fallback_tracks()
                
            return tracks

        except Exception as e:
            logger.error(f"Error fetching dynamic Spotify tracks: {e}")
            return self._get_fallback_tracks(queries)

    def _get_fallback_tracks(self, queries=None):
        """Rich offline fallbacks using track IDs strictly verified to allow external iframe embedding."""
        fallback_db = {
            "happy": [
                {"track_name": "Levitating", "artist": "Dua Lipa", "id": "463CkQjx2Zk1yXoBuierM9"},
                {"track_name": "As It Was", "artist": "Harry Styles", "id": "4Dvkj6JxgPPr101zEdGv6G"},
                {"track_name": "Blinding Lights", "artist": "The Weeknd", "id": "0VjIjW4GlUZAMYd2vXMi3b"},
                {"track_name": "Uptown Funk", "artist": "Mark Ronson", "id": "32OlwWuMpZ6b0aN2RZOeMS"},
                {"track_name": "Watermelon Sugar", "artist": "Harry Styles", "id": "6UelLqGlB1kheikCEPRPus"}
            ],
            "calm": [
                {"track_name": "Yellow", "artist": "Coldplay", "id": "3AJwUDP919kvQ9QcozQPxg"},
                {"track_name": "Perfect", "artist": "Ed Sheeran", "id": "0tgVpDi06ZXBcAWpWn3Uu3"},
                {"track_name": "Thinking out Loud", "artist": "Ed Sheeran", "id": "34gCuhDGsG4bvcIfIG1tz2"},
                {"track_name": "Photograph", "artist": "Ed Sheeran", "id": "1HNkqx9Ahdgi1Ixy2xkKkL"},
                {"track_name": "All of Me", "artist": "John Legend", "id": "3U4isOIWM3VvDubwSI3y7a"}
            ],
            "sad": [
                {"track_name": "Someone You Loved", "artist": "Lewis Capaldi", "id": "7qEHsqek33rTcFNT9PFqLf"},
                {"track_name": "Let Her Go", "artist": "Passenger", "id": "1K08A38J7Yt4R4R7E4mK4b"},
                {"track_name": "Say Something", "artist": "A Great Big World", "id": "6Vc5wAMmXdKIIGv4QALHWM"},
                {"track_name": "Heather", "artist": "Conan Gray", "id": "4xqrdfXkTW4T0RauPLv3WA"},
                {"track_name": "Before You Go", "artist": "Lewis Capaldi", "id": "2gMXnyrvIjhVeqXZPE6DVK"}
            ]
        }
        
        # Determine category from queries, or default to calm
        selected_category = "calm"
        if queries:
            query_str = " ".join(queries).lower()
            if any(w in query_str for w in ["happy", "upbeat", "joy", "positive", "energy", "party"]):
                selected_category = "happy"
            elif any(w in query_str for w in ["sad", "gentle", "comforting", "hopeful", "healing"]):
                selected_category = "sad"
            elif any(w in query_str for w in ["anger", "calming", "peaceful", "relaxing", "anxiety", "focus"]):
                selected_category = "calm"
                
        # Pick 3 random tracks from the chosen category
        chosen_tracks = random.sample(fallback_db[selected_category], min(3, len(fallback_db[selected_category])))
        
        # Format them like the API response
        return [
            {
                "track_name": t["track_name"],
                "artist": t["artist"],
                "preview_url": None,
                "spotify_link": f"https://open.spotify.com/track/{t['id']}",
                "id": t["id"]
            } for t in chosen_tracks
        ]

# Global instance
spotify_service = SpotifyService()
