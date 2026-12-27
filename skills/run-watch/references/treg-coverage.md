# Treg coverage

The table and pilot below are historical examples. Never run these queries by default. Use the active topics, allowed networks and current dates.

Only when Treg is enabled and available, use the selected CLI or MCP transport to check the live catalogue before use. Start with the free route when available. Follow the credit and approval rules in [treg.md](treg.md). Search public material only. No account connection, subscription, top-up or post is part of collection.

| Network | Routed tool | Test query on 2026-12-26 | Returned |
|---|---|---|---:|
| Reddit | treg.reddit.search.posts | homelab, newest first | 25 |
| X | treg.x.search.posts | ITConnect_fr or Numerama since 25 December | 20 |
| YouTube | treg.youtube.search.videos | ByteByteGo AI Agent Design Patterns | 20 |
| LinkedIn | treg.linkedin.search.posts | IT-Connect Microsoft Patch Tuesday décembre 2026 | 10 |
| Instagram | treg.instagram.hashtag.posts | homelab | 10 |
| TikTok | treg.tiktok.search.videos | Claude Code français | 1 |

The test returned 86 candidates at zero cost. At 22:06 Paris time, 22 Reddit and 12 X entries had timestamps in the previous 24 hours. YouTube supplied relative times. Match video IDs to channel feeds. None of the sampled LinkedIn, Instagram or TikTok results had a timestamp in that window. These counts measure retrieval only.

Examples include a [Tailscale dashboard on Reddit](https://www.reddit.com/r/Tailscale/comments/1yuai3s/i_built_a_dashboard_that_shows_what_my_tailnet/), an [IT-Connect repost on X](https://x.com/ITConnect_fr/status/2136885018957938958) and the [ByteByteGo episode](https://www.youtube.com/watch?v=6dutPp422mE) already in the pilot.

## Every run

- Record the run time, query, tool, result count, verified dates in scope, retained original links, errors and cost per network in the internal collection record. Include zero counts. Distinguish an unavailable source from a successful search yielding no recent news.
- Try a different query if results are stale. Check original timestamps independently. Exclude duplicates and promotional material. Never treat a repost date as the event date.
- Use treg.web.search.news for recent coverage, treg.web.search for primary documents and treg.web.extract for public article text. All three returned useful responses during the test, including the IT-Connect Patch Tuesday article. Compare extracted text with the original. Do not pass credentials or private links.
- For selected videos, try public captions first. If unavailable, check the live price of crawl4ai.youtube.video.captions before considering paid retrieval. Keep operational details out of the newsletter.
