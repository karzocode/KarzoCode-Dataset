# The 60-tool list: what was verified, what it is for

The project owner supplied a roundup of 60 tools across 10 teams (design, research,
office, SEO, marketing, ads, social, automation, growth, experts), with names, roles
and GitHub links, sourced from an Instagram post by @mnabilai66.

This document records what was done with it, because "here are 60 links" can mean at
least four different things, and only one of them is compatible with the project's
honesty rules.

## 1. What was checked

`scripts/fetch_tool_catalog.py` queries `gh api repos/{owner}/{repo}` for every entry
and writes `config/tool_catalog.json`. Result at fetch time:

| | count |
|---|---|
| Entries supplied | 60 |
| Verified (repo exists, API returned metadata) | **59** |
| Unverifiable | **1** |
| With a usable description | 55 |
| Archived / deprecated by the owner | **3** — `PostHog/mcp`, `pipeboard-co/meta-ads-mcp`, `elevenlabs/elevenlabs-mcp` |
| Licences | MIT 38, Apache-2.0 11, NOASSERTION 6, none 3, AGPL-3.0 1 |
| Primary languages | Python 25, TypeScript 15, JavaScript 6, Shell 6, unknown 4, Rust 1 |

Two links in the source list were wrong, and both are recorded rather than silently
fixed:

- **`tt-ali/archify` → does not exist.** The real repository is `tt-a1i/archify`
  (digit `1`, not letter `l`). Corrected in `config/tool_list.json` with the
  correction noted.
- **`Shopify/dev-mcp` → does not exist.** The closest Shopify-owned repositories are
  `Shopify/dev-mcp-gemini-cli` (a setup guide) and `Shopify/consumer-agent-mcp` (a
  different product). Neither is recorded as this tool. Guessing the mapping is how an
  unverified claim ends up in a dataset.

The 3 archived repositories matter for a different reason: a list that looks like a
2026 snapshot is already partly stale. That is a finding, not a criticism.

## 2. What it is *not*

- **Not training content as-is.** Pasting a marketing roundup into an SFT dataset
  teaches the assistant to promote third-party products, which contradicts the
  identity rules (it has no partners, no endorsements, no vendor claims).
- **Not a capability source.** The catalog stores each repository's *own* one-liner.
  Nothing here says a tool works, is maintained, is safe, or fits the project. Star
  counts are recorded because GitHub reports them, and they are popularity, not quality.
- **Not the assistant's toolbox.** KarzoCode AI does not ship these tools. A record
  that implies otherwise would be false, and the model would repeat it.

## 3. What it *is* for

Two concrete uses, both of which need this verified file as input:

1. **`agent_tools` examples (batch 04).** The category needs realistic tool *schemas*
   and realistic tool-selection decisions. The catalog gives 59 real names,
   descriptions, languages and licences to build records like: "here are three tools
   with these schemas, the user needs X — which do you call, with what arguments, and
   what do you do if it fails?" Those records teach tool mechanics; the tool names are
   the scenery, and they are real scenery.
2. **`research` examples (batch 04).** Tool-based research has a specific failure mode:
   trusting a scraper's output as if it were the source. The catalog's structure
   (repo → API → page → claim) is exactly the chain the dataset must teach people to
   walk carefully, including "the API says this repo exists" being a different fact from
   "this repo does what its description claims".

## 4. Rules for any record that mentions a tool

1. A tool may only be named if it appears in `config/tool_catalog.json` with
   `status: verified`.
2. Only these fields may be asserted: name, description (paraphrased as "the repository
   describes itself as…"), primary language, licence, archived flag.
3. No claims about quality, speed, accuracy, security posture or adoption.
4. No implication that KarzoCode AI ships, endorses or partners with it.
5. Where a record's point is stale data, the archived flags are the honest example.
6. Vendor names of other AI assistants must not appear in identity or personality
   records. Tool repositories whose *names* contain such a vendor name are a special
   case: use them only in `agent_tools`, and prefer generic phrasing in the answer.

## 5. Reproducing

```bash
python3 scripts/fetch_tool_catalog.py            # refresh all 60 (~30 s, needs gh auth)
python3 scripts/fetch_tool_catalog.py --only design
python3 scripts/fetch_tool_catalog.py --no-network   # re-emit from the cached file
```
