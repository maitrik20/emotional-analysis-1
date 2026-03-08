# curated Indian-centric recommendations for music and videos

LOCAL_MUSIC_RECS = {
    'joy': [
        {'id': '0M0ANKNzmM4Odd7FNKghzW'}, # Akhiyaan Gulaab (Upbeat)
        {'id': '06PqeO7IInus2yvzsZwZhf'}, # High Rated Gabru
        {'id': '1TcF5F10EN17vraisG1gQv'}, # Kala Chashma
        {'id': '3wLPRjw2XQpmowqXUXb3UF'}, # Proper Patola
        {'id': '2tUBqZG2AbRi7Q0BIrVrEj'}  # Bom Diggy Diggy
    ],
    'sadness': [
        {'id': '1olmRo6xg95r2fUMFClG7C'}, # Sajni (Arijit Singh)
        {'id': '0H2iJVgorRR0ZFgRqGUjUM'}, # Channa Mereya
        {'id': '0wbDgMuAoy7O7pL3a69uZx'}, # Tum Hi Ho
        {'id': '0Be7sopyKMv8Y8npsUkax2'}, # Agar Tum Saath Ho
        {'id': '4xISUrw0t2elabEhKrtAJ0'}  # Phir Bhi Tumko Chahunga
    ],
    'anger': [
        {'id': '6vN77lE9LK6HP2DewaN6HZ'}, # Shivkumar Sharma (Santoor - Calming)
        {'id': '6KzdWw8Hi1bz1lVw2AXDzb'}, # Hariprasad Chaurasia (Flute)
        {'id': '3weNRklVDqb4Rr5MhKBR3D'}, # Meditative Raga
        {'id': '73fZnvwSUlWwt9LLKkknzs'}, # Peaceful Sitar
        {'id': '6ZFbXIJkuI1dVNWvzJzown'}  # Relaxation Instrumental
    ],
    'nervousness': [
        {'id': '6KzdWw8Hi1bz1lVw2AXDzb'}, # Flute for anxiety
        {'id': '3TdROUy5JZz1OcBKMZjeux'}, # Calm Tabla
        {'id': '6vN77lE9LK6HP2DewaN6HZ'}, # Santoor
        {'id': '3weNRklVDqb4Rr5MhKBR3D'}, # Raga for peace
        {'id': '3weNRklVDqb4Rr5MhKBR3D'}
    ],
    'excitement': [
        {'id': '2hn2zOA2XFlv6DSmesylrL'}, # Gallan Goodiyaan
        {'id': '3wLPRjw2XQpmowqXUXb3UF'}, # Kar Gayi Chull
        {'id': '1uGUbgZuO1kD1JZ0UeFupN'}, # Saturday Saturday
        {'id': '1TcF5F10EN17vraisG1gQv'}, # Kala Chashma
        {'id': '2tUBqZG2AbRi7Q0BIrVrEj'}
    ],
    'default': [
        {'id': '6vN77lE9LK6HP2DewaN6HZ'}, # Shivkumar Sharma (Santoor)
        {'id': '6KzdWw8Hi1bz1lVw2AXDzb'}, # Hariprasad Chaurasia (Flute)
        {'id': '0M0ANKNzmM4Odd7FNKghzW'}, # Akhiyaan Gulaab
        {'id': '1olmRo6xg95r2fUMFClG7C'}, # Sajni
        {'id': '3weNRklVDqb4Rr5MhKBR3D'}  # Meditative
    ]
}

# 🗺️ Unified Mapping for 28 Roberta Emotions to Indian Categories
MOOD_MAPPING = {
    'admiration': 'joy', 'amusement': 'joy', 'approval': 'joy', 'gratitude': 'joy', 'joy': 'joy', 
    'love': 'joy', 'optimism': 'joy', 'pride': 'joy', 'relief': 'joy',
    'sadness': 'sadness', 'grief': 'sadness', 'remorse': 'sadness', 'disappointment': 'sadness', 'embarrassment': 'sadness',
    'anger': 'anger', 'annoyance': 'anger', 'disapproval': 'anger', 'disgust': 'anger',
    'fear': 'nervousness', 'nervousness': 'nervousness', 'confusion': 'nervousness', 'curiosity': 'nervousness', 
    'realization': 'nervousness', 'surprise': 'nervousness',
    'neutral': 'default', 'caring': 'default', 'desire': 'joy'
}

LOCAL_VIDEO_RECS = {
    'sadness': [
        {"id": "AFTIVN8rRbI"}, # Sajni (Laapataa Ladies) - Soulful
        {"id": "AdE1Tkl66N0"}, # O Bedardeya - Emotional
        {"id": "jIDcQRLyLiE"}, # Guided Meditation for Sadness (Hindi)
        {"id": "xhtz6Ir4IY8"}  # Dealing with Loneliness
    ],
    'joy': [
        {"id": "r4C-M5Tz_K0"}, # Kala Chashma (Joyful Dance)
        {"id": "ZbZSe6N_BXs"}, # Happy Vibes Compilation
        {"id": "5GJWxDKyk3A"}, # 5 min Daily Joy Practice
        {"id": "HgzGwKwLmgM"}
    ],
    'nervousness': [
        {"id": "R0iB6oD6a_E"}, # Anulom Vilom Pranayama (Hindi)
        {"id": "LpIgf_2Yi2c"}, # 10 Min Guided Meditation - Fit Tuber
        {"id": "tuPW7oOudVc"}, # Rapid Anxiety Relief
        {"id": "iDbDoBzGY3vo"}
    ],
    'anger': [
        {"id": "BsVq5R_F6RA"}, # Processing Anger (Hindi/English)
        {"id": "muDQm3S7mEI"}, # Calm Music for Anger
        {"id": "E42TfodDzUk"}
    ],
    'excitement': [
        {"id": "9lVB1-c69Sw"}, # Celebration Jukebox
        {"id": "ekr2nIex040"}
    ],
    'default': [
        {"id": "R0iB6oD6a_E"}, # Pranayama
        {"id": "xeXV1KoX034"}, # Nature visually (neutral/global but fitting)
        {"id": "AFTIVN8rRbI"}, # Sajni (Soulful Instrumental vibe)
        {"id": "r4C-M5Tz_K0"}  # Kala Chashma (Upbeat)
    ]
}