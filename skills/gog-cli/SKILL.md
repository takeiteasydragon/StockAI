# gog CLI — Google Workspace CLI Tool

## Overview

`gog` is a command-line tool for interacting with Google Workspace services (Gmail, Calendar, Drive, Docs, Sheets, etc.). Binary location: `.gog-toolkit/gog` (relative to workspace root).

**Version:** v0.11.0

## Environment Setup

```bash
export GOG_KEYRING_PASSWORD=cowork123
```

The gog binary is at: `/sessions/<session-id>/mnt/1_Project_FinAI/.gog-toolkit/gog`

Config files are stored at:

- Credentials: `~/.config/gogcli/credentials.json`
- Keyring: `~/.config/gogcli/keyring/`

**IMPORTANT:** On first use in a new session (sandbox), the config directory (`~/.config/gogcli/`) may not exist. You must copy from the workspace:

```bash
mkdir -p ~/.config/gogcli
cp /path/to/workspace/.gog-toolkit/config/credentials.json ~/.config/gogcli/credentials.json
cp -r /path/to/workspace/.gog-toolkit/config/keyring ~/.config/gogcli/keyring
```

## OAuth Authorization (CRITICAL — Read This First!)

### The Problem in Sandbox/Cowork Environment

The standard `gog auth add` command starts a local HTTP server on `127.0.0.1:<random-port>` to receive the OAuth callback. **This does NOT work in the Cowork sandbox** because:

1. The sandbox VM's localhost is isolated from the user's browser
2. When the user completes OAuth in the browser, the callback redirects to `127.0.0.1:<port>` which cannot reach the sandbox's listener
3. The auth process will hang or fail silently

### Solution: Use `--remote` Flag (Two-Step Flow)

The `--remote` flag enables a server-friendly OAuth flow that does NOT require a local listener. It works in two steps:

#### Step 1: Generate the authorization URL

```bash
export GOG_KEYRING_PASSWORD=cowork123
gog auth add <email> --services <service> --remote --step 1
```

This outputs an `auth_url` — open this in the user's browser (via Chrome MCP `navigate`).

#### Step 2: User completes OAuth, capture the redirect URL

After the user clicks through Google's consent screen, the browser will redirect to `http://127.0.0.1:<port>/oauth2/callback?state=...&code=...`. This page will show an error (connection refused) — **this is expected and normal**.

**Capture the full URL from the browser** (via Chrome MCP tab context or screenshot), then feed it back to gog:

```bash
export GOG_KEYRING_PASSWORD=cowork123
gog auth add <email> --services <service> --remote --step 2 --auth-url "<full-redirect-url>"
```

If successful, output shows:

```
email    <email>
services <service>
client   default
```

### Complete Working Example

```bash
# 1. Setup environment
export GOG_KEYRING_PASSWORD=cowork123

# 2. Ensure config files are in place
mkdir -p ~/.config/gogcli
cp /workspace/.gog-toolkit/config/credentials.json ~/.config/gogcli/credentials.json
cp -r /workspace/.gog-toolkit/config/keyring ~/.config/gogcli/keyring

# 3. Step 1 — Generate auth URL
gog auth add longhaitao@gmail.com --services gmail --remote --step 1
# => Outputs auth_url, open in browser via Chrome MCP

# 4. User clicks through Google consent in browser
# => Browser redirects to http://127.0.0.1:<port>/oauth2/callback?state=...&code=...
# => Page shows error (normal!)

# 5. Step 2 — Exchange the callback URL for a token
gog auth add longhaitao@gmail.com --services gmail --remote --step 2 \
  --auth-url "http://127.0.0.1:<port>/oauth2/callback?state=...&code=...&scope=..."
# => Success! Token stored.
```

### Common Mistakes to Avoid

1. **DO NOT use `gog auth add` without `--remote`** — the standard flow starts a localhost listener that is unreachable from the browser in sandbox mode.
2. **DO NOT run the standard auth command in background** (`&`) hoping to catch the callback — the ports don't bridge between sandbox and host.
3. **DO NOT forget to copy credentials.json and keyring** to `~/.config/gogcli/` at session start.
4. **The redirect URL will show a browser error page** — this is normal. The important thing is to capture the full URL from the address bar.

### Available Services

Use `--services` with comma-separated values:

- `gmail` — Email read/write/settings
- `calendar` — Calendar events
- `drive` — Google Drive files
- `docs` — Google Docs
- `sheets` — Google Sheets
- `slides` — Google Slides
- `chat` — Google Chat
- `contacts` — Google Contacts
- `tasks` — Google Tasks
- `forms` — Google Forms
- `appscript` — Apps Script
- `all` — All services
- `user` — Basic user info (default)

## Common Gmail Commands

```bash
# Search emails
gog gmail search "keyword" --max 10 --account longhaitao@gmail.com

# Read an email (plain text)
gog gmail read <message-id> --account longhaitao@gmail.com

# Read email with full HTML (to extract links)
gog gmail read <message-id> --account longhaitao@gmail.com --json

# Send email
gog gmail send --to recipient@email.com --subject "Subject" --body "Body text" --account longhaitao@gmail.com
```

## Troubleshooting

| Error                              | Cause                                       | Fix                                                                                     |
| ---------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------------------- |
| `OAuth client credentials missing` | credentials.json not found at expected path | Copy from `.gog-toolkit/config/credentials.json` to `~/.config/gogcli/credentials.json` |
| `No auth for gmail <email>`        | No OAuth token stored for this service      | Run the `--remote` two-step auth flow described above                                   |
| `missing --account`                | Multiple accounts or no default set         | Always pass `--account longhaitao@gmail.com`                                            |
| Browser callback page shows error  | Expected behavior in sandbox                | Capture the URL and use it with `--step 2`                                              |
