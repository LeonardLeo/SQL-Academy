# SQL projects

Use the training database to answer the questions in each brief. Submit your SQL, results and the explanation requested. The marks below help you review your own work. These assignments are not graded automatically.

Attempt each project before consulting the corresponding worked answers. In the browser Projects workspace, choose a task and request its first hint, a question to consider. If you need more help, reveal the second hint, a technical approach without the complete SQL. All 66 tasks have two hints. Choose Reveal worked answer only when ready to compare your work, then expand individual sections as needed. Hide the reference or change project to return to independent work. Hint progress is retained while switching tasks within the current project, and reset when leaving it. The walkthroughs include the SQL, reporting assumptions and reconciliation checks; they do not automatically grade written submissions.

| Level | Worked answers |
| --- | --- |
| Beginner | [Five project walkthroughs](BEGINNER-WALKTHROUGHS.md) |
| Intermediate | [Five project walkthroughs](INTERMEDIATE-WALKTHROUGHS.md) |
| Advanced | [Five project walkthroughs](ADVANCED-WALKTHROUGHS.md) |
| Mastery | [Five project walkthroughs](MASTERY-WALKTHROUGHS.md) |

The reference SQL is covered by tests that compare results with independently computed expectations on two training datasets.

## Complete and export a project

Choose an assignment from the catalogue. On narrow screens, expand the catalogue to switch projects. The notebook has four sections: Brief for the original task and deliverables, Work for SQL, Review for evidence and self-assessment, and Guidance for hints and optional worked references. Use the stage buttons or Left/Right and Home/End when a stage button has keyboard focus. Moving between sections keeps the current draft mounted; changing the task or selected query restores its own saved draft.

### Work with named queries

Every task starts with one query slot and can hold up to six named queries. Give each statement a meaningful name, such as "Monthly revenue" or "Settlement reconciliation". Add a new slot rather than overwriting a separate piece of analysis. Run one read-only statement at a time against the standard dataset (seed 42, scale 1) or alternate dataset (seed 117, scale 2). The shared editor supports syntax highlighting, schema-aware suggestions and Ctrl+Enter to run. Inspect columns, keys and standard dataset row counts in the in-place database reference.

Each query can retain one recorded result per dataset. Record a result after reviewing it. Replacing an existing result requires confirmation, and deleting a named slot requires confirmation. The last slot cannot be deleted. Supporting SQL scripts remain available for additional statements, but they are not executed as a batch. The browser displays up to 100 result rows; the run must remain within the 10,000-row and existing resource limits. Saved evidence retains the exact executed SQL, dataset metadata, total count and at most ten preview rows with bounded cell lengths. Changing SQL or data version marks that query's recorded evidence stale; other named queries are unaffected.

### Review and submit

Review lists every task and its named queries, whether evidence is missing, current or stale. Open a query directly from Review to inspect its saved result and exact SQL. Use task notes to explain grain, denominators, limitations and reconciliations. Mark tasks and checks yourself, then award marks against the original rubric. An unscored criterion is different from zero marks. This is self-assessment, not an automated grade. Opening the worked reference is recorded independently.

Export submission creates a text report with all named statements, supporting scripts, exact executed SQL, recorded evidence, marks and findings. Export backup JSON uses format version 2. The restore dialog accepts valid version 1 exports (one SQL draft per task) and version 2 exports for the exact project; version 1 becomes the first named query, preserving both datasets and the recorded SQL even when stale. Invalid fields, duplicate slots, out-of-range marks and malformed evidence are rejected before replacing current work. Backup input is limited to 8 MB. Keep a copy before restoring or clearing work.

Drafts live in browser storage, not an account or server. Observed intervening writes from another tab are detected and a warning is shown rather than silently overwriting the saved copy. The check is best-effort and is not atomic synchronization; avoid editing the same project simultaneously in multiple tabs. If storage is full, unavailable, or an intervening write is detected, export the current session before reloading. Invalid stored data is preserved unless the learner explicitly confirms reset or restoration. Clear this project removes only its work; the ordinary course reset preserves submissions. Do not store real confidential records.


## B-P1: Catalogue and inventory briefing

**Level:** Beginner

**Before you begin:** B1 to B3, B7

An inventory supervisor needs an understandable picture of the catalogue and stock exposure.

### Tasks

1. List active products and price extremes, preserving ties.
2. Count products by category and calculate stock totals per store.
3. Identify low-stock combinations and separate zero stock from low stock.

### What to submit

- Three SQL files or one annotated script.
- A table of product counts and low-stock combinations.
- A short explanation of NULL and zero stock.

### Check your work

- Check that category counts add up to the catalogue total.
- Compare the sum of stock by store with the overall stock total.
- Include all products tied for a price extreme.

### Marks (10)

