# Survival Report #15 — 2026-12-21

Counts of surviving lines from AI-tagged commits in 58 open-source repositories, measured with causari 0.5.0, method v6. Counts, not grades: no rank, no verdict; rows are alphabetical.

Page: https://causari.dev/reports/survival/2026/15/  
Data: https://causari.dev/reports/survival/2026/15/report.json  
Feed: https://causari.dev/reports/survival/feed.xml  
Licence: CC-BY-4.0  
DOI: https://doi.org/10.5281/zenodo.25877624  

## Aggregate

23,271,014 of 45,911,595 lines introduced by 96,069 AI-tagged commits in 58 open-source repositories are still at HEAD (50.7 %). 95 % interval over the sampled repositories: 39.0 % to 67.3 %.

- Repositories aggregated: 58
- Commits in those repositories (no merges): 921,057
- AI-tagged (VERIFIED) commits: 96,069
- Lines introduced by them: 45,911,595
- Still attributed to them at HEAD: 23,271,014
- Line-weighted ratio: 50.7 %
- 95 % bootstrap interval over the sampled repositories: 39.0 % to 67.3 %
- Median of per-repository capped ratios: 73.7 %
- 95 % bootstrap interval on that median: 68.8 % to 76.2 %

95 % percentile interval from 2000 bootstrap resamples of the 58 aggregated repositories (with replacement, seed 15). It describes the sampled repositories, not all AI-assisted code, and not the repositories not in this sample.


## Baseline: the same repositories' untagged lines, in the matched age windows

gap = AI-tagged line-weighted survival minus untagged survival re-weighted to the age mix of the AI-tagged lines of the same repository, over age windows where both cohorts hold at least 5 commits, computed inside each repository; untagged = commits with no machine-readable AI signal (human-written, inline-completed and untagged-agent code alike); age = commit date to HEAD date. A negative gap means AI-tagged lines survive less than untagged lines in the matched age windows of the same repository.

