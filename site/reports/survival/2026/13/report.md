# Survival Report #13 — 2026-12-07

Counts of surviving lines from AI-tagged commits in 58 open-source repositories, measured with causari 0.5.0, method v6. Counts, not grades: no rank, no verdict; rows are alphabetical.

Page: https://causari.dev/reports/survival/2026/13/  
Data: https://causari.dev/reports/survival/2026/13/report.json  
Feed: https://causari.dev/reports/survival/feed.xml  
Licence: CC-BY-4.0  
DOI: https://doi.org/10.5281/zenodo.24957310  

## Aggregate

22,026,145 of 43,754,242 lines introduced by 92,411 AI-tagged commits in 58 open-source repositories are still at HEAD (50.3 %). 95 % interval over the sampled repositories: 38.8 % to 67.9 %.

- Repositories aggregated: 58
- Commits in those repositories (no merges): 898,614
- AI-tagged (VERIFIED) commits: 92,411
- Lines introduced by them: 43,754,242
- Still attributed to them at HEAD: 22,026,145
- Line-weighted ratio: 50.3 %
- 95 % bootstrap interval over the sampled repositories: 38.8 % to 67.9 %
- Median of per-repository capped ratios: 73.7 %
- 95 % bootstrap interval on that median: 69.2 % to 76.8 %

95 % percentile interval from 2000 bootstrap resamples of the 58 aggregated repositories (with replacement, seed 13). It describes the sampled repositories, not all AI-assisted code, and not the repositories not in this sample.


## Baseline: the same repositories' untagged lines, in the matched age windows

gap = AI-tagged line-weighted survival minus untagged survival re-weighted to the age mix of the AI-tagged lines of the same repository, over age windows where both cohorts hold at least 5 commits, computed inside each repository; untagged = commits with no machine-readable AI signal (human-written, inline-completed and untagged-agent code alike); age = commit date to HEAD date. A negative gap means AI-tagged lines survive less than untagged lines in the matched age windows of the same repository.

