from app import app
from services.nlp_analysis import nlp_service
from services.spotify_service import spotify_service
from services.youtube_service import youtube_service
with app.app_context():
    result = nlp_service.analyze_text('I am feeling very happy today!')
    print('EMOTION:', result.get('emotion_analysis', {}).get('primary_emotion'))
    print('MUSIC:', spotify_service.get_dynamic_recommendations(result.get('music_queries')))
    print('VIDEO:', youtube_service.get_dynamic_videos(result.get('video_queries')))
