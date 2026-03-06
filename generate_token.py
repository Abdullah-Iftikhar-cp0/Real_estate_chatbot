"""
Run this ONCE to generate a fresh token.pickle with correct calendar scope.
Place this in your project root and run:  python generate_token.py
"""

import os
import pickle
from dotenv import load_dotenv
load_dotenv()

SECRET_FILE = os.getenv("GOOGLE_CLIENT_SECRET_FILE", "client_secret.json")
TOKEN_FILE  = os.getenv("GOOGLE_TOKEN_PICKLE", "token.pickle")

# MUST be full calendar access — not readonly
SCOPES = ["https://www.googleapis.com/auth/calendar"]

print("=== Token Generator ===\n")

# Check client_secret.json exists
if not os.path.exists(SECRET_FILE):
    print(f"ERROR: '{SECRET_FILE}' not found.")
    print("Download from Google Cloud Console > APIs & Services > Credentials > OAuth 2.0 Client > Download JSON")
    exit(1)

# Delete old token if exists
if os.path.exists(TOKEN_FILE):
    os.remove(TOKEN_FILE)
    print(f"Deleted old {TOKEN_FILE}\n")

# Generate fresh token
print("Opening browser — sign in with YOUR Google account...\n")
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_secrets_file(SECRET_FILE, SCOPES)
creds = flow.run_local_server(port=0)

# Verify scope is correct
print(f"\nScopes granted: {list(creds.scopes)}")
if "https://www.googleapis.com/auth/calendar" not in (creds.scopes or []):
    print("\nERROR: Wrong scope granted! You must allow full calendar access.")
    print("Go to Google Cloud Console > OAuth consent screen and make sure")
    print("the Calendar API scope is set to /auth/calendar (not /auth/calendar.readonly)")
    exit(1)

# Save token
with open(TOKEN_FILE, "wb") as f:
    pickle.dump(creds, f)
print(f"\nSUCCESS — {TOKEN_FILE} saved with correct scope.")

# Auto-detect and print calendar ID
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
service = build("calendar", "v3", credentials=creds)
cal_list = service.calendarList().list().execute()

print("\nYour calendars:")
owner_id = None
for cal in cal_list.get("items", []):
    role = cal.get("accessRole", "?")
    name = cal.get("summary", "?")
    cid  = cal.get("id", "?")
    print(f"  [{role}]  {name}  =>  {cid}")
    if role == "owner" and not owner_id:
        owner_id = cid

if owner_id:
    print(f"\nPut this in your .env file:")
    print(f"  GOOGLE_CALENDAR_ID={owner_id}")
else:
    print("\nNo owner calendar found. Use GOOGLE_CALENDAR_ID=primary in .env")