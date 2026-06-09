"""
Telegram Native Bulk Message Scheduler
Uses Telethon to create Telegram's native scheduled messages.
Once created, messages persist even after script exits.
"""

import os
import asyncio
import random
import logging
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import FloodWaitError

load_dotenv()

API_ID       = int(os.getenv("API_ID", 0))
API_HASH     = os.getenv("API_HASH", "")
SESSION_NAME = os.getenv("SESSION_NAME", "sessions/user_session")
TIMEZONE     = ZoneInfo("Asia/Kolkata")
MAX_MESSAGES = 100

os.makedirs("sessions", exist_ok=True)
os.makedirs("logs", exist_ok=True)

log_filename = f"logs/schedule_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(log_filename, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


def ask(prompt, default=""):
    try:
        val = input(prompt).strip()
        return val if val else default
    except EOFError:
        return default


def ask_multiline(prompt):
    print(prompt)
    print("  (Type END on a new line when done)\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def parse_date(raw):
    return datetime.strptime(raw.strip(), "%d/%m/%Y").date()


def parse_time(raw):
    h, m = raw.strip().split(":")
    return int(h), int(m)


def generate_dates(start, end, every_n):
    dates, current = [], start
    while current <= end:
        dates.append(current)
        current += timedelta(days=every_n)
    return dates


def make_scheduled_dt(d, hour, minute):
    return datetime(d.year, d.month, d.day, hour, minute, tzinfo=TIMEZONE)


async def main():
    print("\n" + "="*55)
    print("   Telegram Native Bulk Message Scheduler")
    print("="*55 + "\n")

    if not API_ID or not API_HASH:
        print("API_ID / API_HASH missing. Edit .env file.")
        return

    target = ask("Target (@username / user_id / @group / @channel): ")
    if not target:
        print("Target cannot be empty.")
        return

    message = ask_multiline("Message text (multiline supported, emoji ok):")
    if not message.strip():
        print("Message cannot be empty.")
        return

    time_raw  = ask("Schedule time HH:MM (IST, default 09:00): ", "09:00")
    start_raw = ask("Start date DD/MM/YYYY: ")
    end_raw   = ask("End date   DD/MM/YYYY: ")
    n_raw     = ask("Repeat every N days (default 1): ", "1")

    try:
        hour, minute = parse_time(time_raw)
        start_date   = parse_date(start_raw)
        end_date     = parse_date(end_raw)
        every_n      = int(n_raw)
    except ValueError as e:
        print(f"Invalid input: {e}")
        return

    if start_date > end_date:
        print("Start date must be before end date.")
        return

    all_dates = generate_dates(start_date, end_date, every_n)

    if len(all_dates) > MAX_MESSAGES:
        print(f"Too many messages ({len(all_dates)}). Max: {MAX_MESSAGES}.")
        return

    if not all_dates:
        print("No dates generated.")
        return

    print("\n" + "-"*55)
    print(f"  Target     : {target}")
    print(f"  Time (IST) : {hour:02d}:{minute:02d}")
    print(f"  Every      : {every_n} day(s)")
    print(f"  Total msgs : {len(all_dates)}")
    print(f"  First date : {all_dates[0].strftime('%d %b %Y')}")
    print(f"  Last date  : {all_dates[-1].strftime('%d %b %Y')}")
    preview = message[:120] + ("..." if len(message) > 120 else "")
    print(f"\n  Message preview:")
    for ln in preview.split("\n"):
        print(f"    {ln}")
    print("-"*55)

    confirm = ask("\nType YES to start scheduling: ")
    if confirm.upper() != "YES":
        print("Cancelled.")
        return

    print("\nConnecting to Telegram...")
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

    async with client:
        await client.start()
        me = await client.get_me()
        log.info(f"Logged in as: {me.first_name} (@{me.username})")
        print(f"Logged in as {me.first_name} (@{me.username})\n")

        try:
            entity = await client.get_entity(target)
        except Exception as e:
            print(f"Cannot find '{target}': {e}")
            return

        success_dates, failed_dates = [], []
        print(f"Scheduling {len(all_dates)} message(s)...\n")

        for idx, d in enumerate(all_dates, 1):
            sdt = make_scheduled_dt(d, hour, minute)
            label = sdt.strftime("%d %b %Y %H:%M IST")
            now_ist = datetime.now(tz=TIMEZONE)

            if sdt <= now_ist:
                log.warning(f"Skipped (past): {label}")
                print(f"  SKIP [{idx}/{len(all_dates)}] {label}")
                failed_dates.append({"date": label, "reason": "past datetime"})
                continue

            try:
                await client.send_message(entity, message, schedule=sdt)
                log.info(f"Scheduled: {label}")
                print(f"  OK   [{idx}/{len(all_dates)}] {label}")
                success_dates.append(label)

            except FloodWaitError as e:
                wait = e.seconds + 5
                log.warning(f"FloodWait {e.seconds}s — sleeping {wait}s")
                print(f"  WAIT FloodWait! Sleeping {wait}s...")
                await asyncio.sleep(wait)
                try:
                    await client.send_message(entity, message, schedule=sdt)
                    log.info(f"Scheduled (retry): {label}")
                    print(f"  OK   [{idx}/{len(all_dates)}] {label} (retry)")
                    success_dates.append(label)
                except Exception as e2:
                    log.error(f"Failed (retry): {label} — {e2}")
                    print(f"  FAIL [{idx}/{len(all_dates)}] {label}")
                    failed_dates.append({"date": label, "reason": str(e2)})

            except Exception as e:
                log.error(f"Failed: {label} — {e}")
                print(f"  FAIL [{idx}/{len(all_dates)}] {label} | {e}")
                failed_dates.append({"date": label, "reason": str(e)})

            if idx < len(all_dates):
                await asyncio.sleep(random.uniform(1, 3))

        print("\n" + "="*55)
        print(f"  Created : {len(success_dates)}")
        print(f"  Failed  : {len(failed_dates)}")
        if failed_dates:
            print("\n  Failed dates:")
            for f in failed_dates:
                print(f"    - {f['date']} -> {f['reason']}")
        print(f"\n  Log: {log_filename}")
        print("="*55)
        print("\nMessages saved on Telegram. Safe to close Termux.")
        log.info(f"Done. Created: {len(success_dates)} | Failed: {len(failed_dates)}")


if __name__ == "__main__":
    asyncio.run(main())
