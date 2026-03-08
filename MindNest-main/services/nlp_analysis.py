# services/nlp_analysis.py

import os
import json
import logging
import google.generativeai as genai
from typing_extensions import TypedDict
from threading import Lock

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
        logger.info("NLPService (MindNest AI LLM) initialized.")
        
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

    def load_models(self):
        """No-op for LLM API, keeps compatibility with old code logic."""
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

    def analyze_text(self, text, history_text=""):
        """Advanced LLM-based analysis returning Unified JSON with Memory and Spotify logic."""
        if not text or not text.strip():
            return self._get_fallback_response(text)

        if not GEMINI_API_KEY:
            logger.error("Cannot analyze text: GEMINI_API_KEY is missing. Using dynamic fallback heuristics.")
            return self._get_fallback_response(text)
            
        # Combine current entry and history for LLM context
        prompt_content = f"--- PREVIOUS ENTRIES (HISTORY) ---\n{history_text}\n\n--- CURRENT NEW ENTRY ---\n{text}"

        try:
            # Generate the response matching the strict JSON schema
            response = self.model.generate_content(
                prompt_content,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=UnifiedAnalysisResult,
                    temperature=0.4,
                ),
            )
            
            # The response text is guaranteed to be JSON matching the schema
            result_dict = json.loads(response.text)
            return result_dict

        except Exception as e:
            logger.error(f"LLM Analysis failed: {str(e)}")
            return self._get_fallback_response(text)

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
        # Heuristic Dynamic Fallback since the LLM Key is missing
        elif any(word in t for word in ["angry", "mad", "frustrated", "hate", "terrible"]):
            prim = "anger"
            m_queries = ["calming acoustic instrumental hindi", "peaceful flute music for anger", "soft soothing ambient focus"]
            v_queries = ["anger management meditation hindi", "letting go of anger breathwork", "calming visuals nature sounds"]
            sup = "It's completely valid to feel angry right now. Let's try to ground that energy peacefully."
            reg = "Calm"
        elif any(word in t for word in ["sad", "down", "depressed", "lonely", "cry"]):
            prim = "sadness"
            m_queries = ["uplifting gentle acoustic hindi", "comforting soft pop for sadness", "hopeful instrumental background"]
            v_queries = ["guided meditation for sadness hindi", "comforting words for lonely times", "beautiful nature walk vlog"]
            sup = "I hear you. It's perfectly okay to feel sad. Please be gentle with yourself today."
            reg = "Uplift"
        elif any(word in t for word in ["happy", "joy", "excited", "amazing", "great"]):
            prim = "joy"
            m_queries = ["upbeat bollywood celebration music", "happy morning pop songs hindi", "feel good energetic hits"]
            v_queries = ["morning motivation speech hindi", "beautiful positive daily affirmations", "upbeat vlog aesthetic"]
            sup = "That's wonderful to hear! Hold onto this positive energy and keep thriving."
            reg = "Energize"
        elif any(word in t for word in ["stress", "anxious", "nervous", "worry", "overwhelmed", "tension"]):
            prim = "nervousness"
            m_queries = ["anxiety relief lo-fi beats", "stress relief calming hindi piano", "deep focus minimal instrumental"]
            v_queries = ["10 minute anxiety relief meditation hindi", "deep breathing exercises for stress", "relaxing visuals for overthinking"]
            sup = "You seem stressed. Let's take a deep breath together. You can handle this."
            reg = "Reduce Anxiety"
        else:
            prim = "neutral"
            m_queries = ["relaxing background acoustic", "lo-fi chill beats focus", "gentle instrumental peaceful"]
            v_queries = ["relaxing nature scenery meditation", "mindfulness for neutral days", "daily reflection guided meditation"]
            sup = "Keep sharing your thoughts at your own pace. I'm here to listen."
            reg = "Validate"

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
                "personalized_strategy": "Keep journaling to unlock memory awareness.",
                "reason": "Not enough API access for deep history analysis."
            },
            "regulation_strategy": reg,
            "urgency_level": urgency,
            "support_message": sup
        }

# Global instance for easy import
nlp_service = NLPService()
