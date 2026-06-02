"""
Rasa Custom Actions — forwards to Flask backend
"""
import logging
import requests
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

FLASK_API = "http://localhost:5000/api"
logger = logging.getLogger(__name__)


class ActionHandleChat(Action):
    def name(self) -> Text:
        return "action_handle_chat"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict]:

        user_message = tracker.latest_message.get("text", "")
        intent = tracker.latest_message.get("intent", {}).get("name", "fallback")

        # Get user_id from metadata (set by Streamlit)
        user_id = tracker.get_slot("user_id") or 1

        try:
            resp = requests.post(
                f"{FLASK_API}/rasa_webhook",
                json={"message": user_message, "intent": intent, "user_id": user_id},
                timeout=5
            )
            data = resp.json()
            dispatcher.utter_message(text=data.get("text", "I'm here to help!"))
        except Exception as e:
            logger.error(f"Flask API error: {e}")
            dispatcher.utter_message(
                text="I'm experiencing a connectivity issue. Please try again in a moment."
            )
        return []
