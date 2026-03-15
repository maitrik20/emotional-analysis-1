import traceback
from dotenv import load_dotenv
load_dotenv()
from services.spotify_service import spotify_service

try:
    print(spotify_service._client.search(q='happy', type='track', limit=1))
except Exception as e:
    traceback.print_exc()
