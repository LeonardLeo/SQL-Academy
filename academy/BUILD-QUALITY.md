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

## Mandatory end-of-turn review

At the end of every development turn, reread this register, compare the actual branch changes against the current phase and original requirements, identify regressions, limitations and deliberate decisions, record exact verified candidate commits and tests, and reassess all ten categories against the same denominator. Record pending results explicitly. Do not drift into commercial QueryPracticum work, skip mandatory requirements, or increase the score for implementation without validation. Carry the next concrete acceptance work into the following turn.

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


## Phase 7: segmented project notebook and named evidence

Scope: original SQL Academy only; no change to the 28 lessons, 200 assessed exercises, 40 writable labs, 20 projects, 20 chart challenges, 66 project tasks or native course coverage. The earlier mobile native overflow was resolved at 3097f58, with 660 Python and 32 Node tests, Chromium, native and workbook workflows all passing.

Implementation: Brief / Work / Review / Guidance mounted sections, keyboard stage navigation and task shortcuts; active title and compact responsive catalogue; up to six named query slots per task with one separately recorded result per dataset per query. Explicit confirmation on same-query dataset replacement and query deletion. Review spans all tasks and links to their query slots. Version 1 backups migrate to the first named query; version 2 retains each slot, selected task and query, scripts, notes, marks, and exact historical executed SQL. Strict restore rejects malformed evidence. Best-effort cross-tab conflict detection and invalid stored-data preservation were added subsequently. No accounts, cloud service, native browser connection or automated project grade has been introduced.

Verified evidence:

- a219438: 660 Python + 40 Node tests, live Chromium and all three workflows passed. Retrieved actual screenshots: desktop work 2294px, mobile work 3182px (previous 4321 / 5714).
- e24c710: 660 Python + 43 Node tests, live Chromium and all three workflows passed (application 48285917003, native 48285917212, workbook 48285916939). Stage containment verified at 320/390/768/1024/1440/1920 widths; explicit query replacement and deletion confirmation, multiple named query isolation, restore/reload and compact catalogue checks passed. Browser work heights: desktop 2323px and mobile 2822px. Retrieved and inspected actual desktop/mobile screenshots (artifact 16275155371). Approximate reductions from Phase 6: desktop 46%, mobile 51%. These are scenario-dependent layout measurements, not learner outcome evidence.
- Subsequent 59b3e37 and be5b62e add stricter persisted-data protection, actual v1 import and same-origin two-tab regression. Their new Node test steps passed; full combined browser validation remains outstanding at the final review. Do not attribute a prior green run to the latest head.

### Phase 7 critical reassessment

| Category | /20 | Evidence and remaining limitation |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | Unchanged; comprehensive instructional audit still absent |
| Teaching methodology | 15 | Unchanged; no learner observation |
| Assessment quality | 16 | Unchanged; project marks remain manual and assessment validity audit remains |
| Native SQL environments | 14 | Unchanged; 100/200 original course queries verified on both engines and seeds, labs and browser parity incomplete |
| SQL editor and developer experience | 14 | Unchanged; shared editor already credited, diagnostics remain limited |
| Business projects and portfolio work | 15 | +1: named query isolation, evidence history across slots and datasets, explicit replacement and report/backup flow verified; bounded six-slot limit, no full result archive or multi-query execution |
| Design, usability and accessibility | 13 | +1: measured shorter staged pages and responsive navigation verified; mobile editor still requires substantial scrolling, guidance may expand, independent accessibility assessment absent |
| Engineering, reliability and security | 15 | Unchanged; best-effort storage conflict safeguards await complete browser regression; no atomic cross-tab lock |
| Documentation and release preparation | 13 | Unchanged; updated guide and README, final gallery and clean-install evidence still absent |
| Independent validation and learner outcomes | 9 | Unchanged; independent learner and accessibility reviews not conducted |
| Overall mean | 14.0 | Not release-ready; all mandatory gates still apply |

### Next acceptance work

First verify the final Phase 7 candidate, including strict restore, v1 browser import, and actual two-tab conflicts; fix any failure and inspect its fresh screenshots. Preserve the six-slot bound, old backups and self-review semantics. Next advance the original Advanced and Mastery native curriculum ports, each verified on both engines and datasets. Native writable labs and safe browser-native execution remain separate work. The mobile work stage still has substantial vertical travel, and comprehensive accessibility/learner review remains mandatory. Do not claim full parity, educational effectiveness or release readiness based on passing technical tests alone.


## Phase 8: complete original read-only native course parity

