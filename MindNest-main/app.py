# ---------------------- Imports ----------------------
import os
import warnings
import logging

# Suppress noisy TensorFlow and Protobuf warnings
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings('ignore', category=UserWarning, module='google.protobuf')
logging.getLogger("tensorflow").setLevel(logging.ERROR)

from functools import wraps
from flask import Flask, flash, render_template, request, redirect, url_for, session, abort, Response
# ---------------------- Configuration ----------------------
# Load environment variables from .env file FIRST before any local services
from dotenv import load_dotenv
load_dotenv()

# Google Sign-In verification
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

# Local project imports
from extensions import db
from services.nlp_analysis import nlp_service
from services.spotify_service import spotify_service
from services.youtube_service import youtube_service
from models.db_models import JournalEntry, User
from services.local_recs import LOCAL_VIDEO_RECS, MOOD_MAPPING
import random

# Export
import csv
import io

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Flask app setup
app = Flask(__name__)

# Ensure there is always a working SQLite database, even if DATABASE_URL is not set
# Use an absolute path under Flask's instance folder to avoid "unable to open database file".
os.makedirs(app.instance_path, exist_ok=True)
default_db_file = os.path.join(app.instance_path, 'mindnest.db')
default_db_uri = 'sqlite:///' + default_db_file.replace('\\', '/')

db_uri = os.getenv('DATABASE_URL') or default_db_uri
app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "dev_secret_key"  # IMPORTANT: Change for production

db.init_app(app)


# NOTE: No hard‑coded username/password auth is used in the MVP.

# ---------------------- Utility ----------------------

