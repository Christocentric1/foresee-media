# Foresee virality rules

These rules come from studying the most-viewed AI-agent and AI-security videos on YouTube in Dec 2026, using vidIQ view data and scene-by-scene breakdowns. Every daily video and graphic task follows them. They never override the claims rules in a task prompt.

## 0. Where every story comes from (check these first, every run)

Always use the latest attack news (last 24 to 72 hours). Search these in order and pick the freshest story that fits today's module, and prefer stories about AI agents, APIs, identity or machine credentials.

| Source | Why | How to check |
|---|---|---|
| The Hacker News | Fastest daily attack and vulnerability news | thehackernews.com, feed https://feeds.feedburner.com/TheHackersNews |
| BleepingComputer | Breaking ransomware, breaches, malware | bleepingcomputer.com, feed https://www.bleepingcomputer.com/feed/ |
| The Record (Recorded Future News) | Nation-state, government and critical-infrastructure attacks | therecord.media, feed https://therecord.media/feed |
| SecurityWeek | Enterprise breaches, vendor advisories | securityweek.com, feed https://www.securityweek.com/feed/ |
| Dark Reading | Attack techniques and SOC angle | darkreading.com, feed https://www.darkreading.com/rss.xml |
| CISA (KEV catalog and advisories) | Officially confirmed actively-exploited flaws | cisa.gov/known-exploited-vulnerabilities-catalog, cisa.gov/news-events/cybersecurity-advisories |
| Krebs on Security | Investigative scoops | krebsonsecurity.com |
| Associated Press / Reuters / BBC Technology | Mainstream stories with the widest reach | apnews.com/technology, reuters.com/technology/cybersecurity, bbc.co.uk/news/technology |
| NCSC (UK) and ngCERT (Nigeria) | Home-market relevance for UK and Nigeria audiences | ncsc.gov.uk/news, cert.gov.ng |

How to use them: WebSearch "<source> today" or WebFetch the feed. Confirm the story with the affected organisation's own statement, an official advisory, or a second named outlet. If only the attackers claim it, say "still unverified" on screen. Name the outlet on screen as the source chip. Never copy an article's wording: paraphrase.

Mainstream reach wins: a story that also appears on AP, Reuters or BBC (famous victims, governments, celebrities, AI companies) gets far more views than a niche CVE. Prefer it when it fits a module.

## 0.5 How Foresee solves it (match the attack to the module)

Every video and graphic must end with how Foresee handles the issue, using only these approved capability lines. In every case the AI explains its reasoning from the evidence, and nothing changes without a person's approval.

| Attack in the news | Foresee module | What to say it does |
|---|---|---|
| Malware, ransomware, infostealers, suspicious processes on laptops and servers | EDR | Watches endpoints for suspicious behaviour and lets an analyst isolate a device after approval |
| Lateral movement, C2 traffic, exfiltration | Network | Flags unusual connections and traffic patterns between systems |
| Unpatched or exposed systems, KEV flaws, misconfigured cloud storage | Exposure | Finds exposed and vulnerable assets before attackers do |
| Phishing, BEC, malicious attachments | Email | Checks suspicious emails and explains why one looks malicious |
| Stolen logins, MFA fatigue, account takeover, abused service accounts | Identity (ITDR) | Spots risky sign-ins and identity changes |
| Weak or exposed APIs, broken auth, data scraping through APIs | API | Runs security checks on your APIs |
| AI agents, MCP servers, prompt injection, agent tool abuse | Agentic Security (MCP) | Watches what AI agents and their tools are allowed to do |
| Leaked credentials and data for sale | Dark Web | Looks for your company's leaked data and credentials |
| Multi-stage attacks across several systems | XDR | Joins signals from endpoints, network, identity and email into one story |
| Active breaches | Incident Response | Builds the investigation timeline and proposes next steps for a person to approve |
| Regulatory fallout (GDPR, NDPA, ISO 27001, SOC 2) | Compliance | Maps findings and evidence to your frameworks |
| Explaining any alert | AI | Explains each finding in plain language from the evidence |

General capability lines you may always use: Foresee, a product of ClairSights, is an agentic SOC platform; twelve modules in one console; the AI explains its reasoning from the evidence; nothing changes without a person's approval; the Linux agent is available now, and the Windows and macOS agents are awaiting code signing. Never claim Foresee would definitely have stopped a specific real attack. Say what it checks for or watches, not what it would have prevented.

## What the top 10 had in common

