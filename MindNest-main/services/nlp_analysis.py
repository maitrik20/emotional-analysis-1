import os
import random
# services/nlp_analysis.py - (Triggering reload)
import json
import logging
import google.generativeai as genai
from typing_extensions import TypedDict
from threading import Lock
import joblib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to get the Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY is not set in environment variables.")

# Define the strict JSON schema using TypedDict for Gemini
class EmotionAnalysisResult(TypedDict):
    primary_emotion: str
    secondary_emotion: str
    intensity: float

class MemoryAnalysisResult(TypedDict):
    emotional_trend: str
    personalized_strategy: str
    reason: str

class UnifiedAnalysisResult(TypedDict):
    emotion_analysis: EmotionAnalysisResult
    music_queries: list[str]
    video_queries: list[str]
    memory_analysis: MemoryAnalysisResult
    support_message: str
    regulation_strategy: str
    urgency_level: str

class NLPService:
    _instance = None
    _lock = Lock()
    
    _local_model = None

    def __new__(cls):
        """Implement Singleton pattern."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(NLPService, cls).__new__(cls)
                cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self._initialized = True
        logger.info("NLPService (MindNest AI LLM + Local ML) initialized.")
        
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=(
                "You are the recommendation intelligence system for MindNest. Your goal is to generate highly relevant music and video suggestions based on the user's emotional journal entry.\n\n"
                "STEP 1: Emotion Detection\n"
                "- Extract primary_emotion, secondary_emotion, and emotional intensity (0.0 to 1.0).\n\n"
                "STEP 2: Emotional Regulation Goal\n"
                "- Decide the best emotional direction (regulation_strategy): calm the user, uplift mood, increase motivation, provide emotional validation, or reduce anxiety.\n\n"
                "STEP 3: Generate Dynamic Music Queries\n"
                "- Create Spotify search queries dynamically (e.g., 'uplifting acoustic songs for motivation Hindi', 'deep focus instrumental music'). Return exactly 3 queries. Prefer Hindi/Indian regional content if appropriate.\n\n"
                "STEP 4: Generate Dynamic YouTube Queries\n"
                "- Generate helpful video searches (e.g., '10 minute breathing exercise for anxiety Hindi', 'relaxing nature video for stress relief'). Return exactly 3 search queries. Strongly prefer Hindi / Indian regional content suggestions.\n\n"
                "STEP 5: Memory-Aware Emotional Intelligence\n"
                "You will receive the user's past journal entries (if available). Provide:\n"
                "- emotional_trend: Pattern across time.\n"
                "- personalized_strategy: Specific advice based on history.\n"
                "- reason: Why you chose this strategy.\n\n"
                "STEP 6: Safety Layer & Support\n"
                "If user expresses: 'suicide', 'kill myself', 'end my life', 'self harm'\n"
                "Then set urgency_level = 'high'. Otherwise 'low'.\n"
                "- Provide an empathetic, non-clinical, short support_message encouraging them gently."
            )
        )
        self.load_models()

    def load_models(self):
        """Load local ML model if it exists."""
        model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "local_emotion_model.pkl")
        try:
            if os.path.exists(model_path):
                self._local_model = joblib.load(model_path)
                logger.info(f"Local ML Emotion Model loaded from {model_path}.")
            else:
                logger.warning(f"Local ML model not found at {model_path}. Will use Gemini or fallback logic.")
        except Exception as e:
            logger.error(f"Failed to load local ML model: {str(e)}")
        return True

    @staticmethod
    def is_valid_journal_entry(text: str) -> tuple[bool, str]:
        """Validate that the user's input is a meaningful journal entry."""
        text = text.strip()
        if not text:
            return False, "Please write something about how you're feeling."

        words = text.split()
        vowels = set('aeiouAEIOU')
        letters = [c for c in text if c.isalpha()]

        if letters:
            vowel_ratio = sum(1 for c in letters if c in vowels) / len(letters)
            if vowel_ratio < 0.12:
                return False, "That looks like gibberish. Please use real words."

        return True, ""

    def _predict_with_local_ml(self, text):
        """Helper to get predict emotion using the lightweight scikit-learn model."""
        if not self._local_model:
            return None
        try:
            prediction = self._local_model.predict([text])
            if prediction and len(prediction) > 0:
                logger.info(f"Local ML Model predicted: {prediction[0]}")
                return prediction[0]
        except Exception as e:
            logger.error(f"Local ML Prediction Error: {str(e)}")
        return None

    def analyze_text(self, text, history_text=""):
        """Attempts Local ML first, then Gemini LLM, then heuristic logic."""
        if not text or not text.strip():
            return self._get_fallback_response(text)
            
        t = text.lower()
        if any(word in t for word in ["suicide", "kill myself", "end my life", "self harm", "die", "harm myself"]):
             # Skip ML for safety critical keywords
             return self._get_fallback_response(text)

        # 1. First Attempt: Lightweight Local ML Model
        predicted_emotion = self._predict_with_local_ml(text)
        if predicted_emotion:
            # If we successfully got an emotion from the lightweight local model, 
            # we build the response payload instantly, offline.
            return self._build_response_for_emotion(predicted_emotion)

        # 2. Second Attempt: Google Gemini LLM API (The "old version" fallback)
        logger.warning(f"Local ML unavailable or failed. Falling back to Google Gemini...")
        if not GEMINI_API_KEY:
            logger.error("Cannot use Gemini: GEMINI_API_KEY is missing. Using heuristic fallback.")
            return self._get_fallback_response(text)
            
        prompt_content = f"--- PREVIOUS ENTRIES (HISTORY) ---\n{history_text}\n\n--- CURRENT NEW ENTRY ---\n{text}"
        try:
            response = self.model.generate_content(
                prompt_content,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=UnifiedAnalysisResult,
                    temperature=0.4,
                ),
            )
            result_dict = json.loads(response.text)
            return result_dict

        except Exception as e:
            logger.error(f"Gemini LLM Analysis failed: {str(e)}. Using heuristic fallback.")
            return self._get_fallback_response(text)

    def _build_response_for_emotion(self, emotion):
        """Builds the JSON payload based on the local ML's predicted label.
        Uses random.sample from larger query pools so each call returns varied recommendations.
        """
        if emotion == "anger":
            prim = "anger"
            m_pool = [
                "calming acoustic instrumental hindi",
                "peaceful flute music for anger relief",
                "soft soothing ambient focus music",
                "relaxing piano music to calm anger",
                "nature sounds stress relief music",
                "deep breathing meditation music",
                "anti-stress lo-fi beats"
            ]
            v_pool = [
                "anger management meditation hindi",
                "letting go of anger breathwork hindi",
                "calming nature sounds visuals",
                "5 minute breathing exercise for anger",
                "mindfulness for frustration relief hindi",
                "yoga for anger management hindi"
            ]
            sup = "It's completely valid to feel angry right now. Let's try to ground that energy peacefully."
            reg = "Calm"
        elif emotion == "sadness":
            prim = "sadness"
            m_pool = [
                "uplifting gentle acoustic hindi songs",
                "comforting soft pop for sadness",
                "hopeful instrumental background music",
                "feel better happy bollywood songs",
                "positive vibes music playlist hindi",
                "healing music for emotional pain",
                "uplifting lo-fi beats for sad mood"
            ]
            v_pool = [
                "guided meditation for sadness hindi",
                "comforting words for lonely times",
                "beautiful nature walk vlog relaxing",
                "overcoming sadness motivation speech hindi",
                "self love affirmations hindi",
                "healing from sadness meditation hindi"
            ]
            sup = "I hear you. It's perfectly okay to feel sad. Please be gentle with yourself today."
            reg = "Uplift"
        elif emotion == "joy":
            prim = "joy"
            m_pool = [
                "upbeat bollywood celebration music",
                "happy morning pop songs hindi",
                "feel good energetic hits bollywood",
                "party vibes hindi songs playlist",
                "positive energy music playlist",
                "joyful acoustic happy songs",
                "dance and celebration music hindi"
            ]
            v_pool = [
                "morning motivation speech hindi",
                "beautiful positive daily affirmations",
                "upbeat happy vlog aesthetic",
                "gratitude practice meditation hindi",
                "happy dance workout hindi",
                "celebrate yourself motivation hindi"
            ]
            sup = "That's wonderful to hear! Hold onto this positive energy and keep thriving."
            reg = "Energize"
        elif emotion == "nervousness":
            prim = "nervousness"
            m_pool = [
                "anxiety relief lo-fi beats",
                "stress relief calming hindi piano",
                "deep focus minimal instrumental music",
                "relaxing rain sounds ambient music",
                "calm mind meditation music",
                "anti-anxiety peaceful instrumental",
                "overthinking relief chill music"
            ]
            v_pool = [
                "10 minute anxiety relief meditation hindi",
                "deep breathing exercises for stress hindi",
                "relaxing visuals for overthinking",
                "panic attack relief breathing technique",
                "5 minute calm anxiety meditation",
                "stress relief yoga hindi"
            ]
            sup = "You seem stressed. Let's take a deep breath together. You can handle this."
            reg = "Reduce Anxiety"
        else:  # Neutral
            prim = "neutral"
            m_pool = [
                "relaxing background acoustic music",
                "lo-fi chill beats focus study",
                "gentle instrumental peaceful music",
                "calm background music for reading",
                "mindful ambient music playlist",
                "soft jazz music relaxing",
                "peaceful nature sounds music"
            ]
            v_pool = [
                "relaxing nature scenery meditation",
                "mindfulness for neutral days",
                "daily reflection guided meditation hindi",
                "journaling tips self care hindi",
                "peaceful morning routine vlog",
                "mindful living tips hindi"
            ]
            sup = "Keep sharing your thoughts at your own pace. I'm here to listen."
            reg = "Validate"

        m_queries = random.sample(m_pool, min(3, len(m_pool)))
        v_queries = random.sample(v_pool, min(3, len(v_pool)))

        return {
            "emotion_analysis": {
                "primary_emotion": prim,
                "secondary_emotion": "calm",
                "intensity": 0.6
            },
            "music_queries": m_queries,
            "video_queries": v_queries,
            "memory_analysis": {
                "emotional_trend": "Insufficient data.",
                "personalized_strategy": "Keep journaling to unlock memory awareness.",
                "reason": "Analyzed locally offline."
            },
            "regulation_strategy": reg,
            "urgency_level": "low",
            "support_message": sup
        }

    def _get_fallback_response(self, text=""):
        t = text.lower()
        
        urgency = "low"
        
        # 🚨 Safety Interceptor (High Priority)
        if any(word in t for word in ["suicide", "kill myself", "end my life", "self harm", "die", "harm myself"]):
            prim = "distress"
            m_queries = []
            v_queries = []
            sup = "Your life has immense value. Please know that you are not alone and there is support available right now. We strongly encourage you to reach out to a professional or someone you trust."
            reg = "Crisis Support"
            urgency = "high"
            return {
                "emotion_analysis": {
                    "primary_emotion": prim,
                    "secondary_emotion": "calm",
                    "intensity": 0.5
                },
                "music_queries": m_queries,
                "video_queries": v_queries,
                "memory_analysis": {
                    "emotional_trend": "Insufficient data.",
                    "personalized_strategy": "Seek immediate support.",
                    "reason": "Urgent safety concern."
                },
                "regulation_strategy": reg,
                "urgency_level": urgency,
                "support_message": sup
            }
            
        # If we reached here, Local ML and Gemini both failed/unavailable, use heuristic guesswork
        if any(word in t for word in ["angry", "mad", "frustrated", "hate", "terrible"]):
            return self._build_response_for_emotion("anger")
        elif any(word in t for word in ["sad", "down", "depressed", "lonely", "cry"]):
            return self._build_response_for_emotion("sadness")
        elif any(word in t for word in ["happy", "joy", "excited", "amazing", "great"]):
            return self._build_response_for_emotion("joy")
        elif any(word in t for word in ["stress", "anxious", "nervous", "worry", "overwhelmed", "tension"]):
            return self._build_response_for_emotion("nervousness")
        else:
            return self._build_response_for_emotion("neutral")

# Global instance for easy import
nlp_service = NLPService()

