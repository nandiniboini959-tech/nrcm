import requests
import sys

BASE_URL = "http://127.0.0.1:5000"

def test_homepage():
    try:
        r = requests.get(BASE_URL + "/")
        if r.status_code == 200 and "Lumina AI" in r.text:
            print("[\u2713] Homepage loaded successfully.")
            return True
        else:
            print(f"[X] Homepage failed. Status: {r.status_code}")
            return False
    except Exception as e:
        print(f"[X] Homepage invalid: {e}")
        return False

def test_chat_api():
    try:
        payload = {"message": "What is Python?", "difficulty": "easy"}
        r = requests.post(BASE_URL + "/api/chat", json=payload)
        data = r.json()
        if r.status_code == 200 and "text" in data and "Python" in data["text"]:
            print("[\u2713] Chat API worked. Response:", data["text"][:50] + "...")
            return True
        else:
            print(f"[X] Chat API failed. Status: {r.status_code}, Resp: {r.text}")
            return False
    except Exception as e:
        print(f"[X] Chat API error: {e}")
        return False

def test_quiz_api():
    try:
        payload = {"topic": "python"}
        r = requests.post(BASE_URL + "/api/quiz/generate", json=payload)
        data = r.json()
        if r.status_code == 200 and isinstance(data, list) and len(data) > 0:
            print("[\u2713] Quiz API generated questions successfully.")
            return True
        else:
            print(f"[X] Quiz API failed. Resp: {r.text}")
            return False
    except Exception as e:
        print(f"[X] Quiz API error: {e}")
        return False

if __name__ == "__main__":
    print(f"Testing {BASE_URL}...")
    success = test_homepage() and test_chat_api() and test_quiz_api()
    if success:
        print("\nALL CHECKS PASSED")
    else:
        print("\nSOME CHECKS FAILED")
