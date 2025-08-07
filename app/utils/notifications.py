import requests

def send_slack_notification(message: str, webhook_url: str):
    payload = {"text": message}
    try:
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Slack Notification Failed: {e}")

def send_teams_notification(message: str, webhook_url: str):
    payload = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "summary": "Notification",
        "text": message,
    }
    try:
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Teams Notification Failed: {e}")

# ✅ Add this function to fix the ImportError
def send_feedback_notification(message: str, slack_url: str = "", teams_url: str = ""):
    if slack_url:
        send_slack_notification(message, slack_url)
    if teams_url:
        send_teams_notification(message, teams_url)
