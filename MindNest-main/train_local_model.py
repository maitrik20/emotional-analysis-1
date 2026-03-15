import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

# 1. Provide a small, high-quality dataset of journal entries and their corresponding emotions.
data = [
    # Joy / Happiness
    ("I had an amazing day today! Everything went so well.", "joy"),
    ("I feel so excited and energetic about the new project.", "joy"),
    ("This morning was wonderful, I loved the sunshine.", "joy"),
    ("I got a promotion and I'm absolutely thrilled!", "joy"),
    ("Feeling very happy and content with my life.", "joy"),
    ("Today was a great day, I accomplished so much.", "joy"),
    ("good", "joy"),
    ("very good", "joy"),
    ("excellent", "joy"),
    ("I am doing good", "joy"),
    ("feeling good today", "joy"),
    ("great", "joy"),
    ("awesome", "joy"),
    ("fantastic", "joy"),
    ("everything is fine and good", "joy"),
    ("positive", "joy"),
    ("happy", "joy"),

    # Sadness
    ("I feel so down and depressed lately. Nothing seems to matter.", "sadness"),
    ("I am missing my family a lot, feeling very lonely.", "sadness"),
    ("Everything feels heavy and I just want to cry.", "sadness"),
    ("Today was really hard, I feel exhausted and sad.", "sadness"),
    ("I got rejected again, I feel so hopeless.", "sadness"),
    ("My heart feels heavy, I am grieving.", "sadness"),
    ("bad", "sadness"),
    ("feeling bad", "sadness"),
    ("sad", "sadness"),
    ("upset", "sadness"),
    ("lonely", "sadness"),
    ("crying", "sadness"),
    ("depressed", "sadness"),
    ("down", "sadness"),
    ("not good", "sadness"),
    ("terrible day", "sadness"),

    # Anger
    ("I am so frustrated and angry with my boss!", "anger"),
    ("Why does this always happen to me? I hate this.", "anger"),
    ("I am furious about the way I was treated today.", "anger"),
    ("This is so annoying and unfair, it makes my blood boil.", "anger"),
    ("I feel extremely mad and irritated.", "anger"),
    ("I can't believe they lied to me, I'm so angry.", "anger"),
    ("angry", "anger"),
    ("mad", "anger"),
    ("frustrated", "anger"),
    ("annoyed", "anger"),
    ("hate", "anger"),
    ("furious", "anger"),
    ("rage", "anger"),
    ("angry at everyone", "anger"),

    # Nervousness / Anxiety
    ("I am extremely anxious about the presentation tomorrow.", "nervousness"),
    ("My heart is racing, I feel so much stress.", "nervousness"),
    ("I'm worried about the future, I feel overwhelmed.", "nervousness"),
    ("I have butterflies in my stomach, I'm so nervous.", "nervousness"),
    ("The tension is unbearable, I keep overthinking.", "nervousness"),
    ("I feel panicky and scared about what might happen.", "nervousness"),
    ("anxious", "nervousness"),
    ("nervous", "nervousness"),
    ("scared", "nervousness"),
    ("worried", "nervousness"),
    ("stressed", "nervousness"),
    ("overwhelmed", "nervousness"),
    ("panicking", "nervousness"),
    ("tension", "nervousness"),

    # Neutral / Calm
    ("Today was just a normal day. Nothing special happened.", "neutral"),
    ("I read a book and drank some tea. It was fine.", "neutral"),
    ("Feeling okay, just doing my regular routine.", "neutral"),
    ("It's a quiet afternoon, just relaxing at home.", "neutral"),
    ("I feel balanced and peaceful today.", "neutral"),
    ("Just reflecting on my thoughts, feeling calm.", "neutral"),
    ("okay", "neutral"),
    ("fine", "neutral"),
    ("normal", "neutral"),
    ("nothing much", "neutral"),
    ("just chill", "neutral"),
    ("calm", "neutral"),
    ("peaceful", "neutral"),
    ("average day", "neutral"),
]

# Separate features (text) and labels (emotion)
texts = [item[0] for item in data]
labels = [item[1] for item in data]

print("Training Local ML Emotion Model...")

# 2. Create an ML Pipeline
model = make_pipeline(TfidfVectorizer(stop_words='english'), MultinomialNB(alpha=0.5))

# 3. Train the model
model.fit(texts, labels)

# 4. Save the trained model to a file
model_filename = "local_emotion_model.pkl"
joblib.dump(model, model_filename)

print(f"Model successfully saved to {model_filename}!")

# Quick Test
test_sentences = [
    "good",
    "I am so incredibly happy today!",
    "This is frustrating and annoying.",
    "I feel a bit lost and very sad.",
    "bad",
    "okay"
]

print("\nQuick Prediction Test:")
for text in test_sentences:
    pred = model.predict([text])[0]
    print(f"Text: '{text}' --> Predicted Emotion: {pred}")
