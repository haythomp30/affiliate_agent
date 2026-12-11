# affiliate_agent

Free-vs-paid "developer tool" content site that earns recurring affiliate commissions.
Each post solves a real money problem with a free tool, then funnels a natural CTA to a monetizable platform (systeme.io — 60% recurring, free).

## Deploy
`git push` to this repo (project site: `https://<owner>.github.io/affiliate_agent`) → GitHub Actions `publish.yml` builds the site (`build.py`) and publishes to GitHub Pages. **$0/month.**

## Structure
`posts/*.md` — 5 SEO posts · `build.py` — markdown→HTML (base-URL aware) · `.github/workflows/publish.yml` — Pages deploy · `site/` — generated output (git-ignored)

## Money model
3,000 visitors/mo × 5% close × 40% commission × $35/mo product ≈ **$210/mo** (~$525/mo at $50/mo product).
