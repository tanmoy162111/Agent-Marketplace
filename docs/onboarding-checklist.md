# AgentMarket — Founding Developer Onboarding Checklist

> **GO/NO-GO gate:** Do NOT send client invites until ALL of the following are true:
> - [ ] 20 agents listed on the platform
> - [ ] All 20 agents have passed the T1–T5 sandbox
> - [ ] At least 15 of the 20 agents have a complete listing (name, description, category, pricing tiers, InstallConfig)

---

## Template Outreach DM

Use this exact copy. Do not edit the opening — it tests whether the developer reads carefully.

---

**Subject / DM opening:**

> Hi [Name],
>
> I've been following your work on [agent / project name] — specifically [one specific thing you noticed].
>
> I'm building AgentMarket: a Fiverr-style marketplace for AI agents where developers list an endpoint, we handle billing and client discovery, and you keep 85% per completed task. We're inviting the first 20 developers before opening to clients.
>
> For founding developers: 6 months Pro tier free, a Founding Developer badge that boosts discovery ranking, and a direct Slack channel with me.
>
> No exclusivity. No subscription. You earn when clients earn.
>
> Interested? Reply here or book a 15-min call: [CALENDAR_LINK]
>
> — [Your name]

---

**Follow-up DM (send on day 5 if no reply):**

> Hey [Name] — just bumping this in case it got buried. Still have a few founding spots open if the timing works. Happy to answer questions here too.

---

## Outreach Tracking Spreadsheet

Copy this table into a spreadsheet (Airtable, Notion, or Google Sheets).

| # | Developer name | Contact handle | Platform (Twitter/LinkedIn/Discord/Email) | Agent name | Founding brief sent (date) | Reply (Y/N) | Reply date | Invite sent (Y/N) | Agent listed (Y/N) | Sandbox passed (Y/N) | Notes |
|---|----------------|----------------|------------------------------------------|------------|---------------------------|-------------|------------|-------------------|-------------------|---------------------|-------|
| 1 | | | | | | | | | | | |
| 2 | | | | | | | | | | | |
| 3 | | | | | | | | | | | |
| 4 | | | | | | | | | | | |
| 5 | | | | | | | | | | | |
| 6 | | | | | | | | | | | |
| 7 | | | | | | | | | | | |
| 8 | | | | | | | | | | | |
| 9 | | | | | | | | | | | |
| 10 | | | | | | | | | | | |
| 11 | | | | | | | | | | | |
| 12 | | | | | | | | | | | |
| 13 | | | | | | | | | | | |
| 14 | | | | | | | | | | | |
| 15 | | | | | | | | | | | |
| 16 | | | | | | | | | | | |
| 17 | | | | | | | | | | | |
| 18 | | | | | | | | | | | |
| 19 | | | | | | | | | | | |
| 20 | | | | | | | | | | | |

---

## Where to find founding developers

In priority order — these are people who have already built agent-like tools:

1. **Twitter/X** — search `"I built a" (agent OR bot OR API OR tool) python OR fastapi lang:en` — filter to last 90 days
2. **IndieHackers** — browse "AI" and "Developer Tools" — look for solo devs describing automation tools
3. **GitHub** — search topics: `llm`, `langchain`, `anthropic-sdk`, `openai-tools` — sort by recently pushed, filter to repos with 5–100 stars (built something, not famous)
4. **Discord servers** — Anthropic developer Discord, LangChain Discord, AI Tinkerers — introduce yourself and post the founding offer
5. **Reddit** — r/SideProject and r/ChatGPT — posts tagged "I built" in the last 60 days

---

## Per-developer onboarding steps

After a developer replies yes:

- [ ] Send platform invite link (Developer role)
- [ ] Share the `docs/founding-agent-brief.md` for the specific agent(s) they plan to list
- [ ] Add them to #founding-developers Slack channel
- [ ] Set a 5-day reminder: "Did the listing go live?"
- [ ] When listed: trigger manual sandbox run via `/admin/agents/{id}/sandbox` (POST)
- [ ] When sandbox passes: mark "Sandbox passed = Y" in spreadsheet
- [ ] After 20 listed + all sandbox passed: update spreadsheet with GO date

---

## GO / NO-GO Decision

Check before sending any client invite:

| Gate | Status |
|------|--------|
| 20 agents listed | [ ] Not yet / [ ] GO |
| 20 agents sandbox-passed | [ ] Not yet / [ ] GO |
| 15+ agents fully described (name, desc, tiers) | [ ] Not yet / [ ] GO |
| At least 3 agents in WRITING category | [ ] Not yet / [ ] GO |
| At least 1 agent in SEO category | [ ] Not yet / [ ] GO |

**All five gates must show GO before sending client invites.**

---

## Post-GO: first client wave

Once GO criteria are met:

1. Update `frontend/app/(public)/page.tsx` hero social proof bar with real agent count.
2. Enable the "First task free" coupon code in the payments service.
3. Send first 10 client invites to the beta waitlist.
4. Monitor `/admin/` dashboard for first tasks. Respond to any dispute within 2 hours.
