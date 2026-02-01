import requests
import os

BASE_URL = "http://127.0.0.1:5000"
SESSION = requests.Session()

def test_login():
    try:
        r_post = SESSION.post(BASE_URL + "/login", data={"username": "admin", "password": "password"})
        return r_post.status_code == 200
    except: return False

def test_global_chat():
    try:
        payload = {"message": "Rocket Science", "language": "en"}
        r = SESSION.post(BASE_URL + "/api/chat", json=payload)
        return "fascinating" in r.json()["text"]
    except: return False

def test_upload_and_summary():
    try:
        # Create dummy file
        with open("test.txt", "w") as f: f.write("This is a test document about Artificial Intelligence.")
        
        # Upload
        files = {'file': open('test.txt', 'rb')}
        r_up = SESSION.post(BASE_URL + "/api/upload", files=files)
        
        # Summary
        r_sum = SESSION.post(BASE_URL + "/api/summary")
        
        # Clean up
        try: os.remove("test.txt")
        except: pass
        return r_up.status_code == 200 and "AI" in r_sum.json()["text"]
    except Exception as e: 
        print(e)
        return False

if __name__ == "__main__":
    if test_login() and test_global_chat() and test_upload_and_summary():
        print("ALL CHECKS PASSED")
    else:
        print("FAILED")
