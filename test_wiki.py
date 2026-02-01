import requests
import json

def test_wiki(topic):
    print(f"Testing topic: '{topic}'")
    try:
        # Search
        search_url = "https://en.wikipedia.org/w/api.php"
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": topic,
            "format": "json"
        }
        r = requests.get(search_url, params=search_params)
        data = r.json()
        print("Search Response Keys:", data.keys())
        
        if "query" in data and "search" in data["query"]:
            results = data["query"]["search"]
            if not results:
                print("No search results found.")
                return

            title = results[0]["title"]
            print(f"Found Title: {title}")
            
            # Content
            content_url = "https://en.wikipedia.org/w/api.php"
            content_params = {
                "action": "query",
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
                "titles": title,
                "format": "json"
            }
            r2 = requests.get(content_url, params=content_params)
            data2 = r2.json()
            pages = data2["query"]["pages"]
            pid = list(pages.keys())[0]
            print(f"Page ID: {pid}")
            if pid != "-1":
                extract = pages[pid].get("extract", "")
                print(f"Extract Length: {len(extract)}")
                print(f"Extract Preview: {extract[:100]}...")
            else:
                print("Page content missing.")
        else:
            print("Search query failed structure.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_wiki("dbms")
    test_wiki("dog")