- Correct selection and boundaries: 3
- Counts and totals: 3
- Tie and missing-value handling: 2
- Readable explanation: 2

## B-P2: Customer registration review

**Level:** Beginner

**Before you begin:** B1 to B3, B5 to B6

The customer team wants a basic profile without exposing unnecessary individual information.

### Tasks

1. Count customers by segment and region, keeping an unknown-region category.
2. Count registrations by year and month.
3. Report known and unknown region counts and explain why they differ from zero.

### What to submit

- Registration summaries by month, region and segment.
- A short briefing and your annotated SQL.

### Check your work

- Check that segment counts add up to the total number of customers.
- Count customers with unknown regions separately.
- Use the start of the next period as the exclusive upper date bound.

### Marks (10)

- Filters and date boundaries: 3
- Grouping and reconciliation: 4
- NULL treatment: 2
- Clarity: 1

## B-P3: Support desk workload

**Level:** Beginner

**Before you begin:** B2 to B3, B5 to B7

A support manager wants to understand ticket demand and current workload.

### Tasks

1. Count tickets by topic and priority.
2. Separate open and closed tickets. Report unrated closed tickets.
3. Calculate average ratings only for rated tickets and count the denominator.

### What to submit

- A workload table, SQL and an explanation of which tickets enter the average rating.

### Check your work

- Open and closed counts must add up to all tickets.
- Rated closed tickets cannot outnumber closed tickets.
- Leave missing ratings out of the average.

### Marks (10)

- Conditional counts: 4
- Ratings and missing data: 3
- Checks: 2
- Presentation: 1

## B-P4: Procurement status register

**Level:** Beginner

**Before you begin:** B1 to B3, B5, B7

A buyer needs a basic overview of purchase order status and delivery dates.

### Tasks

1. List open purchase order headers.
2. Count received, open and cancelled orders by supplier.
3. Identify late received orders and group the count by supplier.

### What to submit

- A SQL script, status summary and list of late orders.
- Explain which dates you used.

### Check your work

- Check status counts against purchase_orders.
- A late received order must have a receipt date after its expected date.

### Marks (10)

- Correct filters: 3
- Date comparisons: 3
- Aggregation: 3
- Explanation: 1

## B-P5: Digital activity snapshot

**Level:** Beginner

**Before you begin:** B3, B4, B6, B7

A marketing analyst needs a simple report on website activity.

### Tasks

1. Count sessions by device and source.
2. Count anonymous versus identified sessions.
3. Count event types separately from sessions and explain why their totals differ.

### What to submit

- Session and event summaries with clear labels.
- Your SQL and a brief interpretation.

### Check your work

- Device counts and source counts must each add up to the number of sessions.
- Identified and anonymous visits must also add up to the session total.

### Marks (10)

- Correct grain: 4
- Counts and labels: 3
- Reconciliation: 2
- Explanation: 1

## I-P1: Retail performance review

**Level:** Intermediate

**Before you begin:** I1 to I3

A retail director wants comparable store and monthly sales indicators.

### Tasks

1. Calculate completed orders, distinct buyers, units and line revenue by store and month.
2. Find products never sold and customers without completed purchases.
3. Compare average order value across channels using order-level values.

### What to submit

- Your SQL with named query steps, a store and month report, and definitions for each metric.

### Check your work

- Check monthly revenue against overall completed revenue.
- Check that customers without orders are retained where required.
- Average order totals rather than line amounts.

### Marks (10)

- Joins and grain: 4
- Metric definitions: 3
- Missing groups: 2
- Explanation: 1

## I-P2: Supplier catalogue and purchasing analysis

**Level:** Intermediate

**Before you begin:** I1, I4, I7

The buying team wants to see sourcing choices and historical procurement spend.

### Tasks

1. Join products to their supplier offers, including product and supplier names.
2. Compute received procurement spend by supplier and category.
3. List open purchase quantities at store/product grain and identify products with the lowest supplier cost.

### What to submit

- Three SQL query stages, a procurement summary and a diagram of the table relationships.

### Check your work

- Check both supplier and product keys when matching offers.
- Count orders at header level.
- Compare spend with the independent total of purchase lines.

### Marks (10)

- Bridge joins: 4
- Spend and quantities: 3
- Integrity checks: 2
- Clarity: 1

## I-P3: Customer engagement overlap

**Level:** Intermediate

**Before you begin:** I3, I5 to I6

The CRM team wants to understand overlap between sales, support and identified web visitors.

### Tasks

1. Create distinct customer sets for completed purchases, support tickets and identified sessions.
2. Find shared, exclusive and combined sets using INTERSECT, EXCEPT and UNION.
3. Produce segment counts for at least two sets.

### What to submit

- SQL for the sets, a definition of each group and an overlap table.

### Check your work

- Exclude missing customer IDs from identified sets.
- An intersection cannot contain more customers than either set.
- Use distinct customer IDs before counting segments.