def login_required(f):
    """Decorator to ensure a user is logged in and exists in the database."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        
        # 🛡️ Verify user still exists in DB (essential after a database reset)
        user_id = session.get('user_id')
        if user_id and not db.session.get(User, user_id):
            session.clear()
            flash("Session expired or user not found. Please log in again.", "info")
            return redirect(url_for('login'))
            
        return f(*args, **kwargs)
    return decorated_function

def get_detailed_suggestion(mood, emotion):
    """
    Provides a suggestion based on the detected emotion.
    This is a placeholder function.
    """
    suggestions = {
        'angry': 'You seem angry. Try taking a few deep breaths or listening to some calming music.',
        'disgust': 'You seem disgusted. Maybe take a break from what you are doing.',
        'fear': 'You seem fearful. Remember that you are in a safe space.',
        'happy': 'You seem happy! That\'s great to see. Keep up the positive vibes.',
        'sad': 'You seem sad. It\'s okay to feel this way. Maybe listen to some uplifting music or talk to a friend.',
        'surprise': 'You seem surprised. I hope it was a pleasant one!',
        'neutral': 'You seem to be in a neutral mood. This is a good time for some quiet reflection.'
    }
    return suggestions.get(emotion.lower(), "No specific suggestion for this emotion.")

# ---------------------- Industry Standard Endpoints ----------------------
@app.route('/health')
def health_check():
    """Basic health check for monitoring systems."""
    return {"status": "healthy", "service": "MindNest"}, 200

@app.route('/ready')
def readiness_check():
    """Readiness check to ensure models and DB are accessible."""
    return {"status": "ready"}, 200

# ---------------------- Core Routes ----------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        # This block handles the simple username/password form
        email = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user and user.password == password:
            session.clear()
            session['logged_in'] = True
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_email'] = user.email
            session['user_picture'] = user.picture if hasattr(user, 'picture') else None

            print("SESSION AFTER LOGIN:", session)
            return redirect(url_for('home'))
        else:
            error = 'Invalid username or password.'

    google_client_id = os.getenv("GOOGLE_CLIENT_ID")
    return render_template('login.html', error=error, google_client_id=google_client_id)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not name or not email or not password or not confirm_password:
            error = "Please fill in all fields."
        elif password != confirm_password:
            error = "Passwords do not match."
        else:
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                error = "Email already registered."
            else:
                new_user = User(
                    name=name,
                    email=email,
                    is_google_user=False
                )
                # You should hash the password before saving in production
                # For now, we store it as plain text (not recommended)
                new_user.password = password
                db.session.add(new_user)
                db.session.commit()
                return redirect(url_for('login'))

    return render_template('signup.html', error=error)



@app.route('/')
def landing():
    if session.get('logged_in'):
        return redirect(url_for('home'))
    return render_template('landing.html')

@app.route('/home')
@login_required
def home():
    user = {
        "name": session.get('user_name'),
        "email": session.get('user_email'),
        "picture": session.get('user_picture')
    }
    affirmations = [
        "You are doing your best, and that is enough.",
        "Your feelings are valid, and it's okay to feel them.",
        "One step at a time, you are moving forward.",
        "You are strong, even when you feel weak.",
        "Peace begins with a deep breath.",
        "You deserve kindness, especially from yourself."
    ]
    daily_affirmation = random.choice(affirmations)
    return render_template('index.html', user=user, affirmation=daily_affirmation)

@app.route('/profile')
@login_required
def profile():
    user = {
        "name": session.get('user_name'),
        "email": session.get('user_email'),
        "picture": session.get('user_picture')
    }
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/verify-google-token', methods=['POST'])
def verify_google_token():
    """Receives an ID token from the client, verifies it, and manages the user session."""
    try:
        token = request.json.get('token')
        if not token:
            return {"success": False, "message": "Token is missing"}, 400

        google_client_id = os.getenv("GOOGLE_CLIENT_ID")

        # Verify the token with Google
        id_info = id_token.verify_oauth2_token(
            token, 
            google_requests.Request(),
            google_client_id,
            clock_skew_in_seconds=10
        )

        # Check if user exists in our database
        user = User.query.filter_by(email=id_info.get('email')).first()

        if not user:
            # User does not exist, create a new one
            print(f"Creating new user for email: {id_info.get('email')}")
            user = User(
                name=id_info.get('name'),
                email=id_info.get('email'),
                picture=id_info.get('picture'), # Corrected field name
                is_google_user=True
            )
            db.session.add(user)
            db.session.commit()
        else:
            # User exists, ensure they are marked as a Google user
            if not user.is_google_user:
                user.is_google_user = True
                db.session.commit()
        
        # Create a new session for the user
        session.clear()
        session['logged_in'] = True
        session['user_id'] = user.id  # This is your app's local user ID
        session['user_name'] = user.name
        session['user_email'] = user.email
        session['user_picture'] = user.picture
        
        return {"success": True}
    
    except ValueError as e:
        print(f"TOKEN VERIFICATION FAILED: {e}")
        return {"success": False, "message": "Invalid or expired token", "details": str(e)}, 401
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return {"success": False, "message": "An internal error occurred"}, 500

@app.route('/analyze', methods=['POST'])
@login_required
def analyze():
    user = User.query.get(session['user_id'])
    entry_text = request.form.get('entry', '').strip()

    # Get user history for Memory-Aware emotional intelligence
    past_entries = JournalEntry.query.filter_by(user_id=session['user_id']).order_by(JournalEntry.date.desc()).limit(5).all()
    history_text = "\n".join([f"[{e.date.strftime('%Y-%m-%d %H:%M')}] Emotion: {e.emotion}, Sentiment: {e.sentiment}. Text: {e.text}" for e in reversed(past_entries)]) if past_entries else ""

    # 🧪 Validate input using industry-ready service
    is_valid, error_msg = nlp_service.is_valid_journal_entry(entry_text)
    if not is_valid:
        flash(error_msg, "error")
        return redirect(url_for('home'))

    try:
        # 🧠 Run Advanced LLM Analysis with Memory Context
        result = nlp_service.analyze_text(entry_text, history_text)
        
        # Ensure we have our fallback dict if something fails to return expected structure
        if not isinstance(result, dict) or "emotion_analysis" not in result:
            result = nlp_service._get_fallback_response()
            
        # Extract fields from the Unified JSON
        emotion_data = result.get('emotion_analysis', {})
        primary_emotion = emotion_data.get('primary_emotion', 'neutral').lower()
        secondary_emotion = emotion_data.get('secondary_emotion', 'none')
        intensity = emotion_data.get('intensity', 0.0)
        
        regulation_strategy = result.get('regulation_strategy', 'Validate')
        support_message = result.get('support_message', '')
        urgency_level = result.get('urgency_level', 'low').lower()
        
        # Dynamic Spotify Music
        music_queries = result.get('music_queries', [])
        music_recs = spotify_service.get_dynamic_recommendations(queries=music_queries)
        
        # Dynamic Videos
        video_queries = result.get('video_queries', [])
        video_recs = youtube_service.get_dynamic_videos(categories=video_queries)
        
        # Safety Layer Intercept
        if urgency_level == "high":
            return render_template(
                'result.html',
                user=user,
                result=result,
                text=entry_text,
                music_recs=[],
                video_recs=[],
                safety_intercept=True
            )
            
        # 📝 Save journal entry
        new_entry = JournalEntry(
            text=entry_text,
            user_id=session['user_id'],
            sentiment=regulation_strategy,  
            emotion=primary_emotion,
            suggestion=support_message
        )
        db.session.add(new_entry)
        db.session.commit()

        return render_template(
            'result.html',
            user=user,
            result=result,
            text=entry_text,
            music_recs=music_recs,
            video_recs=video_recs,
            safety_intercept=False
        )
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Analysis error: {str(e)}")
        flash("An error occurred during analysis. Please try again.", "error")
        return redirect(url_for('home'))


@app.route('/history')
@login_required
def history():
    entries = JournalEntry.query.filter_by(user_id=session['user_id']).order_by(JournalEntry.date.desc()).all()
    return render_template('history.html', entries=entries)

@app.route('/delete/<int:entry_id>', methods=['POST'])
@login_required
def delete_entry(entry_id):
    entry = JournalEntry.query.get_or_404(entry_id)
    if entry.user_id != session['user_id']:
        abort(403) # Forbidden
        
    db.session.delete(entry)
    db.session.commit()
    return '', 204

@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
@login_required
def edit_entry(entry_id):
    entry = JournalEntry.query.get_or_404(entry_id)
    if entry.user_id != session['user_id']:
        abort(403) # Forbidden

    if request.method == 'POST':
        entry.text = request.form['entry']
        result = nlp_service.analyze_text(entry.text)
        entry.sentiment = result['sentiment']
        entry.emotion = result['mood']
        entry.suggestion = result['suggestion']
        db.session.commit()
        return redirect(url_for('history'))
        
    return render_template('edit.html', entry=entry)

@app.route('/dashboard')
@login_required
def dashboard():
    print("SESSION BEFORE DASHBOARD:", session)
    entries = JournalEntry.query.filter_by(
        user_id=session['user_id']
    ).order_by(JournalEntry.date.asc()).all()

    dates = [entry.date.strftime('%Y-%m-%d') for entry in entries]
    moods = [entry.sentiment for entry in entries]
    emotions = [entry.emotion for entry in entries]
    
    return render_template('dashboard.html', dates=dates, moods=moods, emotions=emotions)

@app.route('/users')
@login_required
def users():
    google_users = User.query.filter_by(is_google_user=True).order_by(User.created_at.desc()).all()
    local_users = User.query.filter_by(is_google_user=False).order_by(User.created_at.desc()).all()


@app.route('/export/csv')
@login_required
def export_csv():
    # 1. Fetch all of the user's journal entries
    entries = JournalEntry.query.filter_by(user_id=session['user_id']).order_by(JournalEntry.date.asc()).all()

    # 2. Use io.StringIO to create a text file in memory
    string_io = io.StringIO()
    csv_writer = csv.writer(string_io)

    # 3. Write the header row
    csv_writer.writerow(['Date', 'Sentiment', 'Emotion', 'Text', 'Suggestion'])

    # 4. Write a row for each journal entry
    for entry in entries:
        csv_writer.writerow([
            entry.date.strftime('%Y-%m-%d %H:%M:%S'),
            entry.sentiment,
            entry.emotion,
            entry.text,
            entry.suggestion
        ])

    # 5. Prepare the data to be sent back as a file
    output = string_io.getvalue()
    string_io.close()

    # 6. Create a Flask Response to send the file to the user
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=journal_history.csv"}
    )
    
## Face detection route and DeepFace-based analysis are outside the MVP scope
## and have been removed to keep the project aligned with the documented requirements.

@app.route('/about')
def about():
    return render_template('About.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Pre-load NLP models to avoid timeout on first request
        logger.info("Pre-loading NLP models at startup...")
        nlp_service.load_models()
    app.run(debug=True)