- Repositories with an age-matched gap: 57 of 58 with a baseline
- Median gap across them: +3.7 pts
- 95 % bootstrap interval on that median: -0.2 pts to +5.8 pts
- Gaps below zero: 22 · above zero: 35
- Cleared or rewritten (more than 50% of the repository's commits predate the oldest line still at HEAD): OpenHands/OpenHands. Nothing from before that date survives in them, tagged or not; their rows measure the rewrite as much as the code.

Age windows, counts summed across the repositories with a baseline, one row per age window; one large repository can dominate a window, so no gap is computed from these rows: the gap is computed inside each repository and only its median crosses repositories.

| Line age | AI-tagged commits | AI-tagged lines | Still at HEAD | AI-tagged | Untagged commits | Untagged lines | Still at HEAD | Untagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–30 d | 7,918 | 4,373,360 | 3,228,666 | 73.8 % | 29,222 | 60,090,450 | 56,008,749 | 93.2 % |
| 30–90 d | 29,216 | 14,095,110 | 9,504,343 | 67.4 % | 47,023 | 51,913,317 | 42,998,951 | 82.8 % |
| 90–180 d | 20,915 | 11,418,592 | 3,974,521 | 34.8 % | 59,326 | 66,644,231 | 46,515,171 | 69.8 % |
| 180–365 d | 22,256 | 13,135,240 | 5,021,695 | 38.2 % | 95,553 | 28,527,911 | 12,719,308 | 44.6 % |
| 365–730 d | 12,562 | 2,796,079 | 1,508,820 | 54.0 % | 142,428 | 23,165,678 | 10,506,556 | 45.4 % |
| 730+ d | 3,202 | 93,214 | 32,969 | 35.4 % | 451,189 | 73,510,398 | 18,472,258 | 25.1 % |

## Repositories (alphabetical)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Line-weighted | Capped | Median per commit | Largest commit | Untagged, matched windows | Gap | Reproduce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aider-AI/aider | 12,461 | 11,156 | 374,687 | 234,788 | 62.7 % | 41.6 % | 32.4 % | 27 % | 52.7 % | +10.0 pts | `re audit Aider-AI/aider --json` |
| airbytehq/airbyte | 57,499 | 3,556 | 1,363,625 | 599,654 | 44.0 % | 75.2 % | 84.6 % | 36 % | 30.6 % | +13.4 pts | `re audit airbytehq/airbyte --json` |
| anthropics/anthropic-sdk-python | 2,085 | 81 | 23,682 | 19,656 | 83.0 % | 75.1 % | 80.0 % | 59 % | 86.1 % | -3.0 pts | `re audit anthropics/anthropic-sdk-python --json` |
| anthropics/anthropic-sdk-typescript | 2,017 | 97 | 33,286 | 28,602 | 85.9 % | 81.6 % | 89.7 % | 47 % | 81.7 % | +5.2 pts | `re audit anthropics/anthropic-sdk-typescript --json` |
| anthropics/claude-code | 1,171 | 85 | 32,168 | 1,818 | 5.7 % | 20.2 % | 2.7 % | 68 % | 57.0 % | -51.4 pts | `re audit anthropics/claude-code --json` |
| apache/fluss | 2,636 | 111 | 62,264 | 52,135 | 83.7 % | 83.2 % | 87.0 % | 9 % | 81.8 % | +1.9 pts | `re audit apache/fluss --json` |
| apache/spark | 50,181 | 19 | 1,379 | 1,148 | 83.2 % | 83.2 % | 94.1 % | 19 % | 78.7 % | +10.7 pts | `re audit apache/spark --json` |
| apache/texera | 7,736 | 668 | 268,222 | 201,111 | 75.0 % | 77.2 % | 83.4 % | 6 % | 73.5 % | +1.5 pts | `re audit apache/texera --json` |
| BerriAI/litellm | 50,153 | 8,579 | 3,541,200 | 2,365,204 | 66.8 % | 70.6 % | 71.2 % | 2 % | 67.7 % | -0.9 pts | `re audit BerriAI/litellm --json` |
| browser-use/browser-use | 7,693 | 869 | 63,471 | 36,483 | 57.5 % | 58.1 % | 75.0 % | 6 % | 9.1 % | +48.4 pts | `re audit browser-use/browser-use --json` |
| cfug/flutter.cn | 10,798 | 170 | 73,788 | 57,908 | 78.5 % | 74.0 % | 85.7 % | 44 % | 61.6 % | +16.5 pts | `re audit cfug/flutter.cn --json` |
| cline/cline | 7,723 | 169 | 128,647 | 91,960 | 71.5 % | 71.3 % | 73.6 % | 11 % | 57.0 % | +13.9 pts | `re audit cline/cline --json` |
| cloudflare/workers-sdk | 9,246 | 265 | 114,901 | 88,780 | 77.3 % | 76.5 % | 72.7 % | 6 % | 71.9 % | +5.4 pts | `re audit cloudflare/workers-sdk --json` |
| continuedev/continue | 16,266 | 228 | 27,756 | 17,961 | 64.7 % | 63.4 % | 66.8 % | 11 % | 57.7 % | +7.0 pts | `re audit continuedev/continue --json` |
| cozystack/cozystack | 6,727 | 3,946 | 918,473 | 695,081 | 75.7 % | 77.5 % | 83.7 % | 4 % | 82.1 % | -6.4 pts | `re audit cozystack/cozystack --json` |
| crewAIInc/crewAI | 3,352 | 401 | 3,446,167 | 241,458 | 7.0 % | 83.7 % | 90.8 % | 94 % | 77.8 % | -70.8 pts | `re audit crewAIInc/crewAI --json` |
| croviatrust/causari | 324 | 17 | 6,412 | 4,948 | 77.2 % | 77.2 % | 93.2 % | 24 % | 99.5 % | -22.0 pts | `re audit croviatrust/causari --json` |
| danny-avila/LibreChat | 8,530 | 103 | 88,335 | 79,761 | 90.3 % | 87.5 % | 83.5 % | 23 % | 83.5 % | +6.8 pts | `re audit danny-avila/LibreChat --json` |
| fastrepl/anarlog | 10,806 | 1,564 | 870,861 | 233,701 | 26.8 % | 20.5 % | 0.0 % | 14 % | 28.8 % | -1.9 pts | `re audit fastrepl/anarlog --json` |
| flutter/flutter | 91,025 | 172 | 89,378 | 18,651 | 20.9 % | 58.8 % | 79.9 % | 37 % | 38.7 % | -17.8 pts | `re audit flutter/flutter --json` |
| flutter/website | 8,759 | 163 | 52,813 | 44,285 | 83.9 % | 79.0 % | 87.5 % | 62 % | 63.2 % | +20.6 pts | `re audit flutter/website --json` |
| ghostty-org/ghostty | 14,378 | 135 | 12,454 | 8,591 | 69.0 % | 68.4 % | 74.7 % | 17 % | 64.3 % | +4.7 pts | `re audit ghostty-org/ghostty --json` |
| github/gh-aw-mcpg | 6,722 | 6,045 | 545,972 | 298,458 | 54.7 % | 61.1 % | 68.4 % | 3 % | 42.4 % | +12.2 pts | `re audit github/gh-aw-mcpg --json` |
| google-gemini/gemini-cli | 6,683 | 354 | 76,440 | 50,046 | 65.5 % | 64.1 % | 64.5 % | 4 % | 71.1 % | -5.6 pts | `re audit google-gemini/gemini-cli --json` |
| google/sam | 2,383 | 42 | 265 | 98 | 37.0 % | 43.4 % | 0.0 % | 66 % | 32.0 % | +4.8 pts | `re audit google/sam --json` |
| GoogleCloudPlatform/scion | 10,077 | 88 | 25,255 | 20,351 | 80.6 % | 72.5 % | 69.2 % | 34 % | 81.9 % | -1.5 pts | `re audit GoogleCloudPlatform/scion --json` |
| jdubois/boot-ui | 2,614 | 2,066 | 1,486,668 | 1,094,465 | 73.6 % | 79.1 % | 82.1 % | 8 % | 77.2 % | -3.6 pts | `re audit jdubois/boot-ui --json` |
| langchain-ai/langchain | 17,327 | 43 | 7,289 | 5,359 | 73.5 % | 69.3 % | 84.8 % | 24 % | 55.1 % | +14.9 pts | `re audit langchain-ai/langchain --json` |
| langgenius/dify | 16,482 | 773 | 1,398,953 | 872,486 | 62.4 % | 47.5 % | 49.1 % | 23 % | 52.0 % | +10.4 pts | `re audit langgenius/dify --json` |
| lidge-ai/cli-jaw | 5,764 | 1,361 | 445,819 | 195,578 | 43.9 % | 74.5 % | 66.7 % | 47 % | 64.5 % | -20.7 pts | `re audit lidge-ai/cli-jaw --json` |
| lidge-ai/ima2-gen | 2,952 | 455 | 127,661 | 46,438 | 36.4 % | 52.5 % | 59.0 % | 19 % | 73.1 % | -36.7 pts | `re audit lidge-ai/ima2-gen --json` |
| lobehub/lobe-chat | 17,687 | 3,987 | 5,047,270 | 2,402,190 | 47.6 % | 67.0 % | 80.0 % | 7 % | 54.7 % | -7.1 pts | `re audit lobehub/lobe-chat --json` |
| managarm/managarm | 7,684 | 1,694 | 103,196 | 80,358 | 77.9 % | 77.7 % | 88.6 % | 3 % | 76.9 % | +1.0 pts | `re audit managarm/managarm --json` |
| mem0ai/mem0 | 2,664 | 97 | 37,133 | 23,885 | 64.3 % | 64.5 % | 82.8 % | 9 % | 69.6 % | -5.2 pts | `re audit mem0ai/mem0 --json` |
| microsoft/BCApps | 5,169 | 1,218 | 764,548 | 646,399 | 84.5 % | 80.1 % | 84.9 % | 14 % | 81.8 % | +2.7 pts | `re audit microsoft/BCApps --json` |
| microsoft/vscode | 155,745 | 12,855 | 4,682,544 | 3,347,758 | 71.5 % | 73.3 % | 78.4 % | 19 % | 65.2 % | +6.3 pts | `re audit microsoft/vscode --json` |
| microsoft/vscode-copilot-chat | 3,713 | 336 | 995,871 | 938,654 | 94.3 % | 69.0 % | 76.3 % | 88 % | 55.7 % | +38.6 pts | `re audit microsoft/vscode-copilot-chat --json` |
| NovaSky-AI/SkyRL | 1,546 | 571 | 215,441 | 173,498 | 80.5 % | 79.7 % | 84.7 % | 3 % | 60.0 % | +19.1 pts | `re audit NovaSky-AI/SkyRL --json` |
| NVIDIA-NeMo/Switchyard | 900 | 33 | 17,628 | 12,022 | 68.2 % | 68.8 % | 78.2 % | 18 % | 54.5 % | +13.7 pts | `re audit NVIDIA-NeMo/Switchyard --json` |
| openai/codex | 15,571 | 364 | 183,908 | 103,936 | 56.5 % | 55.7 % | 51.9 % | 6 % | 50.4 % | +5.8 pts | `re audit openai/codex --json` |
| openai/openai-agents-python | 2,831 | 7 | 99,709 | 90,201 | 90.5 % | 88.6 % | 83.2 % | 94 % | no shared window | — | `re audit openai/openai-agents-python --json` |
| OpenHands/extensions | 502 | 385 | 210,741 | 179,900 | 85.4 % | 77.5 % | 80.4 % | 36 % | 81.1 % | +4.3 pts | `re audit OpenHands/extensions --json` |
| OpenHands/OpenHands · rewritten | 9,593 | 3,194 | 1,221,581 | 473,602 | 38.8 % | 36.6 % | 0.0 % | 11 % | 35.1 % | +3.7 pts | `re audit OpenHands/OpenHands --json` |
| OpenHands/software-agent-sdk | 3,391 | 2,197 | 732,660 | 576,757 | 78.7 % | 75.7 % | 78.2 % | 8 % | 77.1 % | +1.6 pts | `re audit OpenHands/software-agent-sdk --json` |
| PrefectHQ/prefect | 19,126 | 2,070 | 527,974 | 425,301 | 80.6 % | 79.4 % | 88.9 % | 3 % | 77.7 % | +2.9 pts | `re audit PrefectHQ/prefect --json` |
| pydantic/pydantic-ai | 7,765 | 589 | 929,329 | 713,769 | 76.8 % | 79.4 % | 80.7 % | 47 % | 80.2 % | -3.4 pts | `re audit pydantic/pydantic-ai --json` |
| QwenLM/qwen-code | 14,497 | 625 | 738,063 | 587,309 | 79.6 % | 74.5 % | 52.4 % | 19 % | 67.3 % | +12.2 pts | `re audit QwenLM/qwen-code --json` |
| ray-project/ray | 32,958 | 1,465 | 1,095,273 | 714,606 | 65.2 % | 76.2 % | 89.3 % | 13 % | 68.2 % | -2.9 pts | `re audit ray-project/ray --json` |
| RooCodeInc/Roo-Code | 6,210 | 43 | 88,016 | 39,395 | 44.8 % | 57.0 % | 62.6 % | 67 % | 45.3 % | -0.6 pts | `re audit RooCodeInc/Roo-Code --json` |
| run-llama/llama_index | 8,044 | 40 | 9,714 | 8,944 | 92.1 % | 87.9 % | 98.1 % | 64 % | 86.5 % | -0.2 pts | `re audit run-llama/llama_index --json` |
| secdev/scapy | 5,841 | 100 | 12,806 | 12,180 | 95.1 % | 93.3 % | 98.8 % | 19 % | 90.9 % | +4.4 pts | `re audit secdev/scapy --json` |
| smithersai/smithers | 27,705 | 18,694 | 11,345,446 | 3,209,923 | 28.3 % | 36.8 % | 0.7 % | 30 % | 22.3 % | +6.0 pts | `re audit smithersai/smithers --json` |
| sst/opencode | 31,507 | 61 | 27,094 | 1,861 | 6.9 % | 6.6 % | 0.0 % | 41 % | 15.2 % | -8.9 pts | `re audit sst/opencode --json` |
| TracecatHQ/tracecat | 6,725 | 927 | 919,012 | 666,178 | 72.5 % | 71.3 % | 72.7 % | 3 % | 74.6 % | -2.2 pts | `re audit TracecatHQ/tracecat --json` |
| vercel/next.js | 37,309 | 315 | 90,100 | 71,361 | 79.2 % | 77.3 % | 81.6 % | 5 % | 60.2 % | +19.0 pts | `re audit vercel/next.js --json` |
| vllm-project/llm-compressor | 3,437 | 187 | 31,502 | 25,618 | 81.3 % | 76.2 % | 83.2 % | 17 % | 71.0 % | +10.3 pts | `re audit vllm-project/llm-compressor --json` |
| xing-shuyin/pi-web-ui | 2,199 | 55 | 9,875 | 6,739 | 68.2 % | 68.3 % | 73.4 % | 11 % | 54.5 % | +13.8 pts | `re audit xing-shuyin/pi-web-ui --json` |
| zed-industries/zed | 38,168 | 179 | 66,870 | 31,707 | 47.4 % | 52.0 % | 67.4 % | 12 % | 63.6 % | -16.2 pts | `re audit zed-industries/zed --json` |

## By agent, across aggregated repositories (alphabetical)

| Agent | Repositories | Commits | Introduced | Still at HEAD | Line-weighted |
|---|---:|---:|---:|---:|---:|
| ai | 2 | 90 | 6,819 | 6,259 | 91.8 % |
| aider | 4 | 11,167 | 375,563 | 234,814 | 62.5 % |
| claude-code | 53 | 32,283 | 21,852,883 | 9,869,991 | 45.2 % |
| copilot | 4 | 4,254 | 267,634 | 149,833 | 56.0 % |
| cursor | 39 | 1,373 | 4,467,533 | 675,628 | 15.1 % |
| devin | 17 | 13,209 | 5,091,144 | 3,115,429 | 61.2 % |
| gemini | 17 | 1,646 | 504,130 | 275,219 | 54.6 % |
| github-copilot | 40 | 19,004 | 8,920,779 | 6,366,821 | 71.4 % |
| jules | 8 | 38 | 3,534 | 2,015 | 57.0 % |
| llm | 1 | 2,130 | 490,820 | 369,554 | 75.3 % |
| openai-codex | 25 | 5,661 | 2,191,817 | 1,330,842 | 60.7 % |
| opencode | 2 | 6 | 3,249 | 2,893 | 89.0 % |
| openhands | 5 | 5,166 | 1,730,788 | 868,189 | 50.2 % |
| pi | 2 | 42 | 4,902 | 3,527 | 72.0 % |

## Measured but not aggregated (fewer than 5 AI-tagged commits)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Reproduce |
|---|---:|---:|---:|---:|---|
| openai/openai-python | 2,091 | 3 | 63 | 62 | `re audit openai/openai-python --json` |
| stackblitz/bolt.new | 101 | 0 | 0 | 0 | `re audit stackblitz/bolt.new --json` |

## Excluded from this report

- Shallow clones (history truncated; method v6 refuses them): none
- Audits that failed in this run: BerriAI/litellm, fern-api/fern, GoogleCloudPlatform/scion, llvm/llvm-project, OpenHands/OpenHands, richlander/dotnet-inspect, youknowone/pyre
- Outputs without a coverage block (method v1): youknowone/pyre
- Opted out by their maintainers (https://github.com/croviatrust/causari/blob/main/.github/survival-optout.txt): 0

## Where this measurement connected

The witness recorded, in 20 of 19 uploaded shard logs, 1 destination(s) over 128 connection(s): 1 allowed, 0 blocked, 0 failed, under an allowlist of 1 rule(s) in enforce mode. Every destination the witness saw is one the policy allows.

| Destination | Outcome | Connections | Bytes out | Bytes in |
|---|---|---:|---:|---:|
| github.com:443 | allowed | 128 | 468,842 | 34,792,242,142 |

Signed run sheet: https://causari.dev/reports/survival/2026/15/reach.sheet.json (profile crovia.pnx.v1, witness `urn:causari:survival-report:witness`, capture `proxy-connect`, disclosure `clear`).  
Policy: https://causari.dev/reports/survival/2026/15/egress-policy.json (source https://github.com/croviatrust/causari/blob/main/.github/egress-policy.json), bound in the sheet as `sha256:7a501cbe66356070f9c6c6a5372a8dd425be059bb2315a71bffcccff64692e21`.  
Verify: `tacet-pnx verify reach.sheet.json --policy egress-policy.json` or `re pnx verify reach.sheet.json --policy egress-policy.json`, or paste the sheet and the policy at https://croviatrust.com/registry/seal/verify/.  

Covered: the connection attempts in the shard logs that were uploaded and concatenated into this sheet. Not covered: any shard that uploaded no log; what the runner does outside the measurement step (checking out this repository, installing the tool, uploading the shard); and any connection that did not go through the witness. The record says where the measurement connected through the witness and how many bytes crossed, nothing about their content.

## Method

Method v6, causari 0.5.0. Detection from commit metadata only; survival from `git blame -w -M -C` at HEAD. Per-commit cap: a commit weighs at most the 95th percentile of per-commit introduced line counts in its repository, and never more than 10,000 lines. Sample floor: 5 VERIFIED commits. VERIFIED only; PROBABLE is listed but never summed. Full clones only. Baseline (method v3): the untagged lines of the same repository, by age; the gap is defined in the Baseline section. Details, limits and how to contest a number: https://causari.dev/method.

## What this report is, and is not

This report counts lines. For each repository it states how many lines were introduced by commits that carry machine-readable AI authorship metadata (trailers such as Co-Authored-By naming an agent, bot author identities, aider markers, and, from method v4, git-ai notes that name a non-empty tool; method v3 counted any git-ai note), and how many of those lines git blame still attributes to those commits at HEAD, under the method version stated on the page (blame with -w -M -C, a per-commit weight cap, a sample floor, full clones only; from method v3 the untagged lines of the same repository, in the matched age windows, stand next to the AI-tagged ones). Every row is reproducible with one command.

It is not a quality judgement, a productivity measure, total AI usage, proof of authorship, a security finding, a correctness finding, or a causal effect of AI. Deleted lines include removed features and rewritten prototypes; surviving lines include dead code. It is not a sample of all AI-assisted code: inline completions leave no trace in git, untagged agent commits are invisible, and the repositories were selected, not drawn at random: 30 hand-picked and 34 found by GitHub commit search as public repositories with at least 5 commits carrying the same AI authorship metadata and at least 100 stars, most-starred first (discovered 2026-09-27); the selection rule and the counts behind it are public. The latest discovery run did not finish, and this list was not replaced. The intervals describe the sampled repositories only.

Prior measurement work asks related questions with different instruments. GitClear publishes churn reports built from code-change patterns across the repositories it analyses; arXiv 2601.16809 ("Will It Survive?") follows the modification of agent-authored code in 201 projects with its own detector and finds that such code is modified less often than human-written code. This report does not reproduce either method and does not adjudicate between them: it publishes counts from git metadata alone, with the method version, the tool version and the exact bytes behind every number, so that the three can be read side by side.

## Cite

Crovia Trust. Survival Report #15 (2026-12-21). https://causari.dev/reports/survival/2026/15/ DOI 10.5281/zenodo.25877624
