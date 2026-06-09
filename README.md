# 📅 Telegram Native Bulk Message Scheduler

Schedule hundreds of Telegram messages in one shot using **Telegram's native scheduling system**.  
Once created, messages are stored on Telegram's servers — your script/server can be turned off completely.

---

## ✅ Features

- Login with your Telegram user account (Telethon session)
- Target any username, user ID, group, or channel
- Multiline + emoji message support
- Set time in IST (Asia/Kolkata) — HH:MM format
- Set start/end date in DD/MM/YYYY
- Daily or every N days repeat
- Preview before confirming
- Safety cap: max 100 scheduled messages per run
- FloodWait handling with auto-retry
- Full success/failure log saved to `logs/`

---

## 🚀 Setup

### 1. Get API credentials
Go to **https://my.telegram.org/apps** and create an app.  
Copy your `API_ID` and `API_HASH`.

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure .env
```bash
cp .env.example .env
# Edit .env and fill API_ID and API_HASH
```

### 4. Run
```bash
python main.py
```

First run will ask for your phone number and OTP to create a session.  
Session is saved in `sessions/` — subsequent runs won't ask for login.

---

## 📋 Usage Flow

```
📌 Target (@username / user_id / @group / @channel): @mychannel

✉️  Message text (multiline supported, emoji ✅):
  Hello! 👋
  This is a scheduled message.
  END

⏰ Schedule time [HH:MM] (IST, default 09:00): 10:00
📅 Start date [DD/MM/YYYY]: 15/06/2025
📅 End date   [DD/MM/YYYY]: 30/06/2025
🔁 Repeat every N days (default 1 = daily): 1

─────────────────────────────────────────────
📋  PREVIEW
─────────────────────────────────────────────
  Target       : @mychannel
  Time (IST)   : 10:00
  Repeat       : Every 1 day(s)
  Total msgs   : 16
  First date   : 15 Jun 2025
  Last date    : 30 Jun 2025

⚠️  Type YES to start scheduling: YES

✅ [1/16] Scheduled — 15 Jun 2025 10:00 IST
✅ [2/16] Scheduled — 16 Jun 2025 10:00 IST
...
```

---

## ⚠️ Important Notes

| Point | Detail |
|-------|--------|
| **Max messages** | 100 per run (safety limit) |
| **Past dates** | Automatically skipped |
| **FloodWait** | Auto sleeps and retries |
| **Session** | Saved in `sessions/` — keep safe, don't share |
| **After script exits** | Messages stay scheduled on Telegram ✅ |
| **Timezone** | All times are Asia/Kolkata (IST) |

---

## 📁 Folder Structure

```
tg-bulk-scheduler/
├── main.py              # Main script
├── requirements.txt
├── .env.example
├── README.md
├── sessions/            # Telethon session files (auto-created)
└── logs/                # Schedule logs (auto-created)
```

---

## 🐍 Python Version

Python **3.9+** required (uses `zoneinfo` module).