### Marks (10)

- Set correctness: 4
- Joins and grain: 3
- Checks: 2
- Explanation: 1

## I-P4: Campaign response analysis

**Level:** Intermediate

**Before you begin:** I2, I3, I6

The marketing team needs to compare response outcomes, not claim causal sales uplift.

### Tasks

1. Calculate contacts and respondents per campaign and channel.
2. Join campaign budgets after aggregating contacts.
3. List campaigns with above-average response rates, defining whether average is campaign-weighted or contact-weighted.

### What to submit

- Your SQL, a response-rate table and an explanation of the denominators.

### Check your work

- Responses cannot outnumber contacts.
- Do not multiply campaign budget by contact count.
- Handle a denominator of zero.

### Marks (10)

- Aggregation grain: 4
- Rates and costs: 3
- Missing values: 2
- Limitations: 1

## I-P5: Database quality profile

**Level:** Intermediate

**Before you begin:** I1, I7

The analytics team needs to decide whether the data can be used for reports.

### Tasks

1. Inspect primary and composite key uniqueness in five tables.
2. Check missing values, orphan relationships and chronological rules across customers, orders, returns, tickets and shipments.
3. Write a single summary table of rule names and exception counts using UNION ALL.

### What to submit

- A SQL profiling script and a register showing the rule, tested population, exception count and meaning.

### Check your work

- Test each rule separately and record zero exceptions as a result.
- Distinguish expected payment gaps from invalid records.

### Marks (10)

- Rule definitions: 3
- Correct checks: 4
- Reconciliation: 2
- Interpretation: 1

## A-P1: Order and payment audit

**Level:** Advanced

**Before you begin:** A3, M2 foundations

Finance needs a traceable difference between completed sales and settlement.

### Tasks

1. Reconcile order revenue to settled payments by order and store.
2. Calculate returned-unit rates by product.
3. Demonstrate direct line/payment fan-out and fix it with preaggregation.
4. Produce a ranked exception table.

### What to submit

- Reconciliation SQL, an exception register and before-and-after join counts.

### Check your work

- Calculate the totals independently.
- Exclude failed payments and retain orders with no settlement.
- Check line revenue against order revenue.

### Marks (15)

- Preaggregation: 5
- Reconciliation: 4
- Return rates: 3
- Explanation: 3

## A-P2: Calendar-based inventory activity

**Level:** Advanced

**Before you begin:** A2, A4 to A5

Operations needs a movement report that retains quiet days.

### Tasks

1. Construct a daily calendar spine for a chosen store and product.
2. Calculate signed net movements, rolling seven-day sales units and cumulative movements.
3. Identify highest movement days and month-to-month sale changes.

### What to submit

- Time-series SQL, a table showing calendar coverage and an explanation of stock snapshots and movements.

### Check your work

- The number of daily rows must equal the calendar length.
- Check the signed movement components against net change.
- Do not claim a closing stock balance without an opening balance.

### Marks (15)

- Calendar spine: 4
- Window frames: 4
- Reconciliation: 4
- Limitations: 3

## A-P3: Service and fulfilment review

**Level:** Advanced

**Before you begin:** A2, A4, A6

Customer operations needs a review of support resolution and delivery times.

### Tasks

1. Calculate closure rate and closed-ticket SLA by priority.
2. Calculate median duration and rank longest closed tickets.
3. Join dispatch and delivery events to report transit by store and flag undelivered dispatches.

### What to submit

- Service and fulfilment summaries, SQL and an explanation of which tickets and shipments enter each measure.

### Check your work

- Exclude open tickets from final resolution durations.
- Match delivery and dispatch for the same order.
- Do not treat an absent delivery as zero transit days.

### Marks (15)

- SLA definitions: 4
- Windows and median: 4
- Event joins: 4
- Interpretation: 3

## A-P4: Digital funnel analysis

**Level:** Advanced

**Before you begin:** I5, A7

A digital team needs session-level conversion without repeated-click inflation.

### Tasks

1. Aggregate event flags per session and calculate stages by device and source.
2. Measure checkout abandonment and repeated product views.
3. Compare monthly conversion rates and rank source performance with deterministic ties.

### What to submit

- Funnel SQL, a session-level stage table and definitions of each denominator.

### Check your work

- Stage counts cannot exceed session counts.
- Keep web Purchase events separate from retail order records.
- Check that repeated product views do not inflate the conversion count.

### Marks (15)

- Session grain: 5
- Rates and stage loss: 4
- Ranking and time: 3
- Checks: 3

## A-P5: Product and supplier ranking

**Level:** Advanced

**Before you begin:** A1, A4, I4

Category managers need stable comparisons that handle ties.

### Tasks