Scope: original SQL Academy only. No change to the 28 lessons, 200 assessed queries, 40 writable labs, 20 projects, 20 charts, original workbook or synthetic dataset. Phase 7 final candidate 8edaa0d passed 660 Python + 46 Node tests, actual legacy restore and cross-tab regression, Chromium and all three workflows (application 48287132487). Downloaded and reviewed the final project screenshots; existing vertical travel remains a weakness.

Implemented all remaining 50 Advanced and 50 Mastery reference queries in the original-ID native inventory. The initial native candidate d53088a passed all 200 course queries in both SQL Server jobs, but both PostgreSQL jobs failed at A1-5 (unquoted month alias). Corrected the three affected aliases. Candidate 3a9c50c then passed all 245 reference comparisons in each of four engine/seed jobs: 800 original course, 160 supplementary and 20 mastery audit comparisons (980 total). Native workflow 48325250901; application 48325250945 passed 861 Python + 46 Node tests, live Chromium and responsive checks. Workbook 48325251012 passed.

Candidate 9464886 added machine-readable verification ledgers and stronger permission failure discrimination. All three workflows passed (application 48325432834, native 48325432617, workbook 48325432632). Downloaded and inspected the four native reports; each has 245 distinct IDs, equal actual/expected row counts, 245 passes, and an explicitly verified read-only UPDATE denial. Actual server versions are recorded. These reports prove reference comparisons on the two provisioned synthetic datasets, not general arbitrary-query correctness.

Actual desktop/mobile cohort screenshots from 3a9c50c (artifact 16295317258) inspected: desktop 1873px, mobile 3387px. Coverage panel correctly shows 200/200 and explicit on-demand engine references; mobile native page still has an overlong supplemental catalogue above the original course panel and dense SQL needs instructional formatting. No design score increase.

Additional independent Python oracles for 14 Advanced/Mastery metrics on two datasets (28 cases), four ledger failure/completeness tests, and two intentionally incomplete receipt-date cases were added subsequently. A semantic review found that M4-1/M4-7 must retain NULL date comparisons as unknown; explicit CASE and PostgreSQL NULLS LAST corrections are implemented. The independent-oracle candidate bfa12f1 passed 889 Python and 46 Node tests, live Chromium and all three workflows (application 48325606432, native 48325606206, workbook 48325606332). The latest combined run and real native NULL-edge verification remain outstanding. The incomplete-data tests exercise both portable translated statements in SQLite, not mutated data on the actual native engines.

### Phase 8 critical reassessment

| Category | /20 | Evidence and remaining limitation |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | Unchanged; original exercise ports do not establish instructional depth |
| Teaching methodology | 15 | Unchanged; learner observation and misconception audit remain |
| Assessment quality | 16 | Unchanged; stronger independent oracles added but wider assessment validity audit outstanding |
| Native SQL environments | 16 | +2: 200/200 original read-only exercises, 40 supplementary and five audits verified on both engines and seeds; native writable labs and safe browser-connected practice remain substantial gaps |
| SQL editor and developer experience | 14 | Unchanged; native practice remains CLI and editor diagnostics limited |
| Business projects and portfolio work | 15 | Unchanged; Phase 7 regression closed but native project workflow not complete |
| Design, usability and accessibility | 13 | Unchanged; native mobile page is 3387px and references dense; independent accessibility review absent |
| Engineering, reliability and security | 15 | Unchanged; stronger reporting and permission check verified, latest edge fixes and full resilience audit pending |
| Documentation and release preparation | 13 | Unchanged; guide/README updated, final gallery and clean installation outstanding |
| Independent validation and learner outcomes | 9 | Unchanged; no independent learner study or assistive technology evaluation |
| Overall mean | 14.2 | Not release-ready |

### Next acceptance work

Verify the exact final Phase 8 commit and reports, fix failures and inspect screenshots if UI changes. Then design and implement isolated native writable lab parity, beginning with an exact inventory of the 40 existing lab IDs and state-based assessment contracts. Do not grant the native student role unrestricted write access to the retail data. Separate disposable lab execution and privileges from the read-only native course, and assess browser-native execution as a distinct security-sensitive capability. Continue the educational, assessment, usability, resilience and independent review phases. The 18/20 gate and all mandatory capability gates remain unchanged.


## Phase 9: isolated native writable reference foundation (candidate)

Inventory covers L1–L40 exactly, divided into DML (15), schema (8), views (3), transactions (4), indexes (4), triggers (4), and dialect-specific operations (2). Implemented fixed-reference DML checks for L1–L3 and L9–L20 in a fresh transactional schema, with original SQLite fixture/state comparison, explicit schema qualification, rollback and cleanup checks. Existing schema is refused. Only checked-in references run using the dedicated local admin connection; no learner-supplied SQL, browser endpoint, or permission expansion. This is reference portability infrastructure, not native learner grading or full writable lab parity.

