"""
Agent 2: The Alpha Hunter — Trend Scout
ICT Trading Content Engine
Language: Python 3.10+
APIs: YouTube Data API v3 (FREE), Groq API (FREE tier)
"""

import os
import json
import datetime
from typing import Optional
import httpx

from dotenv import load_dotenv
load_dotenv()

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL      = "llama-3.3-70b-versatile"  # Free on Groq

ICT_KEYWORDS = [
    "ICT trading", "inner circle trader", "order block", "fair value gap", "FVG",
    "buy side liquidity", "sell side liquidity", "smart money concepts",
    "market structure shift", "change of character", "CHoCH", "silver bullet ICT",
    "breaker block", "mitigation block", "power of 3 ICT", "PD arrays",
    "optimal trade entry", "OTE ICT", "liquidity sweep"
]

# ─────────────────────────────────────────────
# STEP 1: Fetch YouTube channel stats (free API)
# ─────────────────────────────────────────────

def get_channel_avg_views(channel_id: str, sample_size: int = 20) -> float:
    """Get average views for last N videos of a channel."""
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "key": YOUTUBE_API_KEY,
        "channelId": channel_id,
        "part": "id",
        "order": "date",
        "maxResults": sample_size,
        "type": "video"
    }
    r = httpx.get(url, params=params, timeout=15)
    r.raise_for_status()
    video_ids = [item["id"]["videoId"] for item in r.json().get("items", [])]

    if not video_ids:
        return 1.0  # avoid division by zero

    stats_url = "https://www.googleapis.com/youtube/v3/videos"
    stats_params = {
        "key": YOUTUBE_API_KEY,
        "id": ",".join(video_ids),
        "part": "statistics"
    }
    sr = httpx.get(stats_url, params=stats_params, timeout=15)
    sr.raise_for_status()
    items = sr.json().get("items", [])
    views = [int(i["statistics"].get("viewCount", 0)) for i in items]
    return sum(views) / len(views) if views else 1.0


# ─────────────────────────────────────────────
# STEP 2: Search trending ICT videos (last 48h)
# ─────────────────────────────────────────────

def search_trending_ict_videos(max_results_per_keyword: int = 5) -> list[dict]:
    """Search YouTube for ICT trading videos published in the last 48 hours."""
    since = (datetime.datetime.utcnow() - datetime.timedelta(hours=48)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    collected = {}

    for keyword in ICT_KEYWORDS[:8]:  # limit to 8 keywords to save API quota
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "key": YOUTUBE_API_KEY,
            "q": keyword,
            "part": "id,snippet",
            "type": "video",
            "order": "viewCount",
            "publishedAfter": since,
            "maxResults": max_results_per_keyword,
            "relevanceLanguage": "hi",  # prefer Hindi/Hinglish results
        }
        try:
            r = httpx.get(url, params=params, timeout=15)
            r.raise_for_status()
            for item in r.json().get("items", []):
                vid_id = item["id"]["videoId"]
                if vid_id not in collected:
                    collected[vid_id] = {
                        "video_id": vid_id,
                        "title": item["snippet"]["title"],
                        "channel_id": item["snippet"]["channelId"],
                        "channel_title": item["snippet"]["channelTitle"],
                        "published_at": item["snippet"]["publishedAt"],
                        "keyword_match": keyword,
                    }
        except Exception as e:
            print(f"[WARN] Keyword '{keyword}' failed: {e}")
            continue

    return list(collected.values())


# ─────────────────────────────────────────────
# STEP 3: THE OUTLIER SCORE FORMULA
# ─────────────────────────────────────────────

def calculate_outlier_score(
    video_id: str,
    channel_id: str,
    channel_avg_views_cache: dict,
) -> tuple[float, int]:
    """
    OUTLIER SCORE FORMULA:
        score = (views_in_last_48h / channel_avg_views) * 100

    Returns: (outlier_score, current_view_count)
    Target:  score > 300 = trending | score > 500 = viral potential
    """
    # Get video stats
    stats_url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "key": YOUTUBE_API_KEY,
        "id": video_id,
        "part": "statistics"
    }
    r = httpx.get(stats_url, params=params, timeout=15)
    r.raise_for_status()
    items = r.json().get("items", [])
    if not items:
        return 0.0, 0

    current_views = int(items[0]["statistics"].get("viewCount", 0))

    # Get channel average (cached to save API quota)
    if channel_id not in channel_avg_views_cache:
        avg = get_channel_avg_views(channel_id)
        channel_avg_views_cache[channel_id] = avg
    avg_views = channel_avg_views_cache[channel_id]

    # The formula
    score = (current_views / avg_views) * 100 if avg_views > 0 else 0.0
    return round(score, 1), current_views


