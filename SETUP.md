# Midnight Glass V3 — installation

All artwork is generated locally by `scripts/generate.py`; the repository serves the SVGs directly. No external badge, stats, or image rendering service is required. GitHub and optional WakaTime APIs are the only live data sources. The initial assets show unavailable values as an em dash, not invented counts.

## Install

1. Extract the ZIP. Copy **the contents** of the `midnight-glass-v3` folder (including hidden `.github`) into the root of your existing `majidsaadati/majidsaadati` repository. Replace the old README and `.github/workflows/stats.yml`. Do not replace `.git`. The old `profile/` files are no longer used and can remain or be deleted later. If other workflows still generate V2 assets, disable them.
2. Commit/push the files to the default branch. The workflow is called `Update Midnight Glass Profile`; in Actions, choose it and click Run workflow. It runs daily at 03:17 UTC (GitHub may delay scheduled runs). The YAML explicitly grants only repository contents write permission to the workflow; do not broaden default permissions unnecessarily.
3. For public repository scans, try the default `GITHUB_TOKEN` first. User-level GraphQL or cross-repository calls can be denied; for reliable access, add `PROFILE_READ_TOKEN` (below). The generator labels partial coverage and missing data instead of publishing an error image or pretending zero is known. A successful Actions run alone does not mean all APIs were accessible: review the generated cards and job logs.

## Optional repository secrets

Settings → Secrets and variables → Actions → New repository secret.

- `PROFILE_READ_TOKEN`: a user-authorized GitHub token, preferably a fine-grained personal access token with Metadata (read) and Contents (read) for the repositories intended for analysis. GitHub fine-grained tokens have one resource owner; organization approval or SSO authorization may be required. If a single token cannot read all intended repositories, some will be marked inaccessible; this version does not combine multiple tokens. Do not grant write or admin permissions to the data token. Some user-level GraphQL capabilities may be restricted by token type or org policy.
- `PROFILE_EXTRA_REPOS`: optional whitespace- or comma-separated `owner/repo` entries for additional repositories, including private repositories explicitly authorized for public aggregate reporting. By default the scanner discovers the user's own public repositories only. Do not add company repos unless the company permits this processing and publication of aggregate counts. No private project names, commit messages, branch names, or hashes are written into the generated assets; authorized calendar counts and aggregate totals ARE published, including any restricted contributions the API returns. The public repo can be cloned by anyone and generated data persists in its history. Do not supply a token if this disclosure is not acceptable. The secret values themselves are not committed.
- `WAKATIME_ACCESS_TOKEN`: optional OAuth 2.0 access token with `read_stats` scope, obtained through the WakaTime OAuth authorization-code flow (https://wakatime.com/developers). Do not use the plugin API key for this read operation. Install the WakaTime plugin in your IDE (https://wakatime.com/plugins) and configure its plugin key there to collect activity. Generate a read_stats OAuth token using an app you control; WakaTime documents testing with `https://wakatime.com/oauth/test` as redirect URI. Use the resulting access token, not client secret or authorization code. Only total and daily average for the last seven-day stats range are published. No project names or file paths are published.

## Scope and limitations

- The all-branch count is lifetime unique commit SHAs returned by GitHub's REST commit list, filtered by author `majidsaadati` across the current branch tips of discovered and explicitly added repositories. It does not include deleted/unreachable history, unpushed commits, unmatched author emails, inaccessible repositories, or other hosting services. Rewritten commits can have different SHAs. Partial results are flagged. The script has a request budget of 3,500 per run and respects HTTP failures; an unusually large scan may not complete within the 45-minute workflow limit.
- The 3D landscape represents GitHub's official contribution calendar, not the all-branch commit counter. Column height uses logarithmic scaling and the date values returned by GitHub. Missing calendar data shows a pending-state grid. The cat's status changes with the current UTC day's calendar data if available, and its tail animates independently. SVG animation may depend on the viewer and reduced-motion preferences.
- WakaTime tracks editor activity only from configured plugins; it cannot recover time before tracking started. APIs can be rate-limited or temporarily unavailable. This version displays a missing value rather than preserving stale or erroneous results.
- Public project cards were selected from the supplied GitHub screenshots; names/languages are initial metadata, refreshed on successful public API calls. Confirm links and decide which projects to pin in GitHub itself. The diagram is a conceptual map of skills, not a depiction of the company's actual architecture.
- Run `python3 scripts/generate.py --offline` to regenerate the original pending-state assets (no network access). Running without `--offline` fetches live data using the environment variables above. Do not commit any token, .env, private source, or OAuth client secret.

## References

- GitHub Markdown picture: https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github
- GitHub commits REST: https://docs.github.com/en/rest/commits/commits#list-commits
- GitHub tokens: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- WakaTime API / OAuth: https://wakatime.com/developers