Candidate commits b404cee (runner), 667c776 (offline contract tests), 207180e (four-job native CI integration). Native and browser workflows for these commits not yet accepted; 15 implemented is not 15 verified. Offline tests exercise the DML translations against SQLite and failure reporting, not PostgreSQL or SQL Server syntax. Native rollback, foreign keys and execution semantics need actual native CI confirmation. The original 40 SQLite labs remain unchanged.

End-of-turn reassessment: retain Phase 8 scores (16, 15, 16, 16, 14, 15, 13, 15, 13, 9; mean 14.2/20). No score increase before validation. Next: verify final Phase 8 edge fixes and Phase 9 native CI; investigate any correlated DML or transactional schema differences, then implement schema/view/constraint contracts and native negative probes. Design a separate least-privilege learner execution boundary before accepting learner scripts. All other release gates remain in force.


### Phase 9 continuation: full writable reference inventory and isolated databases

Phase 8 exact final head c7a0d2a passed all three workflows: application 48326704743 (895 Python + 46 Node tests, live Chromium), native 48326704750 (980 read-only comparisons) and workbook 48326704753. The original 28 lessons, 200 assessed queries, 40 writable labs, 20 business projects and 20 charts are preserved.

The pre-existing 15-lab DML transactional-schema runner and its offline tests were discovered during the continuation and preserved; the new 40-lab implementation uses a separate module native_lab_verify.py, inventory native_labs.json and separate test_native_lab_verify.py. Do not count both runners as separate original lab coverage. The new runner accepts fixed checked-in references only, creates a fresh uniquely named database per case, checks active database identity, compares original fixture state, checks keys/defaults/columns, constraints, transactions, indexes and trigger behaviour, and drops only its generated database. Learner SQL remains unsupported. The browser reference endpoint is GET-only and never connects to native engines.

Evidence:
- 98b4f6a native workflow 48328097535: PostgreSQL 40/40, SQL Server 39/40; L38 SQL Server fails with error 8120 because selected stock column is not in GROUP BY. All four read-only jobs passed their original query comparisons. Application 48328097326 passed 918 Python + 46 Node tests and Chromium; this precedes new native reference UI.
- 7b56b7f native workflow 48328278899: stronger key/default and multi-row trigger checks; PostgreSQL 40/40, SQL Server 39/40 with same L38 issue. Downloaded both actual ledgers (artifacts 16294964810 and 16299135042), independently inspected all 40 unique IDs and verified all passing records have state, constraint, behaviour, fresh-database and cleanup flags. These are fixed-reference checks, not native learner assessment passes.
- 9a8d0b2 corrected SQL Server L38 by grouping by i.id,i.stock; latest exact-head native verification remains pending. Before/after retail base-table fingerprinting, expanded API/isolation tests, and browser native lab reference disclosure were implemented; final CI and actual screenshot inspection pending. Do not treat a passing Python step as complete browser verification. Native learner submissions, safe browser-native execution, concurrent write behaviour and general security remain unverified.
- Updated README, ENGINES.md and NATIVE-LABS.md. The latter documents dialect differences, security boundary and required isolation/assessment gates for future learner execution. No commercial QueryPracticum work and no changes to main.

### Phase 9 continuation critical reassessment

| Category | /20 | Reason |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | Unchanged: reference ports, not comprehensive instructional review |
| Teaching methodology | 15 | Unchanged: no learner observations |
| Assessment quality | 16 | Unchanged: fixed-reference state and behaviour tests do not grade native learner submissions |
| Native SQL environments | 16 | Hold: 79/80 initial writable reference executions verified, one corrected failure awaiting confirmation; native learner grading and browser execution outstanding |
| SQL editor and developer experience | 14 | Unchanged: native editor execution remains unavailable |
| Business projects and portfolio work | 15 | Unchanged: native project parity incomplete |
| Design, usability and accessibility | 13 | Unchanged: new collapsed reference panel requires actual visual inspection; earlier long native page remains a weakness |
| Engineering, reliability and security | 15 | Unchanged: per-lab cleanup verified on passing cases, new retail fingerprint and full adversarial isolation not yet verified |
| Documentation and release preparation | 13 | Unchanged: guides updated, final gallery and clean install not complete |
| Independent validation and learner outcomes | 9 | Unchanged: no independent learner/accessibility study |
| Overall mean | 14.2 | Not release-ready; no mandatory gate waived |

