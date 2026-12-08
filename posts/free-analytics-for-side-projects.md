---
title: "Free Analytics for Side Projects in 2026: GA4, Cloudflare, Umami, and Plausible"
slug: "free-analytics-for-side-projects"
description: "Cookieless, privacy-friendly, or just-free-enough: the real cost of each analytics option, what free tiers actually include, and what to instrument first."
keywords: ["free analytics for side projects", "privacy friendly analytics", "plausible vs umami", "GA4 free", "cloudflare web analytics"]
cta_trigger: "when you outgrow free"
date: "2026-12-07"
---

# Free Analytics for Side Projects in 2026: GA4, Cloudflare, Umami, and Plausible
Side projects die of two causes: running out of money and running out of users. Analytics exists to tell you which one is happening — but the default choice, GA4, is a 400-pound dashboard configured for ad agencies, not for the person shipping a weekend tool.

You don't need enterprise analytics. You need three numbers: are people arriving, which page converts, and where do they leave. Everything else is noise dressed as insight.

Here's the honest 2026 map of free analytics — including the privacy-first options that skip cookie banners entirely — and what to actually instrument before you spend another weekend building.

## The honest reality

| Option | Free tier (2026) | Privacy | The catch |
| --- | --- | --- | --- |
| Google Analytics 4 | Free, essentially unlimited | Cookie banner territory in EU/UK; data goes to Google | Interface complexity; sampling and retention quirks |
| Cloudflare Web Analytics | Free | Cookieless, no banner needed | Only if your site is behind Cloudflare; metrics are basic |
| Umami | Open source (self-host free); hosted plans start low-cost | Cookieless option, GDPR-friendly posture | Self-hosting is your job; hosted free tier is limited |
| Plausible | Open source (self-host free); cloud is paid | Cookieless, ~1KB script, GDPR-friendly | Cloud has no permanent free tier — budget or self-host |

## The #1 pick for zero-effort: Cloudflare Web Analytics

If your site already sits behind Cloudflare's proxy (free plan is fine), turning on Web Analytics is a toggle — and what you get is genuinely sufficient for a side project.

### What you actually get

- Cookieless, consent-banner-free tracking (a real legal simplification in the EU)
- Pageviews, unique visitors, referrers, top pages, performance basics
- Zero maintenance — it's part of the CDN you're already using

### Where it breaks

- Cloudflare-adjacent only. Origin elsewhere and you're adding a proxy layer just for analytics, which is a strange trade.
- Metrics stop at "what happened." No funnels, no events, no goals — the moment you need "how many clicked the CTA," you've outgrown it.
- No historical data before activation, and granularity is day-level.

### Best for

Everyone whose site is already on Cloudflare. It's free, fast, and banner-free — the defaults done right.

## Runner-up: Umami, the self-hostable middle ground

Umami is the open-source analytics tool that grew up. A ~2KB script, a clean dashboard, and an MIT-style license you can self-host without guilt.

### What you actually get

- Self-hosted: unlimited sites, unlimited events, your database, your retention policy
- Cookieless mode — no consent banner required in most jurisdictions (verify for yours)
- Basic funnels and event tracking in later versions; a REST API if you want to pipe data somewhere
- Optional hosted cloud with a low-cost entry tier if you don't want to run it

### Where it breaks

- Self-hosting means updates, backups, and the occasional migration — the same ops tax as any self-hosted service. For a side project, that's a real cost measured in evenings.
- The hosted free tier (when offered) is quota-limited; serious usage means the paid plan.
- Fewer integrations than the Google-ecosystem tools.

### Best for

Developers who want privacy-first analytics *and* event tracking, and don't mind owning one more container.

## The purist option: Plausible

Plausible is the privacy-analytics category leader: a ~1KB script, one dashboard page, no cookie banners, and metrics a human can actually read. The catch is purely structural: the cloud product is paid (from a low monthly price), with no permanent free tier — though self-hosting the open-source version is free.

### What you actually get

- The cleanest possible analytics UX: goals, custom events, referrers, no noise
- Cookieless by design; GDPR/CCPA-friendly without configuration
- Self-host free forever via Docker if you accept the ops burden

### Where it breaks

- Cloud costs money from day one — for a zero-budget side project, "self-host or nothing" is the honest framing
- Self-hosted Plausible requires ClickHouse and Postgres behind it — heavier ops than Umami's stack
- No heatmap/session-recording features (which is a feature, unless you need them)

### Best for

Projects with a budget-or-VPS bias toward privacy, and people who hate dashboards more than they hate configuration.

## And GA4?

GA4 is free, unlimited, and powerful — for teams with an analyst. For a solo side project it's overhead: the interface buries the three numbers you need, EU cookie-consent requirements apply, and data flows into Google's ad ecosystem (which may or may not matter for your specific project — but know it's a choice you're making).

If you use GA4 anyway, fine — pair it with a privacy-first tool for daily driving and use GA4 for deep dives. Just don't let "we have GA4" be the reason you never instrument the one event that matters (the CTA click).

## What to instrument (the actual advice)

Whatever tool you pick, wire exactly these before adding anything else:

1. **Page view on every page** — baseline traffic sanity
2. **One goal: the CTA click** — the button that moves people toward revenue. This is the only number that predicts income.
3. **Referrer tracking** — where your traffic actually comes from (it's never where you think)
4. **Weekly 10-minute review** — same time every week; look at goal rate, not pageviews

More dashboards won't grow the project. The CTA-click number will, because it's the leading indicator of the thing that pays you.

## When you outgrow free

Analytics free tiers outlive most side projects — the real ceiling isn't data, it's what you do with it. Traffic arrives, the goal rate is measurable, and now the question flips from "are people coming?" to "are they buying?" Measuring interest is free forever; *capturing* it — the email list, the funnel, the checkout — is the platform decision.

That's **when you outgrow free** analytics: not when the dashboards stop, but when the numbers start demanding a business. [systeme.io](https://systeme.io/haythomp) is the capture layer that pairs with any analytics stack — free plan includes the funnel and email pieces, 14-day trial, no card, so the conversion side of your project can exist before the paid side does.

| Tool | Best for | Free tier survives… |
| --- | --- | --- |
| Cloudflare Web Analytics | Sites already on Cloudflare | Indefinitely |
| Umami self-hosted | Privacy + events, DIY ops | Forever (your server) |
| Plausible self-hosted | Purist privacy, heavier ops | Forever (ClickHouse willing) |
| GA4 | Deep dives, ecosystem gravity | Indefinitely (your patience) |
| systeme.io free | Converting the traffic you measure | Until funnel scale needs paid |

## Bottom line

Turn on Cloudflare Web Analytics today if you're already behind Cloudflare; otherwise self-host Umami or just use GA4 and resist the rabbit hole. Then instrument the CTA click — one goal, weekly review, ten minutes. Traffic you can't convert is trivia; traffic you can is a business starting.

Build the business side free: [systeme.io](https://systeme.io/haythomp).

[Back to the honest comparison table](#the-honest-reality)