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
        Fetches tracks matching exact emotional text queries derived from the LLM.
        """
        if not self._client:
            return self._get_fallback_tracks()

        try:
            tracks = []
            
            # Use Spotify's search endpoint for each query dynamically
            for query in queries[:3]:
                results = self._client.search(q=query, type='track', limit=1)
                items = results.get('tracks', {}).get('items', [])
                
                if items:
                    track = items[0]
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
            return self._get_fallback_tracks()

    def _get_fallback_tracks(self):
        """Hardcoded fallbacks to prevent breaking UI if API fails"""
        return [
            {
                "track_name": "Weightless",
                "artist": "Marconi Union",
                "preview_url": None,
                "spotify_link": "https://open.spotify.com/track/6kkwzB6hXLIONkEk9JciA6",
                "id": "6kkwzB6hXLIONkEk9JciA6" # Specifically for iframe embedding
            },
            {
                "track_name": "Clair de Lune",
                "artist": "Claude Debussy",
                "preview_url": None,
                "spotify_link": "https://open.spotify.com/track/6kf2XGijQ60oQjK2JgM2rP",
                "id": "6kf2XGijQ60oQjK2JgM2rP"
            },
            {
                "track_name": "Sunset Lover",
                "artist": "Petit Biscuit",
                "preview_url": None,
                "spotify_link": "https://open.spotify.com/track/0hNduWmlWmEmuwEFcYvRuN",
                "id": "0hNduWmlWmEmuwEFcYvRuN"
            }
        ]

# Global instance
spotify_service = SpotifyService()