# ─────────────────────────────────────────────
# STEP 4: AI Analysis with Groq (FREE)
# ─────────────────────────────────────────────

def analyze_with_groq(top_topics: list[dict]) -> str:
    """Use free Groq API (Llama 3.3 70B) to explain why topics are trending."""
    topics_str = json.dumps(top_topics, indent=2)

    prompt = f"""
You are an ICT Trading content strategist. These are today's top trending ICT trading topics on YouTube.
Analyze why each topic is trending and suggest a Hinglish video angle for each.

TRENDING TOPICS:
{topics_str}

For each topic, provide:
1. Why it's trending right now (market context)
2. A Hinglish video title idea (mix Hindi + English)
3. The specific ICT concept to focus on
4. Best format: Long-form (10-15 min) or Reel (60s)

Be specific to ICT methodology. Distinguish between CHoCH, MSS, and BOS correctly.
Keep output concise. Output as JSON array.
"""

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000,
    }
    r = httpx.post(url, headers=headers, json=body, timeout=30)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


# ─────────────────────────────────────────────
# STEP 5: MAIN PIPELINE
# ─────────────────────────────────────────────

def run_alpha_hunter(
    outlier_threshold: int = 300,
    top_n: int = 3,
) -> dict:
    """
    Full Alpha Hunter pipeline.
    Returns the top N trending ICT topics with outlier scores.
    """
    print("🔍 Alpha Hunter: Scanning YouTube for trending ICT content...")
    videos = search_trending_ict_videos()
    print(f"   Found {len(videos)} candidates from last 48h")

    channel_avg_cache = {}
    scored_videos = []

    for v in videos:
        score, views = calculate_outlier_score(
            v["video_id"], v["channel_id"], channel_avg_cache
        )
        if score >= outlier_threshold:
            v["outlier_score"] = score
            v["views_48h"] = views
            scored_videos.append(v)
            print(f"   ✅ Score {score:.0f} — {v['title'][:60]}")

    # Sort by outlier score
    scored_videos.sort(key=lambda x: x["outlier_score"], reverse=True)
    top_topics = scored_videos[:top_n]

    # Format output
    today = datetime.date.today().isoformat()
    output = {
        "date": today,
        "scanned": len(videos),
        "outlier_threshold": outlier_threshold,
        "top_topics": [
            {
                "rank": i + 1,
                "topic": v["title"],
                "channel": v["channel_title"],
                "outlier_score": v["outlier_score"],
                "views_48h": v["views_48h"],
                "video_url": f"https://youtube.com/watch?v={v['video_id']}",
                "keyword_match": v["keyword_match"],
                "published_at": v["published_at"],
            }
            for i, v in enumerate(top_topics)
        ],
    }

    # AI analysis
    if top_topics:
        print("\n🤖 Getting Groq AI analysis...")
        try:
            ai_analysis = analyze_with_groq(output["top_topics"])
            output["ai_content_angles"] = ai_analysis
        except Exception as e:
            output["ai_content_angles"] = f"Groq unavailable: {e}"

    print(f"\n📊 Final Report: {len(top_topics)} trending ICT topics found")
    return output


# ─────────────────────────────────────────────
# STEP 6: SAVE TO GOOGLE SHEETS (via gspread FREE)
# ─────────────────────────────────────────────

def save_to_sheets(result: dict, sheet_id: Optional[str] = None):
    """
    Save outlier results to Google Sheets (free).
    Requires: pip install gspread google-auth
    Setup: Google Cloud service account JSON key
    """
    try:
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_file(
            "service_account.json", scopes=scopes
        )
        gc = gspread.authorize(creds)

        sheet_id = sheet_id or os.environ.get("GOOGLE_SHEET_ID")
        sh = gc.open_by_key(sheet_id)
        ws = sh.worksheet("Alpha Hunter")

        for topic in result["top_topics"]:
            ws.append_row([
                result["date"],
                topic["rank"],
                topic["topic"],
                topic["channel"],
                topic["outlier_score"],
                topic["views_48h"],
                topic["video_url"],
                topic["keyword_match"],
            ])
        print("✅ Saved to Google Sheets")

    except ImportError:
        print("[INFO] Install gspread: pip install gspread google-auth")
    except Exception as e:
        print(f"[WARN] Sheets save failed: {e}")


# ─────────────────────────────────────────────
# ENTRYPOINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    result = run_alpha_hunter(outlier_threshold=300, top_n=3)
    print("\n" + "="*60)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    # Save to JSON backup
    filename = f"alpha_report_{result['date']}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Report saved: {filename}")

    # Optional: save to sheets
    # save_to_sheets(result)
