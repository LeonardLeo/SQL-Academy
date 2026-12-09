# SQL Academy: completion and release register

This register applies to the original local SQL Academy. It is not the commercial QueryPracticum roadmap. The current expansion remains in draft pull request #6.

## Assessment method

Score ten categories separately out of 20 and take the arithmetic mean. A score measures the quality of the intended complete capability, not the number of implemented features, commits or tests. Do not assume that an untested feature works. A successful automated test run establishes the assertions it actually exercises, not educational effectiveness, formal accessibility compliance or production security. A visual assertion and an inspected screenshot are separate evidence. Keep exact commit and workflow identifiers.

Scale: 0–4 absent or fundamentally unusable; 5–9 partial with major gaps; 10–13 working foundation with significant omissions; 14–16 substantial and tested but incomplete; 17–18 near-complete with bounded limitations; 19–20 exceptional evidence across the required scope. No category receives an increase solely because the test count increases.

### Baseline, 9 December 2026

Verified implementation at 1b4e2dcf1744e549d5e4e11cc43a4fb10a06d71e: 458 Python and 32 Node tests; live Chromium regression and native/workbook workflows passed. The prior 18.4/20 assessment conflated phase quality with overall maturity and is superseded.

| Category | /20 | What remains |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | Review every lesson and prerequisite chain; fill demonstrable instructional gaps |
| Teaching methodology | 15 | Audit examples, explanations, misconceptions and progression; learner observation |
| Assessment quality | 16 | Review adversarial submissions, visual comparisons and project evidence |
| Native SQL environments | 12 | Explicit coverage matrix; portable and dialect-specific equivalents, native labs and safe browser interaction |
| SQL editor and developer experience | 13 | Shared editor, diagnostics, reference tools and consistent keyboard behaviour |
| Business projects and portfolio work | 14 | Multiple pieces of evidence, coherent export and durable task workflow |
| Design, usability and accessibility | 13 | Reduce navigation friction, responsive inspection, keyboard and assistive technology review |
| Engineering, reliability and security | 15 | Storage failure recovery, execution boundaries, cross-engine permissions and clean-install validation |
| Documentation and release preparation | 13 | Current screenshots, operating instructions, traceable release evidence |
| Independent validation and learner outcomes | 9 | Independent learner usability and accessibility review; record observations, not invented outcomes |
| Overall mean | 13.6 | Not release-ready |

## Completion sequence

Preserve the agreed minimum 28 lessons / 200 queries / 40 labs / 20 projects / 20 Chart Studio challenges and four levels. Preserve the original workbook and synthetic retail database. Extend rather than replace the distinctive learning experience. Do not silently introduce commercial requirements, cloud accounts or external services.

1. Shared editor and in-place database reference; verify keyboard, task changes, reload and completion.
2. Named multi-query evidence for projects, bounded storage and backward-compatible migration; backup validation and provenance.
3. Native coverage inventory by actual curriculum ID, followed by translations and execution checks. Distinguish original 40 native questions and five audits from the 200 assessed SQLite questions. No full-parity claim without each equivalent passing on both engines. Extend disposable native labs separately, then evaluate safe browser-native practice.
4. Instructional and assessment audit: prerequisites, realistic questions, expected results, wrong-answer checks, rubric quality, and the independent Chart Studio learning path.
5. Resilience and accessibility: local storage, resource bounds, keyboard/focus, responsive layouts, error handling and assistive technology checks. Independent learner review is a separate evidence requirement.
6. Release evidence: fresh installation, complete workflow logs, actual desktop/mobile screenshots, README gallery, correct project metadata, independent review and explicit acceptance.

## Release gates

Proposed operational gate (subject to owner review, no expansion of commercial scope): overall at least 18/20, no category below 17, assessment, engineering and native correctness at least 18, and no unresolved mandatory feature or critical defect. Three rounds of checks: independent correctness/tests; actual browser and responsive interaction/inspection; final regression and release review. Do not merge simply because the average reaches 18. Do not count a queued run, an old screenshot, a mock or unobserved learner outcome as evidence.

## Current execution status

Baseline is verified; next implementation is shared project editor and in-place reference. The work register is deliberately independent of the commercial project. Native course parity and independent user reviews remain unverified.
