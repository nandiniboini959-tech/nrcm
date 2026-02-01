import requests
import sys

BASE_URL = "http://127.0.0.1:5000"
SESSION = requests.Session()

def test_login():
    try:
        # Get login page first to set cookies if needed (though not strictly necessary for simple post)
        r_get = SESSION.get(BASE_URL + "/login")
        
        # Post creds
        payload = {"username": "admin", "password": "password"}
        r_post = SESSION.post(BASE_URL + "/login", data=payload)
        
        if r_post.status_code == 200 and "Dashboard" in r_post.text:
            print("[\u2713] Login successful.")
            return True
        else:
            print(f"[X] Login failed. URL: {r_post.url}")
            return False
    except Exception as e:
        print(f"[X] Login error: {e}")
        return False

def test_chat_api_multilang():
    try:
        # Test Hindi response
        payload = {"message": "What is Python?", "difficulty": "easy", "language": "hi"}
        r = SESSION.post(BASE_URL + "/api/chat", json=payload)
        data = r.json()
        if r.status_code == 200 and "lokpriya" in data["text"]:
            print("[\u2713] Multi-language Chat API (Hindi) worked.")
            return True
        else:
            print(f"[X] Multi-language Chat API failed. Resp: {data['text']}")
            return False
    except Exception as e:
        print(f"[X] Chat API error: {e}")
        return False

if __name__ == "__main__":
    print(f"Testing V2 {BASE_URL}...")
    if test_login():
        test_chat_api_multilang()
        print("\nALL V2 CHECKS PASSED")
    else:
        print("\nLOGIN FAILED - CANNOT PROCEED")
