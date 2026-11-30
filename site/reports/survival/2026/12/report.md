# Survival Report #12 — 2026-11-30

Counts of surviving lines from AI-tagged commits in 59 open-source repositories, measured with causari 0.5.0, method v6. Counts, not grades: no rank, no verdict; rows are alphabetical.

Page: https://causari.dev/reports/survival/2026/12/  
Data: https://causari.dev/reports/survival/2026/12/report.json  
Feed: https://causari.dev/reports/survival/feed.xml  
Licence: CC-BY-4.0  
DOI: https://doi.org/10.5281/zenodo.24697227  

## Aggregate

23,615,856 of 46,155,663 lines introduced by 93,556 AI-tagged commits in 59 open-source repositories are still at HEAD (51.2 %). 95 % interval over the sampled repositories: 40.1 % to 67.4 %.

- Repositories aggregated: 59
- Commits in those repositories (no merges): 977,312
- AI-tagged (VERIFIED) commits: 93,556
- Lines introduced by them: 46,155,663
- Still attributed to them at HEAD: 23,615,856
- Line-weighted ratio: 51.2 %
- 95 % bootstrap interval over the sampled repositories: 40.1 % to 67.4 %
- Median of per-repository capped ratios: 74.1 %
- 95 % bootstrap interval on that median: 69.0 % to 76.9 %

95 % percentile interval from 2000 bootstrap resamples of the 59 aggregated repositories (with replacement, seed 12). It describes the sampled repositories, not all AI-assisted code, and not the repositories not in this sample.


## Baseline: the same repositories' untagged lines, in the matched age windows

gap = AI-tagged line-weighted survival minus untagged survival re-weighted to the age mix of the AI-tagged lines of the same repository, over age windows where both cohorts hold at least 5 commits, computed inside each repository; untagged = commits with no machine-readable AI signal (human-written, inline-completed and untagged-agent code alike); age = commit date to HEAD date. A negative gap means AI-tagged lines survive less than untagged lines in the matched age windows of the same repository.

