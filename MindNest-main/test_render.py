from app import app
from flask import render_template
with app.test_request_context('/'):
    html = render_template('result.html', 
        result={
            'regulation_strategy':'Calm', 
            'emotion_analysis':{'primary_emotion':'sadness', 'intensity':0.5, 'context_summary': ''}, 
            'memory_analysis':{'emotional_trend':'', 'personalized_strategy':'', 'reason':''}, 
            'support_message':''
        }, 
        text='test', 
        music_recs=[{'id':'60nZcImGvwFdPRyATMW16C'}], 
        video_recs=[{'id':'O-6f5wQXSu8'}])
    with open('test_render.html', 'w', encoding='utf-8') as f:
        f.write(html)
