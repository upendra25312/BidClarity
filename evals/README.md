# Synthetic evaluation drafts

These six packs are **agent-authored synthetic drafts** for human review. Three are in `datasets/development/` and three in `datasets/held-out/`. Each pack has an RFP, a companion document, and `labels.json`. Quartz, Delta and Orchid include explicit amendments; Birch and Maple use CSV companion documents. Every label points to a document line. The labels contain 30 proposed material gaps (15 held-out), 12 proposed answer-closure cases, 30 owner candidates, and answered, irrelevant and deferred cases. No owner is marked agreed and no label is human-reviewed.

Run `npm run evals:check` to validate shape, source anchors, counts, document kinds and the provisional SHA-256 manifest. The command reports dataset inventory only. It does **not** run the application on these packs or calculate recall, answer accuracy, owner accuracy, evidence correctness or reviewer time. The current application supports the Harbor sample only.

`datasets/manifest.json` records normalized-LF SHA-256 values for the draft documents and labels. Any intentional edit needs `python evals/scorers/check_dataset.py --write-manifest` from the repository root, followed by an entry in `contamination.json` if a held-out case informed a rule, prompt or product change. The manifest is a drift guard, not an independent freeze. Do not use held-out cases to tune the release being evaluated; replace any contaminated case before an independent estimate.

Human reviewers should check each proposed gap against its source and materiality, settle owner assignments, review answer closure and scope impact, and record disagreements. Capture manual review time on matched packs if timing is later reported. Until then, performance denominators and release thresholds remain unmeasured.

An [AI presales perspective review](ai-review-2026-12-21.md) identified and corrected draft issues on 2026-12-21. It is not independent human review or Microsoft endorsement. The review status sheet remains pending.