Next: verify L38 fix and the before/after retail fingerprint on both engines, exact final app/browser CI, and retrieve/inspect the latest native lab screenshots. Fix any defects before further scoring. Then design a least-privilege, separately isolated learner execution service and assessment protocol using NATIVE-LABS.md; do not expose administrator execution to the browser. Preserve the earlier DML smoke runner until a deliberate consolidation review. Native browser read-only practice, writable learner submissions, Chart Studio/project parity, educational/assessment audits and release validation remain outstanding.


### Phase 9 continuation: verified references and experimental learner execution

Exact prior final candidate 84eb875: native workflow 48329865097 passed both engines, 980 read-only comparisons and all 80 fixed writable reference executions. L38 correction is confirmed. Independently downloaded the two writable ledgers (artifacts 16298064615 and 16297819936): each contains 40 unique passing cases and identical before/after retail fingerprints covering 26 visible objects. The application workflow 48329864779 passed 993 Python + 46 Node tests but failed Chromium because the course coverage selector matched the new lab panel as well. Corrected selector in 285eed5; application 48333691569 passed 993 Python + 46 Node and live Chromium; native 48333691490 and workbook 48333691545 passed. Downloaded and inspected actual screenshots (artifact 16300668477), including 1440x2563 desktop and 390x4452 mobile lab scenario. No horizontal overflow in this browser scenario, but expanded native workspace remains excessively long and dense.

Experimental native learner CLI implemented for exactly 15 DML labs L1–L3 and L9–L20: native_learner_contract.py, native_learner_worker.py, native_learner.py, Dockerfile.native-learner, test_native_learner.py, native_learner_check.py, native-learner.yml. Separate fresh native database and trusted helper containers per attempt; no published ports, host mounts, retail connection or Docker socket inside containers. Database network none, helper shares only that namespace. Random distinct per-attempt credentials; learner DML via restricted role, fixed privileged setup and final-state reads only. Limits on SQL bytes/statements, request/reply size, process time, CPU, memory and PIDs; cleanup scoped to random attempt label. Original SQLite reference provides expected state for both fixture tables. No HTTP execution route or automatic progress integration. The trusted helper receives both secrets; this is not the stronger separation required for a future request service. No hard disk quota, independent security review, comprehensive adversarial tests, image digest pinning or forced-termination recovery. The candidate must not be used for untrusted remote submissions.

Actual learner integration validation pending; 21 cases per engine are configured, not verified results. Offline tests are added, not credited without passing logs. Earlier fixed-reference coverage is distinct from learner grading: verified 40/40 fixed references on each engine; verified native learner grading remains 0/40 until real pilot runs pass. The previous 15-lab DML reference smoke tests remain additional checks, not duplicate coverage. Native read-only browser execution, native writable browser grading, remaining 25 learner labs, Chart Studio/project parity and educational/accessibility/release work remain incomplete.

### End-of-turn critical reassessment

| Category | /20 | Reason |
| --- | ---: | --- |
| Curriculum breadth and depth | 16 | Unchanged: no comprehensive instructional review |
| Teaching methodology | 15 | Unchanged: no learner observations |
| Assessment quality | 16 | Unchanged: experimental native DML learner contract still needs real validation |
| Native SQL environments | 16 | Fixed references now verified 40/40 on each engine; actual native learner grading not accepted, browser execution and parity outstanding |
| SQL editor and developer experience | 14 | Unchanged: local experimental CLI does not complete native browser editor |
| Business projects and portfolio work | 15 | Unchanged: native project parity incomplete |
| Design, usability and accessibility | 13 | Unchanged: confirmed native reference panel readable, but 4452px mobile page and independent accessibility review outstanding |
| Engineering, reliability and security | 15 | Unchanged: verified reference cleanup/fingerprints, experimental execution security and recovery not accepted |
| Documentation and release preparation | 13 | Unchanged: pilot guide updated, release and clean-install evidence incomplete |
| Independent validation and learner outcomes | 9 | Unchanged: independent learner/accessibility evaluation absent |
| Overall mean | 14.2 | Not release-ready |

Next acceptance work: inspect exact-head offline and real native learner workflow results, correct defects, independently inspect machine-readable case ledgers, validate cleanup and privilege boundaries and document actual pilot support. Do not expose the CLI through Flask. Then address stronger isolation/storage quotas and remaining learner lab assessment contracts, and native workspace navigation redesign. Continue all prior mandatory release requirements. Preserve original curriculum, workbook and QueryPracticum separation.
