# Editorial selection

Apply after the freshness and verification rules in editorial.md. Combine coverage of one event. Exclude ads, stale reposts, undated material and unverified claims. Label prereleases, experiments and practical lessons. Do not rank by popularity. Record exclusions by reason and do not call the shortlist exhaustive.

Only for the supplied technology catalogue with discovery enabled, look beyond the current stack. Search for agent skills, plugins, MCP servers, Windows tools, Linux and Unix systems, software, hardware and open-source projects. Rotate GitHub Trending and Releases, skills.sh, the official MCP Registry, Show HN, DistroWatch, Windows Insider and specialist media. Validate against maintainers and official releases. Verify supported platforms, pricing, license and permissions where relevant. Never install a discovery. Reward useful unfamiliar ideas even when they have few stars.

## Assessment

The following numbers are defaults. Use the resolved profile weights, thresholds and reading times when different. Give each eligible candidate a brief reason and seven integer marks in this order. Use zero for no evidence, half for limited benefit, maximum for strong direct benefit.

1. Relevance to the reader’s interests and goals, 20.
2. Concrete impact or urgency, 20.
3. Novelty and discovery potential, 15.
4. Practical value for the active audience, 15.
5. Learning value, 10.
6. Evidence quality, 10. Verification is mandatory before scoring.
7. Longer-term significance, 10.

Use urgent=true only for verified critical risks or imminent changes affecting the reader. State the affected product, deadline and action in the headline or short copy. Review critical items manually before delivery.

## Rendering

In issue.json include timestamps keyed by the exact story URL (including video offsets). Each value contains date (ISO 8601 with offset) and date_kind (published or updated). Verify the original publication time or video upload time. Label update-only timestamps explicitly. Never substitute collection time or invent a missing time. Hold unverifiable items.

In issue.json include ratings in stories order. Each object has points (seven integers), reason (French), short (one or two sentences, up to 35 words) and optional urgent (boolean). Supply concise, self-contained headlines for every row. Provide full copy, a local thumbnail and two or three concrete bullets for candidates scoring 85 or above and urgent notices. Other rows may use empty bullets and an empty image name. Use weekly=true only for weekly reviews.

Prioritize urgent items then descending scores. Group by topic and omit empty sections. At 85 use full format, at 60 short, at 30 headline and source, below 30 omit. Shorten overflow before deferring it. Use estimated reading time, with no quotas for stories, formats or topics. Aim for 5–8 minutes daily and 10–15 minutes weekly. Estimate 180 words per minute rounded up to seconds per story, plus four seconds per story and two per new section. Count visible editorial text, excluding URLs and email chrome. After the lower target, shorten subsequent noncritical entries by one tier. Try shorter formats before deferring a story beyond the upper target. Keep verified urgent items at least in summary form even if they exceed the target. Leave quiet editions short. No padding. Set headline to a short French summary of the key retained stories. Check headline and preview after selection. The renderer sets the email subject automatically. Keep ratings in issue JSON for SQLite archival. Never include scores in the email.
