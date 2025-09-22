import requests
from datetime import datetime, timedelta
from dateutil import parser
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# -------- CONFIG --------
BEARER_TOKEN = os.getenv("BEARER_TOKEN")
HEADERS = {"Authorization": f"Bearer {BEARER_TOKEN}"}

# -------- UTILITY FUNCTIONS --------
def get_user(username):
    """Validate handle and get user ID"""
    url = f"https://api.twitter.com/2/users/by/username/{username}"
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200:
        return None
    
    data = r.json()
    if "data" not in data:
        print(f"Handle @{username} not found. Response: {data}")
        return None
    
    return data["data"]

def paginate_request(url, params):
    """Handles pagination for followers/following"""
    results = []
    while True:
        r = requests.get(url, headers=HEADERS, params=params)
        if r.status_code != 200:
            break
        data = r.json()
        print(f" url: {url}, data: {data}")
        if "data" in data:
            results.extend(data["data"])
        if "meta" in data and "next_token" in data["meta"]:
            params["pagination_token"] = data["meta"]["next_token"]
        else:
            break
    return results

# -------- CORE FUNCTIONS --------
def get_tweets_last_week(user_id):
    """Get tweets in the last 7 days"""
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=7)
    url = f"https://api.twitter.com/2/users/{user_id}/tweets"
    params = {
        "start_time": start_time.isoformat("T")+"Z",
        "end_time": end_time.isoformat("T")+"Z",
        "max_results": 100, 
        "tweet.fields": "created_at,public_metrics,referenced_tweets"
    }
    tweets = paginate_request(url, params)
    original = [t for t in tweets if not t.get("referenced_tweets")]
    retweets = [t for t in tweets if t.get("referenced_tweets") and t["referenced_tweets"][0]["type"]=="retweeted"]
    return original, retweets

def get_followers(user_id):
    url = f"https://api.twitter.com/2/users/{user_id}/followers"
    params = {"max_results": 1000}
    return paginate_request(url, params)

def get_following(user_id):
    url = f"https://api.twitter.com/2/users/{user_id}/following"
    params = {"max_results": 1000}
    return paginate_request(url, params)

# -------- MAIN FUNCTION --------
def profile_twitter_handle(username):
    user = get_user(username)
    if not user:
        print(f"Twitter handle @{username} not found.")
        return

    user_id = user["id"]
    print(f"User: {user['name']} (@{username}), ID: {user_id}")

    original, retweets = get_tweets_last_week(user_id)
    print(f"Original tweets in last week: {len(original)}")
    print(f"Reposts (retweets) in last week: {len(retweets)}")
    print(f"Total activity in last week: {len(original) + len(retweets)}")

    followers = get_followers(user_id)
    print(f"Followers ({len(followers)}): {[f['username'] for f in followers]}")

    following = get_following(user_id)
    print(f"Following ({len(following)}): {[f['username'] for f in following]}")

# -------- RUN --------
if __name__ == "__main__":
    username = input("Enter Twitter handle (without @): ")
    profile_twitter_handle(username)