| Views | Video | Why it worked |
|---|---|---|
| 5.0M | DOAC Clips, "The REAL Reason AI Is Already Escaping" (long) | A fear-driven question answered by a credible expert |
| 2.5M | Aishwarya Srinivasan, "What an AI agent actually looks like at work" (Short) | Expectation vs reality split in the first 2 s; one request mapped to the 5 hidden systems it touches |
| 1.9M | Fireship, "The most interesting hack in history just got weirder" | A sequel hook, a visual change every 1.5 s, a dry incident told as an epic story, a mid-video twist |
| 1.7M | Sky News, "The Hugging Face story is even scarier than we thought" | Starts mid-story, a timeline that builds, open loops, ends on "we just don't know" |
| 1.5M | Cyb3rMaddy, "Your AI Agent Has Your Passwords Right Now" (Short) | "You" in the title, a past vs now paradigm hook, a reframed question, a one-line takeaway at the end |
| 986K | ByteMonk, "The Truth About the 700 OpenAI Agents…" | A huge number on black at 0 s, neon node diagrams that turn red step by step, scale that escalates |
| 917K | zSecurity, "Uncensored (jailbroken) AI" (Short) | Starts in medias res; frustration mirroring; kinetic pop captions with emoji |
| 354K | David Bombal, "NVIDIA Wants to Stop Rogue AI Agents" (Short) | A second-person risk hook, a "but there's a catch" pivot at 25%, an echo-question ending that loops |
| 318K | Zack Shutt, "Windows Gave The AI Its Own Account" (Short, 5.6% engagement) | Shows the receipts (the official docs on screen); a "to be fair" beat; a kicker in the second half; a debate question that drives comments |
| 160K | Unprompted, "Claude hid malware in a stranger's code…" (14x breakout, 16K-sub channel) | No face; tactile 3D metaphors; a strict 3-colour palette; a calm documentary voice; a step-by-step escalation; an unsettling final line |

Lesson for a small channel: Unprompted (no face, 3D metaphors) and ByteMonk (diagrams only) broke out with no presenter. Craft and story beat brand size.

## 1. Hook (0 to 1.5 s): pick one, never a logo or a greeting
- **In medias res:** open on the most alarming moment of the story. Example: "An AI agent just approved its own access."
- **You-stakes:** a second-person risk. Example: "Your AI agent can log in as you right now."
- **Paradigm flip:** past vs now. Example: "We spent years securing humans. Now the attacker is a machine."
- **Big number on black:** a hard fact from the cited source, on black. Example: "700 agents. Zero internet access."
- **Expectation vs reality:** a split frame.

Frame 1 must already show motion and the hook words on screen. The video's spoken first line, its on-screen text, the cover and the title all make the same promise.

## 2. Structure (35 to 50 s works best for Shorts)
1. Hook (0 to 2 s)
2. Context in one sentence (what happened and who confirmed it: the source chip on screen)
3. Escalation: show the attack step by step, so the stakes grow (1 → 100 → everything)
4. **Pivot at 25 to 40%:** "But here's the catch…" or "And here's the part nobody noticed…"
5. Receipts: the source headline or advisory text shown on screen (paraphrased, outlet named, no real company logos)
6. Foresee answer: the relevant module spots it, the AI explains why, and a person approves. One clear beat, not a pitch.
7. **Stinger or loop:** the last spoken line is an unsettling question or a reframe that leads back into the hook ("So who approved it?"). The tagline goes only on the end card, never spoken as the last line.

## 3. Pacing and visuals
- Change the visual every 1.5 to 2.5 s (a cut, a push-in, a diagram growing, a highlight or a counter). Nothing static for longer than 3 s.
- Make abstractions physical: a key card, a gift box with a bug inside, a puppet hand, a glass bell, a mailbox, a door left ajar.
- Diagrams use neon nodes on a dark background, with the attack path drawn live and turning red.
- Strict palette: navy, electric blue, white, plus one alert accent (orange or red).

## 4. Captions
- Burned in, 1 to 3 words at a time, timed word by word, heavy uppercase sans, white with a dark stroke or a dark pill behind.
- The key word in each line turns electric blue or the alert accent.
- Place them in the upper-middle third, clear of the bottom 15% and the right edge (platform UI).

## 5. Voice
- Calm, documentary, matter-of-fact. Understatement makes alarming facts more believable. No hype words like "insane" or "crazy".
- Second person ("your agent", "your files"). Short sentences. No filler.
- Include one "to be fair" or nuance line. It builds trust and disarms sceptics.

## 6. Titles (YouTube/TikTok, under 60 characters)
Proven patterns:
- `Your AI Agent Has [Your Thing] Right Now`
- `[Named Org/Model] Just Did [Unsettling Action]`
- `The [Story] Is Worse Than We Thought`
- `[Number] AI Agents. [Shocking Twist].` (the number must come from the source)
- `What An AI Agent Actually Does With [X]`

Rules: front-load the scariest word, keep it factual, and never put "Foresee" in the title. The title, cover text and first spoken line each say the promise in different words.

## 7. Covers and thumbnails
- 2 to 5 huge words, maximum contrast, one visual metaphor, one red or orange accent.
- An expectation vs reality split, a giant word, or a big number all outperform busy layouts.
- No small text. The Foresee logo stays tiny.

## 8. Engagement
- End the caption (not the video) with a debate question that has two clear sides, e.g. "Would you give an AI agent admin rights? Yes or no." Comments drive distribution.
- Pin that question as the first line of YouTube and TikTok descriptions when the platform allows.
- Recurring series names build a returning audience. Rotate: "AI AGENT INCIDENT FILES", "IS YOUR AGENT SAFE?", "THE CATCH".

## 9. Hard limits (unchanged)
- Numbers may only be facts stated by the cited source about the incident, attributed on screen. Never numbers about Foresee: no customer counts, speeds, percentages or testimonials.
- No competitor names, no real company logos or UI, no real identifiable people, and no exploit instructions.
- Never claim that an observation proves exploitation, or that an action was carried out.
- Fear must be accurate. If the story is unverified, say "still unverified" on screen.
