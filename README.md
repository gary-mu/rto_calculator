# rto_calculator

A Streamlit app for working out how many days you need in the office under a
return-to-office policy, keeping track of the days you have been in, and
deciding where to put PTO. Live at https://rto-calculate.streamlit.app/.

## What it does

- **Required days.** A percentage of each month's workdays, rounded up to a
  whole day (21 days at 60% is 13).
  A workday is a weekday that is not a company holiday (US federal holidays,
  the day after Thanksgiving and, optionally, the Christmas break).
- **Tracking.** Point at a day (or tap it) and a wheel of marks opens around
  it: in office, PTO, sick day, other absence. The app shows what is still to
  go, and the share of workdays you have been in against the policy's
  percentage, with a progress bar.
- **Your own holidays.** The Company Holidays tab starts from the built-in US
  list; remove or add days, or upload a CSV (`date,name`) to replace it.
- **Appearance.** Five themes, each light or dark, picked in the sidebar and
  remembered. A link can name one: `?theme=cobalt&mode=dark`.
- **PTO-maxxing.** Two planners for the PTO you have left. The quick plan is
  computed: each day goes where it lowers the office days still required, then
  where it buys the longest stretch off. The AI plan asks Gemini
  (`gemini-4-carbon`) to place the days around what you tell it you want. The
  model only proposes dates: the app keeps the ones that are free workdays,
  does all the counting itself, and warns if a month would fall short.

Three things can each either count as a day in the office or be taken out of
the workdays before the percentage is applied, chosen in the sidebar: PTO,
sick days (other absences follow sick days) and company holidays. A new
visitor starts with all three counting as a day in. Sick days and other
absences never use the PTO allowance.

## Optional accounts (sign in with Google)

Signing in is optional. Signed out, everything stays in the browser. Signed
in, the same state is also kept in a database so it follows the person to
their other devices.

- **What is stored:** the policy, the marked days, the holiday list and the
  theme, under a scrambled ID (a salted hash of the Google account ID). No
  name and no email. "Delete account" removes the row.
- **A browser that already has days:** if the account also has days and the
  two differ, the app asks whether to add this browser's days to the account
  or use the account's. Nothing is dropped silently.
- **Two devices at once:** each save names the revision it started from. A
  save from a stale copy is refused, and that device reloads the account
  with a notice.

The sign-in button only appears when both parts below are configured.

**1. Google sign-in.** In Google Cloud Console, create an OAuth client of
type "Web application" with the redirect URI
`https://rto-calculate.streamlit.app/oauth2callback` (and
`http://localhost:8501/oauth2callback` to try it locally). Only the basic
`openid`, `email` and `profile` scopes are used.

**2. The database.** Create a Supabase project and run this in its SQL editor:

```sql
create table rto_state (
  user_key   text primary key,
  payload    text not null,
  rev        bigint not null,
  updated_at timestamptz not null default now()
);
alter table rto_state enable row level security;
```

With row level security on and no policies, only the secret key can read
or write the table.

**3. Secrets** (Streamlit Cloud: the app's Settings, then Secrets; locally:
`.streamlit/secrets.toml`, which is git-ignored):

```toml
[auth]
redirect_uri = "https://rto-calculate.streamlit.app/oauth2callback"
cookie_secret = "a long random string"
client_id = "from Google"
client_secret = "from Google"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"

[sync]
supabase_url = "https://your-project.supabase.co"
supabase_key = "the project's secret (service role) key"
pepper = "another long random string; changing it later orphans every account"
```

To try the signed-in flow on a laptop without either, set `RTO_DEV_USER` to
any name and `RTO_DEV_STORE` to a file path before starting the app. That
stand-in is ignored as soon as `[auth]` is configured.

## The AI planner's key

The AI plan needs a Gemini API key. Without one the button is disabled and
the quick plan still works. The key is read from `GEMINI_API_KEY` (or
`GOOGLE_API_KEY`), first in Streamlit secrets under `[general]`, then in the
environment. Never commit it: `.streamlit/secrets.toml` is git-ignored.

Locally, in `.streamlit/secrets.toml`:

```toml
[general]
GEMINI_API_KEY = "..."
```

On Streamlit Community Cloud: the app's Settings, then Secrets, with the same
two lines.

## Where your days are kept

In your browser's `localStorage`, through the small component in
`components/day_store`. Nothing is stored on the server. The days survive a
reload and a restart of the app, but another browser or device starts empty;
the sidebar has a backup download and restore for moving them.

## Run it

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
```

```bash
.venv/bin/streamlit run rto_app.py
```

```bash
.venv/bin/python -m pytest tests
```

## Keeping the live app awake

Streamlit Community Cloud puts an app to sleep when nobody visits it.
`.github/workflows/keep-awake.yml` opens the app in a headless browser every
two hours (GitHub skips many scheduled slots) with `scripts/keep_awake.py`, and presses the wake-up button if the
app has gone to sleep. It can also be run by hand from the Actions tab.
GitHub pauses scheduled workflows after 60 days without repository activity.

## Layout

- `rto_app.py`: the screen.
- `rto_logic.py`: the calculations, with no Streamlit in them.
- `pto_ai.py`: the Gemini request for the AI plan.
- `legal.py`: the privacy policy and terms of service, shown at `?page=privacy`
  and `?page=terms`. Keep them in step with what the code stores and sends.
- `assets/app-logo*.png`: the logo (browser tab icon and sidebar).
- `sync.py`: optional accounts: the sign-in decision, merging, and the
  database store.
- `tests/`: required days, remaining days, sick days, PTO planning, the AI
  planner's request and error handling, saved state.
- `themes.py`: the five themes (Garden, Ultraviolet, Furrow, Cobalt, Dusk),
  each with a light and a dark ground, as one set of token names.
- `components/month_tray`: the calendar pane, its wheel and holiday tooltips.
- `theme/`: the stylesheets (shared scale, base rules, app styles, calendar
  pane). They hold no colours of their own.
- `_build/`: `puppeteer-core` for the Hallmark linter (`npm install` there).