- Repositories with an age-matched gap: 58 of 59 with a baseline
- Median gap across them: +2.3 pts
- 95 % bootstrap interval on that median: +0.6 pts to +5.4 pts
- Gaps below zero: 19 · above zero: 39
- Cleared or rewritten (more than 50% of the repository's commits predate the oldest line still at HEAD): OpenHands/OpenHands. Nothing from before that date survives in them, tagged or not; their rows measure the rewrite as much as the code.

Age windows, counts summed across the repositories with a baseline, one row per age window; one large repository can dominate a window, so no gap is computed from these rows: the gap is computed inside each repository and only its median crosses repositories.

| Line age | AI-tagged commits | AI-tagged lines | Still at HEAD | AI-tagged | Untagged commits | Untagged lines | Still at HEAD | Untagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–30 d | 12,576 | 5,369,224 | 4,359,190 | 81.2 % | 21,451 | 54,862,538 | 52,046,334 | 94.9 % |
| 30–90 d | 28,724 | 18,345,299 | 9,253,282 | 50.4 % | 45,154 | 26,712,482 | 18,292,221 | 68.5 % |
| 90–180 d | 17,647 | 11,142,542 | 4,095,296 | 36.8 % | 54,683 | 62,867,345 | 44,571,884 | 70.9 % |
| 180–365 d | 19,776 | 8,691,559 | 4,519,800 | 52.0 % | 99,288 | 28,209,669 | 12,396,058 | 43.9 % |
| 365–730 d | 11,681 | 2,518,856 | 1,355,316 | 53.8 % | 140,121 | 22,749,663 | 10,529,611 | 46.3 % |
| 730+ d | 3,152 | 88,183 | 32,972 | 37.4 % | 522,853 | 86,604,344 | 20,309,900 | 23.5 % |

## Repositories (alphabetical)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Line-weighted | Capped | Median per commit | Largest commit | Untagged, matched windows | Gap | Reproduce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aider-AI/aider | 12,461 | 11,156 | 374,687 | 234,788 | 62.7 % | 41.6 % | 32.4 % | 27 % | 52.7 % | +10.0 pts | `re audit Aider-AI/aider --json` |
| airbytehq/airbyte | 57,143 | 3,297 | 1,322,459 | 566,653 | 42.8 % | 74.3 % | 84.0 % | 38 % | 30.1 % | +12.7 pts | `re audit airbytehq/airbyte --json` |
| anthropics/anthropic-sdk-python | 1,833 | 78 | 23,078 | 20,819 | 90.2 % | 81.5 % | 85.9 % | 60 % | 88.1 % | +2.3 pts | `re audit anthropics/anthropic-sdk-python --json` |
| anthropics/anthropic-sdk-typescript | 1,767 | 94 | 32,598 | 29,112 | 89.3 % | 84.8 % | 96.1 % | 47 % | 88.1 % | +4.2 pts | `re audit anthropics/anthropic-sdk-typescript --json` |
| anthropics/claude-code | 1,044 | 85 | 32,168 | 1,820 | 5.7 % | 20.3 % | 2.7 % | 68 % | 58.2 % | -52.6 pts | `re audit anthropics/claude-code --json` |
| apache/fluss | 2,533 | 88 | 36,544 | 29,815 | 81.6 % | 80.9 % | 86.7 % | 8 % | 81.5 % | -0.0 pts | `re audit apache/fluss --json` |
| apache/spark | 49,781 | 19 | 1,379 | 1,148 | 83.2 % | 83.2 % | 94.1 % | 19 % | 77.9 % | +11.5 pts | `re audit apache/spark --json` |
| apache/texera | 7,609 | 633 | 254,506 | 192,753 | 75.7 % | 77.9 % | 85.2 % | 7 % | 75.2 % | +0.5 pts | `re audit apache/texera --json` |
| BerriAI/litellm | 48,413 | 7,469 | 3,200,448 | 2,100,825 | 65.6 % | 69.5 % | 68.7 % | 2 % | 61.6 % | +4.0 pts | `re audit BerriAI/litellm --json` |
| browser-use/browser-use | 7,648 | 836 | 62,179 | 35,755 | 57.5 % | 58.1 % | 75.0 % | 6 % | 54.8 % | +2.7 pts | `re audit browser-use/browser-use --json` |
| cfug/flutter.cn | 10,588 | 149 | 68,543 | 55,321 | 80.7 % | 73.0 % | 86.0 % | 48 % | 65.4 % | +15.3 pts | `re audit cfug/flutter.cn --json` |
| cline/cline | 7,701 | 166 | 122,889 | 87,104 | 70.9 % | 70.5 % | 72.9 % | 11 % | 55.3 % | +14.6 pts | `re audit cline/cline --json` |
| cloudflare/workers-sdk | 9,048 | 239 | 103,633 | 80,955 | 78.1 % | 77.3 % | 72.6 % | 7 % | 70.1 % | +8.0 pts | `re audit cloudflare/workers-sdk --json` |
| continuedev/continue | 16,266 | 228 | 27,756 | 17,961 | 64.7 % | 63.4 % | 66.8 % | 11 % | 57.7 % | +7.0 pts | `re audit continuedev/continue --json` |
| cozystack/cozystack | 6,488 | 3,711 | 831,277 | 640,757 | 77.1 % | 78.2 % | 84.4 % | 4 % | 81.1 % | -4.0 pts | `re audit cozystack/cozystack --json` |
| crewAIInc/crewAI | 3,212 | 353 | 3,425,429 | 222,266 | 6.5 % | 82.6 % | 90.9 % | 94 % | 74.3 % | -67.8 pts | `re audit crewAIInc/crewAI --json` |
| croviatrust/causari | 317 | 17 | 6,412 | 4,948 | 77.2 % | 77.2 % | 93.2 % | 24 % | 76.7 % | +0.9 pts | `re audit croviatrust/causari --json` |
| danny-avila/LibreChat | 6,937 | 94 | 84,957 | 78,264 | 92.1 % | 88.8 % | 85.9 % | 24 % | 84.8 % | +7.3 pts | `re audit danny-avila/LibreChat --json` |
| fastrepl/anarlog | 10,090 | 1,552 | 862,226 | 241,535 | 28.0 % | 22.2 % | 0.0 % | 14 % | 23.5 % | +4.5 pts | `re audit fastrepl/anarlog --json` |
| flutter/flutter | 90,361 | 167 | 87,435 | 18,414 | 21.1 % | 63.4 % | 82.8 % | 38 % | 40.4 % | -19.3 pts | `re audit flutter/flutter --json` |
| flutter/website | 8,682 | 160 | 51,640 | 44,059 | 85.3 % | 78.7 % | 87.5 % | 63 % | 85.7 % | -0.6 pts | `re audit flutter/website --json` |
| ghostty-org/ghostty | 14,212 | 110 | 7,993 | 6,119 | 76.6 % | 73.3 % | 83.8 % | 27 % | 47.2 % | +23.2 pts | `re audit ghostty-org/ghostty --json` |
| github/gh-aw-mcpg | 6,393 | 5,811 | 502,781 | 273,408 | 54.4 % | 61.5 % | 68.8 % | 3 % | 34.2 % | +20.2 pts | `re audit github/gh-aw-mcpg --json` |
| google-gemini/gemini-cli | 6,646 | 354 | 76,440 | 49,917 | 65.3 % | 63.9 % | 64.5 % | 4 % | 72.3 % | -7.8 pts | `re audit google-gemini/gemini-cli --json` |
| google/sam | 2,154 | 41 | 264 | 101 | 38.3 % | 47.3 % | 0.0 % | 66 % | 32.5 % | +5.8 pts | `re audit google/sam --json` |
| GoogleCloudPlatform/scion | 8,560 | 88 | 25,255 | 20,686 | 81.9 % | 74.1 % | 75.6 % | 34 % | 81.6 % | +0.2 pts | `re audit GoogleCloudPlatform/scion --json` |
| jdubois/boot-ui | 2,427 | 1,916 | 1,234,276 | 909,157 | 73.7 % | 80.8 % | 83.3 % | 10 % | 79.5 % | -5.8 pts | `re audit jdubois/boot-ui --json` |
| langchain-ai/langchain | 17,182 | 43 | 7,289 | 5,378 | 73.8 % | 69.6 % | 87.4 % | 24 % | 59.2 % | +14.6 pts | `re audit langchain-ai/langchain --json` |
| langgenius/dify | 15,706 | 751 | 1,211,927 | 735,682 | 60.7 % | 47.5 % | 50.0 % | 27 % | 49.3 % | +11.4 pts | `re audit langgenius/dify --json` |
| lidge-ai/cli-jaw | 5,764 | 1,361 | 445,819 | 195,578 | 43.9 % | 74.5 % | 66.7 % | 47 % | 64.5 % | -20.7 pts | `re audit lidge-ai/cli-jaw --json` |
| lidge-ai/ima2-gen | 2,952 | 455 | 127,661 | 46,438 | 36.4 % | 52.5 % | 59.0 % | 19 % | 73.1 % | -36.7 pts | `re audit lidge-ai/ima2-gen --json` |
| lobehub/lobe-chat | 16,761 | 3,448 | 4,306,517 | 2,219,254 | 51.5 % | 68.2 % | 81.0 % | 1 % | 50.5 % | +1.0 pts | `re audit lobehub/lobe-chat --json` |
| managarm/managarm | 7,269 | 1,355 | 85,823 | 66,401 | 77.4 % | 76.9 % | 87.5 % | 3 % | 76.3 % | +1.1 pts | `re audit managarm/managarm --json` |
| mem0ai/mem0 | 2,661 | 95 | 37,062 | 23,841 | 64.3 % | 64.5 % | 82.7 % | 9 % | 65.3 % | -0.8 pts | `re audit mem0ai/mem0 --json` |
| microsoft/BCApps | 4,870 | 1,023 | 624,142 | 524,032 | 84.0 % | 79.8 % | 85.7 % | 17 % | 83.2 % | +0.8 pts | `re audit microsoft/BCApps --json` |
| microsoft/vscode | 154,469 | 11,659 | 4,337,559 | 3,131,451 | 72.2 % | 73.6 % | 77.8 % | 20 % | 64.5 % | +7.7 pts | `re audit microsoft/vscode --json` |
| microsoft/vscode-copilot-chat | 3,713 | 336 | 995,871 | 938,654 | 94.3 % | 69.0 % | 76.3 % | 88 % | 55.7 % | +38.6 pts | `re audit microsoft/vscode-copilot-chat --json` |
| NovaSky-AI/SkyRL | 1,514 | 547 | 202,996 | 165,417 | 81.5 % | 80.5 % | 86.4 % | 3 % | 65.2 % | +16.3 pts | `re audit NovaSky-AI/SkyRL --json` |
| NVIDIA-NeMo/Switchyard | 803 | 28 | 15,791 | 10,488 | 66.4 % | 67.0 % | 76.4 % | 20 % | 60.0 % | +6.4 pts | `re audit NVIDIA-NeMo/Switchyard --json` |
| openai/codex | 14,370 | 364 | 183,908 | 105,944 | 57.6 % | 56.9 % | 53.9 % | 6 % | 48.8 % | +8.9 pts | `re audit openai/codex --json` |
| openai/openai-agents-python | 2,549 | 6 | 97,483 | 88,460 | 90.7 % | 89.5 % | 86.6 % | 97 % | no shared window | — | `re audit openai/openai-agents-python --json` |
| OpenHands/extensions | 486 | 377 | 134,148 | 103,603 | 77.2 % | 76.9 % | 79.5 % | 8 % | 74.9 % | +2.3 pts | `re audit OpenHands/extensions --json` |
| OpenHands/OpenHands · rewritten | 9,290 | 3,082 | 1,152,472 | 427,602 | 37.1 % | 34.9 % | 0.0 % | 12 % | 33.2 % | +3.9 pts | `re audit OpenHands/OpenHands --json` |
| OpenHands/software-agent-sdk | 3,188 | 2,073 | 686,117 | 538,326 | 78.5 % | 74.9 % | 76.8 % | 8 % | 77.3 % | +1.2 pts | `re audit OpenHands/software-agent-sdk --json` |
| PrefectHQ/prefect | 18,968 | 1,971 | 512,743 | 414,929 | 80.9 % | 79.8 % | 89.1 % | 3 % | 78.6 % | +2.3 pts | `re audit PrefectHQ/prefect --json` |
| pydantic/pydantic-ai | 6,300 | 453 | 766,344 | 573,929 | 74.9 % | 77.2 % | 78.3 % | 57 % | 78.8 % | -3.9 pts | `re audit pydantic/pydantic-ai --json` |
| QwenLM/qwen-code | 12,354 | 616 | 714,534 | 585,699 | 82.0 % | 77.1 % | 58.8 % | 20 % | 72.7 % | +9.2 pts | `re audit QwenLM/qwen-code --json` |
| ray-project/ray | 32,655 | 1,301 | 820,377 | 555,548 | 67.7 % | 78.8 % | 90.5 % | 17 % | 70.0 % | -2.3 pts | `re audit ray-project/ray --json` |
| RooCodeInc/Roo-Code | 6,210 | 43 | 88,016 | 39,395 | 44.8 % | 57.0 % | 62.6 % | 67 % | 45.3 % | -0.6 pts | `re audit RooCodeInc/Roo-Code --json` |
| run-llama/llama_index | 7,985 | 21 | 8,782 | 8,069 | 91.9 % | 91.9 % | 95.3 % | 71 % | 82.9 % | +0.6 pts | `re audit run-llama/llama_index --json` |
| secdev/scapy | 5,823 | 96 | 12,737 | 12,097 | 95.0 % | 93.0 % | 99.4 % | 19 % | 93.9 % | -2.2 pts | `re audit secdev/scapy --json` |
| smithersai/smithers | 26,661 | 18,683 | 11,333,337 | 3,212,170 | 28.3 % | 36.9 % | 0.9 % | 30 % | 22.5 % | +5.9 pts | `re audit smithersai/smithers --json` |
| sst/opencode | 23,553 | 60 | 27,070 | 2,381 | 8.8 % | 10.6 % | 0.0 % | 41 % | 16.6 % | -7.8 pts | `re audit sst/opencode --json` |
| TracecatHQ/tracecat | 6,424 | 794 | 579,311 | 407,373 | 70.3 % | 68.5 % | 71.3 % | 4 % | 72.3 % | -1.9 pts | `re audit TracecatHQ/tracecat --json` |
| vercel/next.js | 36,875 | 302 | 81,547 | 63,620 | 78.0 % | 75.9 % | 81.6 % | 6 % | 63.2 % | +14.8 pts | `re audit vercel/next.js --json` |
| vllm-project/llm-compressor | 3,388 | 180 | 29,261 | 23,827 | 81.4 % | 75.6 % | 84.8 % | 18 % | 76.4 % | +5.1 pts | `re audit vllm-project/llm-compressor --json` |
| xing-shuyin/pi-web-ui | 1,921 | 37 | 4,797 | 3,664 | 76.4 % | 75.0 % | 74.4 % | 22 % | 25.2 % | +42.8 pts | `re audit xing-shuyin/pi-web-ui --json` |
| youknowone/pyre | 86,413 | 2,920 | 3,602,169 | 2,384,470 | 66.2 % | 64.0 % | 65.6 % | 9 % | 71.2 % | -7.2 pts | `re audit youknowone/pyre --json` |
| zed-industries/zed | 37,921 | 165 | 62,801 | 37,676 | 60.0 % | 65.7 % | 75.5 % | 12 % | 71.1 % | -11.1 pts | `re audit zed-industries/zed --json` |

## By agent, across aggregated repositories (alphabetical)

| Agent | Repositories | Commits | Introduced | Still at HEAD | Line-weighted |
|---|---:|---:|---:|---:|---:|
| ai | 2 | 86 | 6,750 | 6,200 | 91.9 % |
| aider | 4 | 11,167 | 375,563 | 234,814 | 62.5 % |
| claude-code | 54 | 32,772 | 22,871,684 | 10,843,677 | 47.4 % |
| copilot | 4 | 4,254 | 267,634 | 150,521 | 56.2 % |
| cursor | 39 | 1,354 | 4,434,413 | 657,881 | 14.8 % |
| devin | 17 | 11,742 | 4,427,784 | 2,610,784 | 59.0 % |
| gemini | 15 | 1,610 | 488,773 | 267,536 | 54.7 % |
| github-copilot | 40 | 17,241 | 8,143,339 | 5,828,207 | 71.6 % |
| grok | 1 | 678 | 1,028,938 | 693,861 | 67.4 % |
| grok-4.6 | 1 | 4 | 6,845 | 5,564 | 81.3 % |
| jules | 8 | 38 | 3,534 | 2,014 | 57.0 % |
| llm | 1 | 1,895 | 403,624 | 314,860 | 78.0 % |
| openai-codex | 26 | 5,651 | 2,033,837 | 1,177,778 | 57.9 % |
| opencode | 2 | 6 | 3,249 | 2,879 | 88.6 % |
| openhands | 5 | 5,021 | 1,656,631 | 817,170 | 49.3 % |
| pi | 2 | 37 | 3,065 | 2,110 | 68.8 % |

## Measured but not aggregated (fewer than 5 AI-tagged commits)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Reproduce |
|---|---:|---:|---:|---:|---|
| openai/openai-python | 1,932 | 3 | 63 | 62 | `re audit openai/openai-python --json` |
| stackblitz/bolt.new | 101 | 0 | 0 | 0 | `re audit stackblitz/bolt.new --json` |

## Excluded from this report

- Shallow clones (history truncated; method v6 refuses them): none
- Audits that failed in this run: fern-api/fern, llvm/llvm-project, richlander/dotnet-inspect
- Opted out by their maintainers (https://github.com/croviatrust/causari/blob/main/.github/survival-optout.txt): 0

## Where this measurement connected

The witness recorded, in 20 of 20 uploaded shard logs, 1 destination(s) over 128 connection(s): 1 allowed, 0 blocked, 0 failed, under an allowlist of 1 rule(s) in enforce mode. Every destination the witness saw is one the policy allows.

| Destination | Outcome | Connections | Bytes out | Bytes in |
|---|---|---:|---:|---:|
| github.com:443 | allowed | 128 | 460,311 | 33,058,301,392 |

Signed run sheet: https://causari.dev/reports/survival/2026/12/reach.sheet.json (profile crovia.pnx.v1, witness `urn:causari:survival-report:witness`, capture `proxy-connect`, disclosure `clear`).  
Policy: https://causari.dev/reports/survival/2026/12/egress-policy.json (source https://github.com/croviatrust/causari/blob/main/.github/egress-policy.json), bound in the sheet as `sha256:7a501cbe66356070f9c6c6a5372a8dd425be059bb2315a71bffcccff64692e21`.  
Verify: `tacet-pnx verify reach.sheet.json --policy egress-policy.json` or `re pnx verify reach.sheet.json --policy egress-policy.json`, or paste the sheet and the policy at https://croviatrust.com/registry/seal/verify/.  

Covered: the connection attempts in the shard logs that were uploaded and concatenated into this sheet. Not covered: any shard that uploaded no log; what the runner does outside the measurement step (checking out this repository, installing the tool, uploading the shard); and any connection that did not go through the witness. The record says where the measurement connected through the witness and how many bytes crossed, nothing about their content.

## Method

Method v6, causari 0.5.0. Detection from commit metadata only; survival from `git blame -w -M -C` at HEAD. Per-commit cap: a commit weighs at most the 95th percentile of per-commit introduced line counts in its repository, and never more than 10,000 lines. Sample floor: 5 VERIFIED commits. VERIFIED only; PROBABLE is listed but never summed. Full clones only. Baseline (method v3): the untagged lines of the same repository, by age; the gap is defined in the Baseline section. Details, limits and how to contest a number: https://causari.dev/method.

## What this report is, and is not

This report counts lines. For each repository it states how many lines were introduced by commits that carry machine-readable AI authorship metadata (trailers such as Co-Authored-By naming an agent, bot author identities, aider markers, and, from method v4, git-ai notes that name a non-empty tool; method v3 counted any git-ai note), and how many of those lines git blame still attributes to those commits at HEAD, under the method version stated on the page (blame with -w -M -C, a per-commit weight cap, a sample floor, full clones only; from method v3 the untagged lines of the same repository, in the matched age windows, stand next to the AI-tagged ones). Every row is reproducible with one command.

It is not a quality judgement, a productivity measure, total AI usage, proof of authorship, a security finding, a correctness finding, or a causal effect of AI. Deleted lines include removed features and rewritten prototypes; surviving lines include dead code. It is not a sample of all AI-assisted code: inline completions leave no trace in git, untagged agent commits are invisible, and the repositories were selected, not drawn at random: 30 hand-picked and 34 found by GitHub commit search as public repositories with at least 5 commits carrying the same AI authorship metadata and at least 100 stars, most-starred first (discovered 2026-09-27); the selection rule and the counts behind it are public. The latest discovery run did not finish, and this list was not replaced. The intervals describe the sampled repositories only.

Prior measurement work asks related questions with different instruments. GitClear publishes churn reports built from code-change patterns across the repositories it analyses; arXiv 2601.16809 ("Will It Survive?") follows the modification of agent-authored code in 201 projects with its own detector and finds that such code is modified less often than human-written code. This report does not reproduce either method and does not adjudicate between them: it publishes counts from git metadata alone, with the method version, the tool version and the exact bytes behind every number, so that the three can be read side by side.

## Cite

Crovia Trust. Survival Report #12 (2026-11-30). https://causari.dev/reports/survival/2026/12/ DOI 10.5281/zenodo.24697227
