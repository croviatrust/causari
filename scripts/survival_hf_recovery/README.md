# Causari #16 one-time Hugging Face recovery

This is a fixed, reviewed recovery of the public dataset
`CroviaResearch/causari-survival`, not a replacement for the recurring publisher.
No report measurement is recomputed. The older dataset-sync workflow and PR #109
are not modified. Do **not** operate the legacy publisher in parallel with this
recovery; its folder synchronization is not append-only.

## Reviewed state

- Parent: `cf3380641a3fce67fe8ab6a361edc7794d911dc0`
- Plan SHA-256: `f38414c90ccef856be57dd6d1d5067f3224091858a60c71ce75eaa50792e8149`
- Complete parent inventory SHA-256: `985a3152e21f1cc00b4adbe4bbf9cef25befe52b69d543b77db39aa6fd5f1794`
- 69 Add operations: 63 new objects, six replaced projections, zero deletes.
- Preserve all 852 historical raw paths and identical historical table prefixes.
- Expected 921 files, 16 reports, 897 repository rows, 241 agent rows.
- #15 DOI 10.5281/zenodo.25877624 is recorded in a sidecar, not written into the
  historical captured raw bytes. #16 DOI 10.5281/zenodo.25726374 is series latest.

## Manual workflow

The new workflow is dispatch-only, restricted to this repository's main branch.
A preview (default, publish=false) uses public GET requests, rebuilds the exact
reviewed input bytes from pinned HF/GitHub revisions and the verified Zenodo
manifest, checks plan hashes and public DOI alignment, then runs the full tests.
It does not use HF_TOKEN or submit a commit. No schedule or PR trigger exists.
Network or source-digest drift fails closed rather than replacing evidence.

For a separate, explicitly authorized publication, a maintainer must dispatch
the same workflow on main with publish=true and the full exact reviewed plan
digest. The digest binds the reviewed bytes; it is **not** authorization.
Only the publish step receives the existing repository HF_TOKEN; a missing
secret fails closed. Use a narrowly scoped dataset write credential. No secret
setup or value is part of this PR. No rerun with publish=true is supported.
The legacy workflow concurrency group is shared; other writers are not
controlled, and the parent-commit precondition is still mandatory.

The SDK adapter submits one logical commit with additions only and the full
parent precondition. SDK transport may make multiple requests. It creates a
local exclusive, fsynced attempt receipt before submitting and stores the
receipt as an Actions artifact on best effort, including failed verification.
On an ambiguous outcome, **stop and reconcile read-only**; do not rerun or
redispatch, even when HEAD remains unchanged. A runner can be terminated before
artifact upload, so a missing artifact is not evidence that no request occurred.
The receipt guard is local to a run; manual reconciliation and a separate
decision are necessary across runs. Public verification checks 921 paths,
all old raw identities and every changed file's downloaded SHA-256, with HEAD
checked again. There is no automated recovery retry, deletion or force push.

The real HF publication path has not been exercised. Tests use synthetic
responses, a mock SDK client and the pinned real SDK's Add objects, not a
credential or live write.

## Reproduce the preview locally

From a clean disposable copy of this directory:

```sh
python3 restore_inputs.py
python3 fetch_audits.py
python3 prepare.py stage candidate
python3 hf_publisher.py review
python3 hf_publisher.py preflight
python3 -m pip install -r requirements-publisher.txt
python3 -m unittest -v test_prepare.py test_readiness.py test_hf_publisher.py test_workflow_host.py
```

The raw corpus is downloaded from exact immutable revisions and verified, not
duplicated in Git. The staged candidate is temporary and must not be committed.
