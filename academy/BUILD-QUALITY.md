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

Baseline is verified. Phase 6 implemented the shared project editor, task-aware hints, in-place schema reference and explicit original-course native inventory. Exact verified milestones:

- 501a76a: 559 Python and 32 Node tests, live Chromium, all three workflows. Downloaded and inspected actual screenshots. The project editor is visually readable and keyboard interactions passed, but the full project page measures 4,321px at 1440px desktop and 5,714px at 390px mobile with the test fixture. This is an information architecture deficiency, not an accessibility success.
- bc2a855: native standard dataset passed 100 original course comparisons, 40 supplemental questions and five audits per engine.
- 901a6fd: both native engines passed those 145 comparisons on both seed 42 / scale 1 and seed 117 / scale 2: 580 query comparisons across four independent native database jobs. This is 100/200 original assessed read-only exercises (Beginner and Intermediate), not full curriculum parity or native writable lab coverage.
- The combined candidate bc2a855 passed 660 Python and 32 Node tests, but its Chromium run failed the mobile engines-page overflow assertion. The later wrapping and grid containment corrections (9ee5934, c521076) are implemented, not yet accepted. The native coverage browser panel and latest full candidate require separate final regression and screenshot inspection. Do not use earlier passing workflow logs to claim validation of a later head.

### Phase 6 reassessment

| Category | /20 | Change from baseline |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | No increase: no new instructional audit |
| Teaching methodology | 15 | No increase: no learner observation |
| Assessment quality | 16 | No increase: no new assessment validity review |
| Native SQL environments | 14 | +2: half of original query bank verified on both engines and seeds |
| SQL editor and developer experience | 14 | +1: shared project editor and schema reference verified |
| Business projects and portfolio work | 14 | No increase: named multi-query evidence still absent |
| Design, usability and accessibility | 12 | -1: verified screenshots expose long, fragmented project flow |
| Engineering, reliability and security | 15 | No increase: new integration requires final regression; existing local-only scope |
| Documentation and release preparation | 13 | No increase: latest gallery and release evidence outstanding |
| Independent validation and learner outcomes | 9 | No increase: independent study not performed |
| Overall mean | 13.8 | Not release-ready |

### Next acceptance work

The next project design iteration must separate Brief, Work, Review and Guidance into compact task-oriented sections while preserving drafts, keyboard focus, browser history where relevant, explicit answer disclosure and all existing data. Avoid a single unbounded scrolling column. Test 320, 390, 768, 1024 and 1440+ widths, inspect actual screenshots, and measure navigation to task, run, evidence, review and hints. Named multi-query evidence must retain multiple statements and both datasets without silently replacing a prior record; migrate v1 backups, bound storage and clearly distinguish stale from current evidence. Advance native parity through Advanced and Mastery, then explicitly assess native labs and browser-native execution. Keep a clear separation between verified SQL correctness and the unverified educational value of the curriculum.
