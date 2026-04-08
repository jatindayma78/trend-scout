# ICT Trading Content Engine — Complete Setup Guide
## 100% Free Stack | Hinglish Content | 7-Agent System

---

## PART 1: GOOGLE CLOUD PROJECT SETUP (FREE)

### Step 1: Create Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Click **"New Project"** → Name it: `trading-gold-content-engine`
3. Note your **Project ID** (you'll need it later)
4. Billing: You do NOT need to add billing for the APIs we use
   - YouTube Data API v3 → 10,000 units/day FREE
   - Google Sheets API → FREE
   - Gmail API → 500 emails/day FREE

### Step 2: Enable APIs
Go to **APIs & Services → Library** and enable each:

```
✅ YouTube Data API v3
   → Search: "YouTube Data API v3" → Enable
   → Quota: 10,000 units/day (each search = 100 units)
   → You get: 100 searches/day for free

✅ Google Sheets API  
   → Search: "Google Sheets API" → Enable
   → Quota: Unlimited reads/writes (within reason)

✅ Gmail API
   → Search: "Gmail API" → Enable
   → Quota: 500 emails/day, 10,000 queries/day
```

### Step 3: Create Service Account (for Sheets + Drive)
1. Go to **APIs & Services → Credentials**
2. Click **"Create Credentials" → Service Account**
3. Name: `trading-gold-bot`
4. Role: **Editor**
5. Click **"Create Key" → JSON** → Download as `service_account.json`
6. **IMPORTANT**: Share your Google Sheet with the service account email
   - Format: `trading-gold-bot@trading-gold-content-engine.iam.gserviceaccount.com`

### Step 4: Create YouTube API Key
1. **APIs & Services → Credentials → Create Credentials → API Key**
2. Copy the key → Save as `YOUTUBE_API_KEY` in your `.env` file
3. Optional: Restrict key to YouTube Data API v3 only (security)

### Step 5: Create Gmail OAuth (for sending emails)
1. **APIs & Services → Credentials → OAuth 2.0 Client ID**
2. Application type: **Desktop App**
3. Download the OAuth JSON as `gmail_credentials.json`
4. First run: Browser will open for authorization → approve → saves `token.json`

### Step 6: Create `.env` File
```env
YOUTUBE_API_KEY=AIza...your_key_here
GROQ_API_KEY=gsk_...your_groq_key_here  
GEMINI_API_KEY=AIza...your_gemini_key_here
HF_API_TOKEN=hf_...your_huggingface_token
GOOGLE_SHEET_ID=1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms
GMAIL_FROM=yourname@gmail.com
GMAIL_TO=yourname@gmail.com
```

---

## PART 2: FREE API SETUP (ONE BY ONE)

### A. Groq API (FREE — replaces Claude/GPT-4)
- URL: https://console.groq.com/
- Sign up free → Get API key
- Free tier: 14,400 requests/day, 6,000 tokens/min
- Model: `llama-3.3-70b-versatile` (best free model for ICT analysis)
- Alternative: `mixtral-8x7b-32768` (longer context for scripts)

### B. Google Gemini API (FREE — backup AI)
- URL: https://aistudio.google.com/
- Sign in with Google → Get API key
- Free tier: 1,500 requests/day, 1M tokens/min
- Model: `gemini-2.0-flash-exp` (fastest, best for Hinglish)
- Use for: Long scripts where Groq quota runs out

### C. Hugging Face API (FREE — image generation)
- URL: https://huggingface.co/settings/tokens
- Create free account → Get token
- Free inference: `black-forest-labs/FLUX.1-schnell`
- Limit: ~200 images/day on free tier
- Alternative: Use Canva free plan for thumbnails

```python
# Example: Generate chart markup image for free
import httpx, base64

def generate_chart_image(prompt: str) -> bytes:
    url = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
    headers = {"Authorization": f"Bearer {os.environ['HF_API_TOKEN']}"}
    r = httpx.post(url, headers=headers, json={"inputs": prompt}, timeout=60)
    return r.content  # returns PNG bytes
```

### D. Whisper (FREE — local transcription, no limits)
```bash
pip install openai-whisper
# Then use: whisper your_video.mp4 --language Hindi --task transcribe
```

### E. CapCut (FREE — video editing for Reels)
- Download: capcut.com
- Use templates for Reels, add gold captions manually
- For automation: Use CapCut's batch edit feature

### F. n8n (FREE — workflow automation, self-hosted)
```bash
# One-line setup with Docker:
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
# Access at: http://localhost:5678
```

---

## PART 3: GITHUB ACTIONS CRON (FREE AUTOMATION)

Create `.github/workflows/daily_pipeline.yml`:

```yaml
name: Daily ICT Content Pipeline

on:
  schedule:
    - cron: '30 1 * * *'   # 7:00 AM IST (1:30 AM UTC)
  workflow_dispatch:         # manual trigger

jobs:
  run-pipeline:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: pip install httpx gspread google-auth openai-whisper

      - name: Run Alpha Hunter
        env:
          YOUTUBE_API_KEY: ${{ secrets.YOUTUBE_API_KEY }}
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          GOOGLE_SHEET_ID: ${{ secrets.GOOGLE_SHEET_ID }}
        run: python trend_scout.py

      - name: Upload report
        uses: actions/upload-artifact@v4
        with:
          name: alpha-report
          path: alpha_report_*.json
```

**Add secrets**: GitHub Repo → Settings → Secrets → Actions → New secret

GitHub Actions free: **2,000 minutes/month** (plenty for daily cron)

---

## PART 4: COMPLETE AGENT PIPELINE CODE

### pipeline.py (Master Orchestrator)
```python
"""
Master Pipeline — runs all 7 agents in sequence
Run daily via GitHub Actions cron
"""
import asyncio
from trend_scout import run_alpha_hunter
from scriptwriter import generate_hinglish_script
from chart_architect import generate_thumbnail_prompt
from daily_reporter import send_daily_digest

async def run_daily_pipeline():
    print("🚀 Starting ICT Content Pipeline...")
    
    # Agent 2: Find trending topics
    topics = run_alpha_hunter(outlier_threshold=300, top_n=3)
    
    # Agent 3: Generate scripts for top topic
    top_topic = topics["top_topics"][0]["topic"]
    script = await generate_hinglish_script(
        concept=top_topic,
        format_type="reel",  # or "longform"
        duration=60
    )
    
    # Agent 4: Generate visual prompts
    thumb_prompt = generate_thumbnail_prompt(concept=top_topic)
    
    # Agent 6: Send daily report
    await send_daily_digest(topics=topics, script_preview=script[:200])
    
    print("✅ Pipeline complete!")

if __name__ == "__main__":
    asyncio.run(run_daily_pipeline())
```

### scriptwriter.py (Agent 3 — Hinglish Script Generator)
```python
import httpx, os

async def generate_hinglish_script(concept: str, format_type: str, duration: int) -> str:
    if format_type == "reel":
        prompt = f"""
Write a {duration}-second Hinglish Reel script about: {concept}

STRUCTURE:
[0-10s HOOK - Pattern Interrupt]: Start with a shocking fact or question in Hinglish
[10-45s CONCEPT]: Teach ONE specific ICT concept. Use simple analogies.
[45-60s CTA]: One clear call to action in Hinglish

RULES:
- 60% Hindi/Hinglish, 40% English technical terms
- Include: "Yeh educational content hai, trading mein risk hota hai"
- Hook must be counterintuitive or shocking
- Only ONE ICT concept. Not two, not three.
- End with: "Follow karo daily free ICT education ke liye"

ICT ACCURACY: Correctly define {concept}. Never confuse CHoCH with MSS.
"""
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"}
    body = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8,
        "max_tokens": 800,
    }
    r = httpx.post(url, headers=headers, json=body, timeout=30)
    return r.json()["choices"][0]["message"]["content"]
```

### daily_reporter.py (Agent 6 — Gmail + Sheets)
```python
import os, base64, json
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def send_daily_digest(topics: dict, script_preview: str):
    creds = Credentials.from_authorized_user_file("token.json")
    service = build("gmail", "v1", credentials=creds)
    
    top = topics["top_topics"][0]
    body = f"""
🎯 TRADING GOLD — DAILY DIGEST

📊 TOP TRENDING ICT TOPIC TODAY:
Topic: {top['topic']}
Outlier Score: {top['outlier_score']} (target: >300)
Views in 48h: {top['views_48h']:,}
Source: {top['video_url']}

📝 SCRIPT PREVIEW:
{script_preview}...

📅 PIPELINE STATUS:
✅ Alpha Hunter: Complete ({topics['scanned']} videos scanned)
🔄 Scriptwriter: In progress
⏳ Chart Architect: Pending
⏳ Video Edit: Pending

Tomorrow: Generate next reel on #{top['keyword_match']}
"""
    
    message = MIMEText(body)
    message["to"] = os.environ["GMAIL_TO"]
    message["from"] = os.environ["GMAIL_FROM"]
    message["subject"] = f"Trading Gold Digest — {topics['date']} | Score: {top['outlier_score']}"
    
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    print("✅ Daily digest sent!")
```

---

## PART 5: FREE COST BREAKDOWN

### Monthly Cost: ₹0 (Truly Zero)

| Service | Usage | Free Limit | Monthly Cost |
|---------|-------|-----------|--------------|
| Groq API (Llama 3.3) | ~300 requests/day | 14,400/day | ₹0 |
| Gemini Flash (backup) | ~100 requests/day | 1,500/day | ₹0 |
| YouTube Data API | ~50 searches/day | 100 searches/day | ₹0 |
| Google Sheets API | Unlimited reads | Unlimited | ₹0 |
| Gmail API | 1 email/day | 500/day | ₹0 |
| Hugging Face (images) | ~20 images/day | ~200/day | ₹0 |
| GitHub Actions (cron) | ~30 min/day | 2,000 min/month | ₹0 |
| n8n (self-hosted local) | Local machine | Unlimited | ₹0 |
| Canva Free | Thumbnails | 5GB assets | ₹0 |
| CapCut Free | Reel editing | Unlimited | ₹0 |
| Whisper (local) | Transcription | Unlimited | ₹0 |
| **TOTAL** | | | **₹0/month** |

### Bottlenecks to Watch
- YouTube API: 10,000 units/day — each search = 100 units = 100 searches max
  → Solution: Cache channel stats, don't re-fetch daily
- Groq: Very fast, generous free tier, rarely an issue
- HuggingFace images: 200/day limit — use Canva for extras
- GitHub Actions: 2,000 min/month free — our pipeline uses ~30 min/month

### When to Upgrade (Optional, if channel grows)
| When | Upgrade | Monthly Cost |
|------|---------|--------------|
| 10K+ subscribers | Anthropic Claude API (better scripts) | ~$10/month |
| 50K+ subscribers | Descript Creator plan (better editing) | $15/month |
| 100K+ subscribers | Dedicated VPS for n8n | ~$5/month |

### Total cost at scale (100K subs): ~₹1,700/month ($20/month)

---

## PART 6: INSTALLATION

```bash
# Clone your repo
git clone https://github.com/yourusername/trading-gold-engine
cd trading-gold-engine

# Install dependencies
pip install httpx gspread google-auth google-auth-oauthlib \
            google-api-python-client openai-whisper python-dotenv

# Copy env template
cp .env.example .env
# Fill in your free API keys

# Test run
python trend_scout.py

# Set up GitHub Actions secrets (for automation):
# Go to: github.com/yourusername/trading-gold-engine/settings/secrets/actions
# Add: YOUTUBE_API_KEY, GROQ_API_KEY, GOOGLE_SHEET_ID
```

---

## PART 7: HINGLISH SCRIPT EXAMPLE OUTPUT

**Topic: FVG (Fair Value Gap) — 60s Reel**

```
[0-8s HOOK]
"Bhai, 90% traders ek galti karte hain — woh support resistance dhundte hain...
jab market actually GAPS dhundh raha hota hai. Aaj main tumhe batata hoon kya hai Fair Value Gap."

[8-45s CONCEPT]  
"Dekho — jab market bahut tezi se move karta hai, toh teen candles mein ek gap ban jaata hai.
Pehli candle ki high... aur teesri candle ki low... overlap nahi karti.
Yeh gap hota hai Fair Value Gap — ya FVG.
Smart money always is gap ko fill karta hai before continuing the move.
Matlab — agar bullish FVG bana hai... price wapas aake us zone ko touch karegi.
Wahi hota hai tumhara entry point.
Yeh educational content hai — trading mein risk hota hai."

[45-60s CTA]
"Comment karo FVG agar aaj yeh concept samajh aaya.
Follow karo — daily free ICT education Hindi mein.
Save karo — kal kaam aayega."
```
