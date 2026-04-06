# Reminder System Reference — OpenClaw + Tlon

This file explains how to set up care reminders that get delivered to the user
via Tlon Messenger using OpenClaw's cron scheduler.

Read this when the user wants to set up watering reminders, seasonal alerts,
or other recurring plant care notifications.

---

## How it works

OpenClaw has a built-in cron scheduler that can run jobs on a schedule and deliver
the output to the user via Tlon DM. The flow is:

1. Create a cron job with a schedule (recurring or one-shot)
2. The job runs an isolated agent turn with a prompt describing what to check/remind
3. Output is delivered via Tlon DM to the user's ship

## Prerequisites

The user must have:
- OpenClaw installed and running with the Tlon plugin enabled
- Their bot configured with a Tlon channel (`channels.tlon.enabled: true`)
- Cron enabled in their OpenClaw config (`cron.enabled: true`)

If the user hasn't set this up yet, walk them through it gently — don't assume
they know what OpenClaw or cron jobs are. Frame it as "I can set up automatic
reminders that will message you on Tlon."

## Creating reminders

### Watering reminder (recurring)

```bash
openclaw cron add \
  --name "garden-water-check" \
  --cron "0 8 * * *" \
  --tz "America/New_York" \
  --session isolated \
  --message "Check today's weather forecast for [USER_LOCATION]. If no rain is expected and temperature is above 75°F, remind the user to water their garden this evening. If rain is expected, tell them they can skip watering today. Be brief and friendly." \
  --announce \
  --channel tlon \
  --to "dm/~USER_SHIP"
```

### Seasonal task reminder (one-shot)

```bash
openclaw cron add \
  --name "spring-pruning-reminder" \
  --at "2026-03-15T09:00:00" \
  --tz "America/New_York" \
  --session isolated \
  --message "Remind the user that mid-March is a good time to prune their roses and cut back ornamental grasses before new growth starts. Give 2-3 brief, practical tips." \
  --announce \
  --channel tlon \
  --to "dm/~USER_SHIP"
```

### Frost warning check (recurring, seasonal)

```bash
openclaw cron add \
  --name "frost-watch" \
  --cron "0 18 * * *" \
  --tz "America/New_York" \
  --session isolated \
  --message "Check tonight's forecast for [USER_LOCATION]. If temperatures will drop below 35°F, warn the user to cover tender plants or bring potted plants inside. If no frost risk, respond with NO_REPLY." \
  --announce \
  --channel tlon \
  --to "dm/~USER_SHIP" \
  --tools web
```

Note: The `NO_REPLY` token suppresses delivery when there's nothing to report,
so the user doesn't get a "no frost tonight" message every single evening.

## Reminder schedule patterns

### Common cron expressions
- `0 8 * * *` — every day at 8am
- `0 8 * * 1,4` — Monday and Thursday at 8am
- `0 8 * * 1-5` — weekdays at 8am
- `0 9 * * 6` — Saturday at 9am
- `0 8 1,15 * *` — 1st and 15th of each month at 8am

### Recommended reminder cadences by task

| Task | Schedule | Season | Notes |
|------|----------|--------|-------|
| Watering check | Daily 8am | Spring-Fall | Suppress when rain expected |
| Container watering | Daily 7am + 5pm | Summer | Twice daily in hot weather |
| Lawn mowing | Weekly (Sat 9am) | Spring-Fall | |
| Fertilizing | Every 2 weeks | Growing season | |
| Frost watch | Daily 6pm | Spring + Fall | Use NO_REPLY when no risk |
| Pruning roses | One-shot | Late winter | Zone-dependent timing |
| Seed starting | One-shot | 6-8 weeks before last frost | |
| Fall cleanup | One-shot | After first hard frost | |
| Mulching | One-shot | Late spring | After soil warms |

## User interaction patterns

### Setting up reminders conversationally

When a user says something like "remind me to water my tomatoes," follow this flow:

1. **Confirm what they want**: "I can set up a daily morning message on Tlon to 
   remind you about watering. Want me to make it smart — checking the weather 
   first so you only get reminded when it's actually needed?"

2. **Get their timezone** if you don't already know it from location data.

3. **Get their Tlon ship name** if not already known: "What's your Urbit ship 
   name? It looks like ~sampel-palnet."

4. **Confirm before creating**: "Here's what I'll set up: A daily check at 8am 
   Eastern that looks at the weather and only messages you on Tlon if your plants 
   need water. Sound good?"

5. **Provide the cron command** for them to run, or if they have the exec tool
   available, offer to run it directly.

### Generating a seasonal care plan

When a user shares their garden setup and you've determined their zone and plants,
you can offer a full seasonal reminder package:

"Based on your Zone 6b garden with tomatoes, basil, and hydrangeas, here's a 
care calendar I can set up as Tlon reminders:

- **Now → Last frost**: Daily frost watch at 6pm (auto-silences when no risk)
- **After last frost**: Daily smart watering check at 8am  
- **Every 2 weeks**: Fertilizer reminder for tomatoes
- **July**: Reminder to deadhead hydrangeas
- **September**: Heads-up to start fall prep
- **First frost**: Alert to harvest remaining tomatoes

Want me to set all of these up?"

## Displaying the care plan

When generating a visual care plan or dashboard for the user, create a React
artifact that shows:
- Timeline view of their growing season
- Upcoming tasks
- Plant care cards with watering/sun needs
- The cron commands they can copy to set up reminders

This gives the user something tangible even before the reminders are configured.

## Important notes

- Always use `--tz` with the user's timezone. Never assume UTC.
- Use `NO_REPLY` in prompts for conditional reminders so users aren't spammed.
- Keep reminder messages SHORT and friendly. One or two sentences max.
- Include `--tools web` when the reminder needs to check weather forecasts.
- Offer to adjust frequency if the user seems overwhelmed by reminders.
