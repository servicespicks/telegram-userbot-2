# telegram-userbot-2

A separate Telethon userbot for sending owner-configured scheduled messages to one approved Telegram group.

## Setup

1. Create a private `.env` file by copying `.env.example`.
2. Add the new Telegram account's API ID, API Hash and String Session to `.env`.
3. Set `CHAT_ID` to the numeric ID of the target group.
4. Set `SCHEDULE_JSON` to the messages and Bangladesh-time schedule approved for that group.
5. Install dependencies with `pip install -r requirements.txt`.
6. Run with `python main.py`.

Example schedule:

```json
[
  {"time": "12:10", "text": "Your approved group message"},
  {"time": "14:12", "text": "Another approved group message"}
]
```

Times use `TIMEZONE` (default: `Asia/Dhaka`) and repeat daily. The bot only targets the single configured `CHAT_ID`.

## Security

- Never commit `.env`, API credentials, or a Telegram session string.
- Keep this userbot on a Telegram account whose owner has authorized its use.
- Add it to the target group only with the group owner's/admin's permission.
- Do not use it for unsolicited bulk messages, spam, or bypassing group restrictions.
- If a session string is exposed, revoke that session in Telegram and create a new one.
