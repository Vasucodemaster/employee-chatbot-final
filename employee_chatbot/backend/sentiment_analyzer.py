"""
Sentiment Analysis using VADER
Returns score, label, and mood tier for adaptive bot responses
"""
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    _analyzer = SentimentIntensityAnalyzer()
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False


def analyze(text: str) -> dict:
    if not VADER_AVAILABLE:
        return {"score": 0.0, "label": "Neutral", "mood": "neutral", "emoji": "😐"}

    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.5:
        label, mood, emoji = "Positive", "happy", "😊"
    elif compound >= 0.1:
        label, mood, emoji = "Slightly Positive", "happy", "🙂"
    elif compound > -0.1:
        label, mood, emoji = "Neutral", "neutral", "😐"
    elif compound > -0.5:
        label, mood, emoji = "Slightly Negative", "frustrated", "😕"
    else:
        label, mood, emoji = "Negative", "frustrated", "😟"

    return {"score": round(compound, 3), "label": label, "mood": mood, "emoji": emoji}


def adaptive_prefix(mood: str) -> str:
    """Return an empathy prefix based on detected mood."""
    prefixes = {
        "happy":      "",
        "neutral":    "",
        "frustrated": "I understand your concern and I'm here to help. ",
    }
    return prefixes.get(mood, "")