- Repositories with an age-matched gap: 57 of 58 with a baseline
- Median gap across them: +3.8 pts
- 95 % bootstrap interval on that median: +1.0 pts to +6.0 pts
- Gaps below zero: 20 · above zero: 37
- Cleared or rewritten (more than 50% of the repository's commits predate the oldest line still at HEAD): OpenHands/OpenHands. Nothing from before that date survives in them, tagged or not; their rows measure the rewrite as much as the code.

Age windows, counts summed across the repositories with a baseline, one row per age window; one large repository can dominate a window, so no gap is computed from these rows: the gap is computed inside each repository and only its median crosses repositories.

| Line age | AI-tagged commits | AI-tagged lines | Still at HEAD | AI-tagged | Untagged commits | Untagged lines | Still at HEAD | Untagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–30 d | 11,061 | 4,560,423 | 3,622,976 | 79.4 % | 22,593 | 55,932,971 | 53,001,003 | 94.8 % |
| 30–90 d | 28,405 | 13,629,733 | 8,828,478 | 64.8 % | 44,860 | 35,425,525 | 26,990,096 | 76.2 % |
| 90–180 d | 17,291 | 13,704,108 | 3,459,641 | 25.2 % | 55,432 | 63,966,402 | 45,283,955 | 70.8 % |
| 180–365 d | 20,527 | 9,179,113 | 4,688,980 | 51.1 % | 95,736 | 27,499,785 | 12,186,928 | 44.3 % |
| 365–730 d | 11,962 | 2,591,846 | 1,393,099 | 53.7 % | 140,445 | 22,981,433 | 10,560,085 | 46.0 % |
| 730+ d | 3,165 | 89,019 | 32,971 | 37.0 % | 446,917 | 72,498,070 | 18,219,543 | 25.1 % |

## Repositories (alphabetical)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Line-weighted | Capped | Median per commit | Largest commit | Untagged, matched windows | Gap | Reproduce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aider-AI/aider | 12,461 | 11,156 | 374,687 | 234,788 | 62.7 % | 41.6 % | 32.4 % | 27 % | 52.7 % | +10.0 pts | `re audit Aider-AI/aider --json` |
| airbytehq/airbyte | 57,233 | 3,375 | 1,330,599 | 570,213 | 42.9 % | 74.1 % | 83.7 % | 37 % | 30.5 % | +12.3 pts | `re audit airbytehq/airbyte --json` |
| anthropics/anthropic-sdk-python | 1,880 | 80 | 23,487 | 19,701 | 83.9 % | 76.8 % | 81.5 % | 59 % | 88.2 % | -4.2 pts | `re audit anthropics/anthropic-sdk-python --json` |
| anthropics/anthropic-sdk-typescript | 1,813 | 95 | 32,644 | 28,300 | 86.7 % | 82.7 % | 92.6 % | 47 % | 86.0 % | +1.6 pts | `re audit anthropics/anthropic-sdk-typescript --json` |
| anthropics/claude-code | 1,091 | 85 | 32,168 | 1,818 | 5.7 % | 20.2 % | 2.7 % | 68 % | 55.8 % | -50.2 pts | `re audit anthropics/claude-code --json` |
| apache/fluss | 2,574 | 100 | 47,141 | 39,731 | 84.3 % | 83.2 % | 87.6 % | 7 % | 81.7 % | +2.6 pts | `re audit apache/fluss --json` |
| apache/spark | 49,898 | 19 | 1,379 | 1,148 | 83.2 % | 83.2 % | 94.1 % | 19 % | 77.8 % | +10.3 pts | `re audit apache/spark --json` |
| apache/texera | 7,678 | 650 | 264,757 | 200,293 | 75.7 % | 77.8 % | 84.1 % | 7 % | 74.5 % | +1.2 pts | `re audit apache/texera --json` |
| BerriAI/litellm | 49,004 | 7,800 | 3,287,272 | 2,166,552 | 65.9 % | 69.8 % | 69.3 % | 2 % | 64.2 % | +1.7 pts | `re audit BerriAI/litellm --json` |
| browser-use/browser-use | 7,675 | 863 | 63,086 | 36,311 | 57.6 % | 58.2 % | 75.0 % | 6 % | 36.0 % | +21.5 pts | `re audit browser-use/browser-use --json` |
| cfug/flutter.cn | 10,798 | 170 | 73,788 | 57,908 | 78.5 % | 74.0 % | 85.7 % | 44 % | 61.6 % | +16.5 pts | `re audit cfug/flutter.cn --json` |
| cline/cline | 7,702 | 166 | 122,889 | 87,104 | 70.9 % | 70.5 % | 72.9 % | 11 % | 56.2 % | +14.6 pts | `re audit cline/cline --json` |
| cloudflare/workers-sdk | 9,108 | 244 | 104,584 | 81,793 | 78.2 % | 77.4 % | 72.9 % | 7 % | 70.5 % | +7.7 pts | `re audit cloudflare/workers-sdk --json` |
| continuedev/continue | 16,266 | 228 | 27,756 | 17,961 | 64.7 % | 63.4 % | 66.8 % | 11 % | 57.7 % | +7.0 pts | `re audit continuedev/continue --json` |
| cozystack/cozystack | 6,566 | 3,788 | 865,908 | 669,755 | 77.3 % | 78.6 % | 84.4 % | 4 % | 78.0 % | -0.7 pts | `re audit cozystack/cozystack --json` |
| crewAIInc/crewAI | 3,241 | 361 | 3,429,190 | 225,923 | 6.6 % | 83.0 % | 90.9 % | 94 % | 75.7 % | -69.2 pts | `re audit crewAIInc/crewAI --json` |
| croviatrust/causari | 319 | 17 | 6,412 | 4,948 | 77.2 % | 77.2 % | 93.2 % | 24 % | 99.1 % | -21.5 pts | `re audit croviatrust/causari --json` |
| danny-avila/LibreChat | 7,630 | 94 | 84,957 | 77,870 | 91.7 % | 88.6 % | 86.1 % | 24 % | 84.8 % | +6.9 pts | `re audit danny-avila/LibreChat --json` |
| fastrepl/anarlog | 10,213 | 1,555 | 862,734 | 241,861 | 28.0 % | 22.2 % | 0.0 % | 14 % | 23.6 % | +4.5 pts | `re audit fastrepl/anarlog --json` |
| flutter/flutter | 90,557 | 167 | 87,435 | 18,074 | 20.7 % | 61.7 % | 81.5 % | 38 % | 40.0 % | -19.4 pts | `re audit flutter/flutter --json` |
| flutter/website | 8,699 | 160 | 51,640 | 43,331 | 83.9 % | 78.3 % | 87.4 % | 63 % | 63.8 % | +19.8 pts | `re audit flutter/website --json` |
| ghostty-org/ghostty | 14,288 | 132 | 12,212 | 8,455 | 69.2 % | 68.7 % | 77.3 % | 17 % | 63.5 % | +5.8 pts | `re audit ghostty-org/ghostty --json` |
| github/gh-aw-mcpg | 6,527 | 5,908 | 516,396 | 282,585 | 54.7 % | 61.4 % | 68.7 % | 2 % | 38.4 % | +16.3 pts | `re audit github/gh-aw-mcpg --json` |
| google-gemini/gemini-cli | 6,651 | 354 | 76,440 | 49,952 | 65.3 % | 64.0 % | 64.5 % | 4 % | 72.5 % | -7.4 pts | `re audit google-gemini/gemini-cli --json` |
| google/sam | 2,259 | 41 | 264 | 98 | 37.1 % | 43.9 % | 0.0 % | 66 % | 31.1 % | +6.0 pts | `re audit google/sam --json` |
| GoogleCloudPlatform/scion | 9,259 | 88 | 25,255 | 20,551 | 81.4 % | 73.4 % | 75.6 % | 34 % | 81.7 % | -0.4 pts | `re audit GoogleCloudPlatform/scion --json` |
| jdubois/boot-ui | 2,500 | 1,976 | 1,361,380 | 1,028,199 | 75.5 % | 80.9 % | 83.3 % | 9 % | 76.1 % | -0.6 pts | `re audit jdubois/boot-ui --json` |
| langchain-ai/langchain | 17,241 | 43 | 7,289 | 5,365 | 73.6 % | 69.4 % | 85.7 % | 24 % | 54.9 % | +15.2 pts | `re audit langchain-ai/langchain --json` |
| langgenius/dify | 16,008 | 759 | 1,380,689 | 890,055 | 64.5 % | 47.2 % | 50.0 % | 24 % | 52.5 % | +11.9 pts | `re audit langgenius/dify --json` |
| lidge-ai/cli-jaw | 5,764 | 1,361 | 445,819 | 195,578 | 43.9 % | 74.5 % | 66.7 % | 47 % | 64.5 % | -20.7 pts | `re audit lidge-ai/cli-jaw --json` |
| lidge-ai/ima2-gen | 2,952 | 455 | 127,661 | 46,438 | 36.4 % | 52.5 % | 59.0 % | 19 % | 73.1 % | -36.7 pts | `re audit lidge-ai/ima2-gen --json` |
| lobehub/lobe-chat | 17,061 | 3,583 | 4,442,080 | 2,242,923 | 50.5 % | 66.6 % | 79.2 % | 2 % | 52.0 % | -1.5 pts | `re audit lobehub/lobe-chat --json` |
| managarm/managarm | 7,403 | 1,473 | 90,090 | 69,836 | 77.5 % | 77.1 % | 87.5 % | 3 % | 76.1 % | +1.4 pts | `re audit managarm/managarm --json` |
| mem0ai/mem0 | 2,661 | 95 | 37,062 | 23,841 | 64.3 % | 64.5 % | 82.7 % | 9 % | 65.3 % | -0.8 pts | `re audit mem0ai/mem0 --json` |
| microsoft/BCApps | 4,948 | 1,065 | 703,618 | 596,091 | 84.7 % | 80.3 % | 85.5 % | 15 % | 83.9 % | +0.8 pts | `re audit microsoft/BCApps --json` |
| microsoft/vscode | 154,941 | 12,099 | 4,470,343 | 3,183,317 | 71.2 % | 73.0 % | 77.7 % | 20 % | 63.9 % | +7.3 pts | `re audit microsoft/vscode --json` |
| microsoft/vscode-copilot-chat | 3,713 | 336 | 995,871 | 938,654 | 94.3 % | 69.0 % | 76.3 % | 88 % | 55.7 % | +38.6 pts | `re audit microsoft/vscode-copilot-chat --json` |
| NovaSky-AI/SkyRL | 1,530 | 562 | 211,944 | 171,437 | 80.9 % | 80.0 % | 85.7 % | 3 % | 62.8 % | +18.1 pts | `re audit NovaSky-AI/SkyRL --json` |
| NVIDIA-NeMo/Switchyard | 834 | 28 | 15,791 | 10,450 | 66.2 % | 66.8 % | 76.0 % | 20 % | 60.4 % | +5.8 pts | `re audit NVIDIA-NeMo/Switchyard --json` |
| openai/codex | 14,778 | 364 | 183,908 | 104,239 | 56.7 % | 55.9 % | 52.3 % | 6 % | 48.2 % | +8.5 pts | `re audit openai/codex --json` |
| openai/openai-agents-python | 2,630 | 6 | 97,483 | 88,488 | 90.8 % | 89.5 % | 86.6 % | 97 % | no shared window | — | `re audit openai/openai-agents-python --json` |
| OpenHands/extensions | 492 | 380 | 134,892 | 104,256 | 77.3 % | 76.9 % | 80.1 % | 8 % | 73.5 % | +3.8 pts | `re audit OpenHands/extensions --json` |
| OpenHands/OpenHands · rewritten | 9,367 | 3,101 | 1,162,084 | 435,730 | 37.5 % | 35.3 % | 0.0 % | 12 % | 33.1 % | +4.4 pts | `re audit OpenHands/OpenHands --json` |
| OpenHands/software-agent-sdk | 3,230 | 2,088 | 690,959 | 542,547 | 78.5 % | 75.0 % | 76.8 % | 8 % | 77.5 % | +1.0 pts | `re audit OpenHands/software-agent-sdk --json` |
| PrefectHQ/prefect | 19,029 | 2,004 | 519,589 | 419,913 | 80.8 % | 79.7 % | 88.9 % | 3 % | 79.0 % | +1.9 pts | `re audit PrefectHQ/prefect --json` |
| pydantic/pydantic-ai | 6,753 | 492 | 778,542 | 580,075 | 74.5 % | 77.7 % | 78.9 % | 56 % | 79.0 % | -4.5 pts | `re audit pydantic/pydantic-ai --json` |
| QwenLM/qwen-code | 12,711 | 619 | 731,391 | 592,075 | 81.0 % | 75.6 % | 55.6 % | 19 % | 71.7 % | +9.2 pts | `re audit QwenLM/qwen-code --json` |
| ray-project/ray | 32,775 | 1,363 | 1,011,091 | 664,958 | 65.8 % | 76.8 % | 89.9 % | 14 % | 71.7 % | -5.9 pts | `re audit ray-project/ray --json` |
| RooCodeInc/Roo-Code | 6,210 | 43 | 88,016 | 39,395 | 44.8 % | 57.0 % | 62.6 % | 67 % | 45.3 % | -0.6 pts | `re audit RooCodeInc/Roo-Code --json` |
| run-llama/llama_index | 8,031 | 37 | 9,709 | 8,939 | 92.1 % | 87.9 % | 95.4 % | 64 % | 82.4 % | +3.9 pts | `re audit run-llama/llama_index --json` |
| secdev/scapy | 5,824 | 96 | 12,737 | 12,097 | 95.0 % | 93.0 % | 99.4 % | 19 % | 93.9 % | -2.3 pts | `re audit secdev/scapy --json` |
| smithersai/smithers | 26,703 | 18,686 | 11,334,264 | 3,212,340 | 28.3 % | 36.9 % | 0.8 % | 30 % | 14.4 % | +13.9 pts | `re audit smithersai/smithers --json` |
| sst/opencode | 24,083 | 60 | 27,070 | 2,359 | 8.7 % | 10.6 % | 0.0 % | 41 % | 15.3 % | -8.9 pts | `re audit sst/opencode --json` |
| TracecatHQ/tracecat | 6,523 | 837 | 688,327 | 490,550 | 71.3 % | 69.9 % | 72.7 % | 4 % | 72.2 % | -0.9 pts | `re audit TracecatHQ/tracecat --json` |
| vercel/next.js | 37,034 | 308 | 87,659 | 69,597 | 79.4 % | 77.5 % | 82.6 % | 5 % | 64.4 % | +15.0 pts | `re audit vercel/next.js --json` |
| vllm-project/llm-compressor | 3,400 | 183 | 30,298 | 24,571 | 81.1 % | 75.6 % | 84.6 % | 17 % | 76.0 % | +5.1 pts | `re audit vllm-project/llm-compressor --json` |
| xing-shuyin/pi-web-ui | 2,026 | 39 | 5,039 | 3,746 | 74.3 % | 72.9 % | 74.4 % | 21 % | 41.9 % | +35.6 pts | `re audit xing-shuyin/pi-web-ui --json` |
| zed-industries/zed | 38,069 | 174 | 66,467 | 41,062 | 61.8 % | 67.6 % | 75.8 % | 12 % | 72.2 % | -10.4 pts | `re audit zed-industries/zed --json` |

## By agent, across aggregated repositories (alphabetical)

| Agent | Repositories | Commits | Introduced | Still at HEAD | Line-weighted |
|---|---:|---:|---:|---:|---:|
| ai | 2 | 86 | 6,750 | 6,200 | 91.9 % |
| aider | 4 | 11,167 | 375,563 | 234,814 | 62.5 % |
| claude-code | 53 | 31,123 | 20,745,941 | 9,359,823 | 45.1 % |
| copilot | 4 | 4,254 | 267,634 | 150,171 | 56.1 % |
| cursor | 39 | 1,359 | 4,456,180 | 671,833 | 15.1 % |
| devin | 17 | 12,168 | 4,622,978 | 2,759,709 | 59.7 % |
| gemini | 15 | 1,633 | 494,503 | 268,871 | 54.4 % |
| github-copilot | 39 | 17,875 | 8,495,093 | 6,077,586 | 71.5 % |
| jules | 8 | 38 | 3,534 | 2,017 | 57.1 % |
| llm | 1 | 1,972 | 438,255 | 343,972 | 78.5 % |
| openai-codex | 25 | 5,644 | 2,172,208 | 1,318,331 | 60.7 % |
| opencode | 2 | 6 | 3,249 | 2,879 | 88.6 % |
| openhands | 5 | 5,049 | 1,669,289 | 827,878 | 49.6 % |
| pi | 2 | 37 | 3,065 | 2,061 | 67.2 % |

## Measured but not aggregated (fewer than 5 AI-tagged commits)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Reproduce |
|---|---:|---:|---:|---:|---|
| openai/openai-python | 1,966 | 3 | 63 | 62 | `re audit openai/openai-python --json` |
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
| github.com:443 | allowed | 128 | 462,732 | 33,713,746,959 |

Signed run sheet: https://causari.dev/reports/survival/2026/13/reach.sheet.json (profile crovia.pnx.v1, witness `urn:causari:survival-report:witness`, capture `proxy-connect`, disclosure `clear`).  
Policy: https://causari.dev/reports/survival/2026/13/egress-policy.json (source https://github.com/croviatrust/causari/blob/main/.github/egress-policy.json), bound in the sheet as `sha256:7a501cbe66356070f9c6c6a5372a8dd425be059bb2315a71bffcccff64692e21`.  
Verify: `tacet-pnx verify reach.sheet.json --policy egress-policy.json` or `re pnx verify reach.sheet.json --policy egress-policy.json`, or paste the sheet and the policy at https://croviatrust.com/registry/seal/verify/.  

Covered: the connection attempts in the shard logs that were uploaded and concatenated into this sheet. Not covered: any shard that uploaded no log; what the runner does outside the measurement step (checking out this repository, installing the tool, uploading the shard); and any connection that did not go through the witness. The record says where the measurement connected through the witness and how many bytes crossed, nothing about their content.

## Method

Method v6, causari 0.5.0. Detection from commit metadata only; survival from `git blame -w -M -C` at HEAD. Per-commit cap: a commit weighs at most the 95th percentile of per-commit introduced line counts in its repository, and never more than 10,000 lines. Sample floor: 5 VERIFIED commits. VERIFIED only; PROBABLE is listed but never summed. Full clones only. Baseline (method v3): the untagged lines of the same repository, by age; the gap is defined in the Baseline section. Details, limits and how to contest a number: https://causari.dev/method.

## What this report is, and is not

This report counts lines. For each repository it states how many lines were introduced by commits that carry machine-readable AI authorship metadata (trailers such as Co-Authored-By naming an agent, bot author identities, aider markers, and, from method v4, git-ai notes that name a non-empty tool; method v3 counted any git-ai note), and how many of those lines git blame still attributes to those commits at HEAD, under the method version stated on the page (blame with -w -M -C, a per-commit weight cap, a sample floor, full clones only; from method v3 the untagged lines of the same repository, in the matched age windows, stand next to the AI-tagged ones). Every row is reproducible with one command.

It is not a quality judgement, a productivity measure, total AI usage, proof of authorship, a security finding, a correctness finding, or a causal effect of AI. Deleted lines include removed features and rewritten prototypes; surviving lines include dead code. It is not a sample of all AI-assisted code: inline completions leave no trace in git, untagged agent commits are invisible, and the repositories were selected, not drawn at random: 30 hand-picked and 34 found by GitHub commit search as public repositories with at least 5 commits carrying the same AI authorship metadata and at least 100 stars, most-starred first (discovered 2026-09-27); the selection rule and the counts behind it are public. The latest discovery run did not finish, and this list was not replaced. The intervals describe the sampled repositories only.

Prior measurement work asks related questions with different instruments. GitClear publishes churn reports built from code-change patterns across the repositories it analyses; arXiv 2601.16809 ("Will It Survive?") follows the modification of agent-authored code in 201 projects with its own detector and finds that such code is modified less often than human-written code. This report does not reproduce either method and does not adjudicate between them: it publishes counts from git metadata alone, with the method version, the tool version and the exact bytes behind every number, so that the three can be read side by side.

## Cite

Crovia Trust. Survival Report #13 (2026-12-07). https://causari.dev/reports/survival/2026/13/ DOI 10.5281/zenodo.24957310
