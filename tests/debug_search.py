import os
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()

def test_search_api():
    api_key = os.getenv("SEARCH_API_KEY")
    cx = os.getenv("SEARCH_ENGINE_ID")
    
    print(f"API Key: {'✅ Set' if api_key else '❌ Missing'}")
    print(f"Search Engine ID: {'✅ Set' if cx else '❌ Missing'}")
    
    if not api_key or not cx:
        print("❌ Please check your .env file")
        return
    
    try:
        service = build("customsearch", "v1", developerKey=api_key)
        res = service.cse().list(q="3GPP Rel17 test", cx=cx, num=1).execute()
        print("✅ Search API working correctly")
        print(f"Found {len(res.get('items', []))} results")
    except Exception as e:
        print(f"❌ Search API Error: {e}")

if __name__ == "__main__":
    test_search_api()