1. Rank product revenue within categories using RANK and DENSE_RANK.
2. Select three products per category with deterministic ROW_NUMBER.
3. Compare supplier price percentile rank by product and explain why ranks differ.

### What to submit

- The three ranking outputs, SQL and a small example showing tied values.

### Check your work

- Check the behaviour of each ranking function on ties.
- Calculate revenue before ranking.
- Compare supplier prices within the same product.

### Marks (15)

- Window partitioning: 5
- Tie handling: 4
- Metric grain: 3
- Explanation: 3

## M-P1: Customer lifecycle and financial exposure

**Level:** Mastery

**Before you begin:** M1 to M3

A business analyst needs a defensible customer lifecycle and settlement report.

### Tasks

1. Build first completed purchase cohorts and next-month retention with eligible cohorts.
2. Rank products and stores. Compute return-adjusted revenue and simplified margin.
3. Reconcile customer-level settlement exposure and report top 20 buyers.
4. Verify on a second seed and compare execution plans.

### What to submit

- An annotated SQL script, cohort matrix, financial tables and instructions for reproducing the results.

### Check your work

- Returning cohort members cannot outnumber original members.
- Returned quantities cannot exceed original sold quantities.
- Reconcile settlement and revenue independently and document the query plans.

### Marks (25)

- Cohorts: 5
- Multi-grain metrics: 7
- Window logic: 4
- Independent checks: 5
- Reproducibility: 4

## M-P2: Supplier reliability and replenishment scenario

**Level:** Mastery

**Before you begin:** M4, A5 to A6

A procurement lead wants to prioritise stock shortfalls and supplier reliability.

### Tasks

1. Calculate supplier on-time receipt rate and weighted historical costs.
2. Combine stock snapshot with open purchase units at composite grain.
3. Rank supplier reliability within region and identify remaining reorder exposure.
4. Evaluate a minimum-wholesale-cost scenario without calling it realised savings.

### What to submit

- A supplier scorecard, store and product shortfall register, SQL and planning assumptions.

### Check your work

- Check order counts against purchase headers and weighted costs against lines.
- Match stock and open supply using both store and product.
- Do not claim a reconciled stock balance without an opening quantity.

### Marks (25)

- Procurement metrics: 6
- Composite joins: 6
- Ranking and scenario: 5
- Checks: 5
- Limitations: 3

## M-P3: Behavioural lifecycle and campaign association

**Level:** Mastery

**Before you begin:** M5, M1, A7

Marketing needs observed customer behaviour and a careful interpretation of contacts.

### Tasks

1. Build ordered session funnels using earliest event positions.
2. Calculate identified visitor cohorts and repeat visits.
3. Count contacts with completed purchases within a 30-day window and compare campaign response rates.
4. Explain why contact association is not causal attribution.

### What to submit

- A session-level query, cohort and campaign tables, plus a note about the method and its limits.

### Check your work

- Verify the event order and count each contact once.
- Do not combine anonymous sessions into a single person.
- Compare the results using a second data seed.

### Marks (25)

- Event sequence: 6
- Cohort logic: 5
- Contact window: 5
- Checks: 5
- Limitations: 4

## M-P4: Historical price and service lifecycle

**Level:** Mastery

**Before you begin:** M6, A4, A6

An operations analyst needs to reconstruct facts as of particular dates.

### Tasks

1. Create price validity intervals and as-of joins to historical order dates.
2. Compare reference prices with recorded transaction prices without overwriting them.
3. Build monthly open-ticket backlogs and delivery-to-ticket windows.
4. Test interval boundaries and missing matches explicitly.

### What to submit

- Temporal queries, exception tables, an example timeline and boundary test cases.

### Check your work

- Select the latest price effective before or on the sale date.
- Check that validity intervals do not overlap.
- Count tickets open on each specified date without claiming that ticket timing proves causation.

### Marks (25)

- Temporal joins: 7
- Backlog and events: 6
- Boundary tests: 5
- Grain: 4
- Explanation: 3

## M-P5: Cross-engine analytical and integrity audit

**Level:** Mastery

**Before you begin:** M7, engineering guide

A data engineering team needs the same small audit to work across three SQL engines.

### Tasks

1. Implement order/line reconciliation, settlement exceptions and supplier catalogue checks.
2. Port at least five queries to PostgreSQL and SQL Server using engine-specific syntax where needed.
3. Compare indexed and unindexed execution plans on a larger dataset.
4. Document constraints, dialect differences, test inputs and independent checks.

### What to submit

- SQL scripts for the three engines, a result comparison, execution plans and setup instructions.

### Check your work

- Use the same seed when comparing results.
- Demonstrate the required constraints.
- Measure execution before making performance claims and document unsupported features.

### Marks (25)

- Correct audit metrics: 6
- Cross-engine equivalence: 6
- Plans and design: 5
- Testing: 5
- Documentation: 3
