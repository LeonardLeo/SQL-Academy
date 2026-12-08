# Independent SQL projects

Complete these after the relevant lessons. Each assignment is an open-ended student deliverable, not an automatically graded query. Use synthetic data, cite your metric definitions, and include executable SQL. Marks assess the work submitted, not a professional certification.

## B-P1 · Beginner: Catalogue and inventory briefing

**Prerequisites:** B1–B3, B7

An inventory supervisor needs an understandable picture of the catalogue and stock exposure.

### Tasks

1. List active products and price extremes, preserving ties.
2. Count products by category and calculate stock totals per store.
3. Identify low-stock combinations and separate zero stock from low stock.

### Deliverables

- Three SQL files or one annotated script; a table of counts and low-stock flags; a short note on NULL versus zero.

### Verification

- Check category totals add to the full catalogue; compare store stock totals to the global sum; use a tie-aware query.

### Assessment (10 marks)

- Correct selection and boundaries: 3
- Counts and totals: 3
- Tie and missing-value handling: 2
- Readable explanation: 2

## B-P2 · Beginner: Customer registration review

**Prerequisites:** B1–B3, B5–B6

The customer team wants a basic profile without exposing unnecessary individual information.

### Tasks

1. Count customers by segment and region, keeping an unknown-region category.
2. Count registrations by year and month.
3. Report known and unknown region counts and explain why they differ from zero.

### Deliverables

- Grouped registration tables; a two-paragraph briefing; annotated SQL.

### Verification

- Reconcile all segment counts to customer count; verify unknown count independently; use half-open date ranges.

### Assessment (10 marks)

- Filters and date boundaries: 3
- Grouping and reconciliation: 4
- NULL treatment: 2
- Clarity: 1

## B-P3 · Beginner: Support desk workload

**Prerequisites:** B2–B3, B5–B7

A support manager wants to understand ticket demand and current workload.

### Tasks

1. Count tickets by topic and priority.
2. Separate open and closed tickets; report unrated closed tickets.
3. Calculate average ratings only for rated tickets and count the denominator.

### Deliverables

- Workload table and SQL; one explanation of the rating denominator.

### Verification

- Open + closed must equal total; rated closed tickets cannot exceed closed tickets; missing ratings must not become zero.

### Assessment (10 marks)

- Conditional counts: 4
- Ratings and missing data: 3
- Checks: 2
- Presentation: 1

## B-P4 · Beginner: Procurement status register

**Prerequisites:** B1–B3, B5, B7

A buyer needs a basic overview of purchase order status and delivery dates.

### Tasks

1. List open purchase order headers.
2. Count received, open and cancelled orders by supplier.
3. Identify late received orders and group the count by supplier.

### Deliverables

- SQL script; status table; late-order list; explain the selected date fields.

### Verification

- Status counts reconcile to purchase_orders; late records have a received date after expected_on.

### Assessment (10 marks)

- Correct filters: 3
- Date comparisons: 3
- Aggregation: 3
- Explanation: 1

## B-P5 · Beginner: Digital activity snapshot

**Prerequisites:** B3, B4, B6, B7

A marketing analyst needs a simple report on website activity.

### Tasks

1. Count sessions by device and source.
2. Count anonymous versus identified sessions.
3. Count event types separately from sessions and explain why their totals differ.

### Deliverables

- Session and event summaries with clear labels; SQL and a one-paragraph interpretation.

### Verification

- Session device counts and source counts each sum to session total; anonymous plus identified equals all sessions.

### Assessment (10 marks)

- Correct grain: 4
- Counts and labels: 3
- Reconciliation: 2
- Explanation: 1

## I-P1 · Intermediate: Retail performance review

**Prerequisites:** I1–I3

A retail director wants comparable store and monthly sales indicators.

### Tasks

1. Calculate completed orders, distinct buyers, units and line revenue by store and month.
2. Find products never sold and customers without completed purchases.
3. Compare average order value across channels using order-level values.

### Deliverables

- SQL with staged CTEs; a store-month report; metric dictionary.

### Verification

- Reconcile monthly revenue to global completed revenue; test customers without orders; do not average raw lines.

### Assessment (10 marks)

- Joins and grain: 4
- Metric definitions: 3
- Missing groups: 2
- Explanation: 1

## I-P2 · Intermediate: Supplier catalogue and purchasing analysis

**Prerequisites:** I1, I4, I7

The buying team wants to see sourcing choices and historical procurement spend.

### Tasks

1. Join products to their supplier offers, including product and supplier names.
2. Compute received procurement spend by supplier and category.
3. List open purchase quantities at store/product grain and identify products with the lowest supplier cost.

### Deliverables

- Three query stages; procurement summary; annotated relationship diagram.

### Verification

- Check supplier/product composite keys; ensure order counts are not line counts; reconcile line spend.

### Assessment (10 marks)

- Bridge joins: 4
- Spend and quantities: 3
- Integrity checks: 2
- Clarity: 1

## I-P3 · Intermediate: Customer engagement overlap

**Prerequisites:** I3, I5–I6

The CRM team wants to understand overlap between sales, support and identified web visitors.

### Tasks

1. Create distinct customer sets for completed purchases, support tickets and identified sessions.
2. Find shared, exclusive and combined sets using INTERSECT, EXCEPT and UNION.
3. Produce segment counts for at least two sets.

### Deliverables

- Set-operation SQL; set definitions and overlap table.

### Verification

- No NULL customer IDs in identified sets; intersections cannot exceed either set; use distinct keys before segment aggregation.

### Assessment (10 marks)

- Set correctness: 4
- Joins and grain: 3
- Checks: 2
- Explanation: 1

## I-P4 · Intermediate: Campaign response analysis

**Prerequisites:** I2, I3, I6

The marketing team needs to compare response outcomes, not claim causal sales uplift.

### Tasks

1. Calculate contacts and respondents per campaign and channel.
2. Join campaign budgets after aggregating contacts.
3. List campaigns with above-average response rates, defining whether average is campaign-weighted or contact-weighted.

### Deliverables

- SQL, response-rate table and a brief discussion of denominators and limitations.

### Verification

- Check response counts do not exceed contacts; do not multiply budget by contact count; handle zero denominators.

### Assessment (10 marks)

- Aggregation grain: 4
- Rates and costs: 3
- Missing values: 2
- Limitations: 1

## I-P5 · Intermediate: Database quality profile

**Prerequisites:** I1, I7

The analytics team needs to decide whether the data can be used for reports.

### Tasks

1. Inspect primary and composite key uniqueness in five tables.
2. Check missing values, orphan relationships and chronological rules across customers, orders, returns, tickets and shipments.
3. Write a single summary table of rule names and exception counts using UNION ALL.

### Deliverables

- SQL profiling script; quality register with rule, population, exception count and interpretation.

### Verification

- Validate each rule separately; zero exceptions are recorded; distinguish deliberate payment gaps from invalid data.

### Assessment (10 marks)

- Rule definitions: 3
- Correct checks: 4
- Reconciliation: 2
- Interpretation: 1

## A-P1 · Advanced: Order and payment audit

**Prerequisites:** A3, M2 foundations

Finance needs a traceable difference between completed sales and settlement.

### Tasks

1. Reconcile order revenue to settled payments by order and store.
2. Calculate returned-unit rates by product.
3. Demonstrate direct line/payment fan-out and fix it with preaggregation.
4. Produce a ranked exception table.

### Deliverables

- Reconciliation SQL; exception register; note showing join row counts before and after.

### Verification

- Verify totals independently; failed payments excluded; preserve zero-payment orders; prove line and order totals agree.

### Assessment (15 marks)

- Preaggregation: 5
- Reconciliation: 4
- Return rates: 3
- Explanation: 3

## A-P2 · Advanced: Calendar-based inventory activity

**Prerequisites:** A2, A4–A5

Operations needs a movement report that retains quiet days.

### Tasks

1. Construct a daily calendar spine for a chosen store and product.
2. Calculate signed net movements, rolling seven-day sales units and cumulative movements.
3. Identify highest movement days and month-to-month sale changes.

### Deliverables

- Time-series SQL; calendar coverage table; note distinguishing snapshot stock from movement totals.

### Verification

- Daily date count equals calendar length; reconcile signed movement components; no claim of closing stock without opening balance.

### Assessment (15 marks)

- Calendar spine: 4
- Window frames: 4
- Reconciliation: 4
- Limitations: 3

## A-P3 · Advanced: Service and fulfilment review

**Prerequisites:** A2, A4, A6

Customer operations needs a review of support resolution and delivery times.

### Tasks

1. Calculate closure rate and closed-ticket SLA by priority.
2. Calculate median duration and rank longest closed tickets.
3. Join dispatch and delivery events to report transit by store and flag undelivered dispatches.

### Deliverables

- SLA and fulfilment tables; SQL; explanation of censoring and denominators.

### Verification

- Open tickets excluded from closed durations; delivery events matched to dispatch by order; missing delivery not treated as zero days.

### Assessment (15 marks)

- SLA definitions: 4
- Windows and median: 4
- Event joins: 4
- Interpretation: 3

## A-P4 · Advanced: Digital funnel analysis

**Prerequisites:** I5, A7

A digital team needs session-level conversion without repeated-click inflation.

### Tasks

1. Aggregate event flags per session and calculate stages by device and source.
2. Measure checkout abandonment and repeated product views.
3. Compare monthly conversion rates and rank source performance with deterministic ties.

### Deliverables

- Funnel SQL; session-level stage table; denominator definitions.

### Verification

- Stage counts cannot exceed sessions; distinguish event Purchase from retail orders; check duplicate views do not inflate conversion.

### Assessment (15 marks)

- Session grain: 5
- Rates and stage loss: 4
- Ranking and time: 3
- Checks: 3

## A-P5 · Advanced: Product and supplier ranking

**Prerequisites:** A1, A4, I4

Category managers need stable comparisons that handle ties.

### Tasks

1. Rank product revenue within categories using RANK and DENSE_RANK.
2. Select three products per category with deterministic ROW_NUMBER.
3. Compare supplier price percentile rank by product and explain why ranks differ.

### Deliverables

- Three rank outputs; SQL; tie-case demonstration on a small fixture.

### Verification

- Verify rank semantics with tied data; aggregate revenue first; avoid comparing supplier prices across different products.

### Assessment (15 marks)

- Window partitioning: 5
- Tie handling: 4
- Metric grain: 3
- Explanation: 3

## M-P1 · Mastery: Customer lifecycle and financial exposure

**Prerequisites:** M1–M3

A business analyst needs a defensible customer lifecycle and settlement report.

### Tasks

1. Build first completed purchase cohorts and next-month retention with eligible cohorts.
2. Rank products and stores; compute return-adjusted revenue and simplified margin.
3. Reconcile customer-level settlement exposure and report top 20 buyers.
4. Verify on a second seed and compare execution plans.

### Deliverables

- Annotated SQL pipeline; cohort matrix; financial tables; reproducibility notes.

### Verification

- Cohort numerators do not exceed denominators; returned quantity respects original sales; settlement and revenue reconcile independently; document query plans.

### Assessment (25 marks)

- Cohorts: 5
- Multi-grain metrics: 7
- Window logic: 4
- Independent checks: 5
- Reproducibility: 4

## M-P2 · Mastery: Supplier reliability and replenishment scenario

**Prerequisites:** M4, A5–A6

A procurement lead wants to prioritise stock shortfalls and supplier reliability.

### Tasks

1. Calculate supplier on-time receipt rate and weighted historical costs.
2. Combine stock snapshot with open purchase units at composite grain.
3. Rank supplier reliability within region and identify remaining reorder exposure.
4. Evaluate a minimum-wholesale-cost scenario without calling it realised savings.

### Deliverables

- Supplier scorecard; store/product exception register; SQL and scenario assumptions.

### Verification

- Verify order counts against headers; weighted costs from lines; stock plus open supply joined by both keys; no reconciliation claim without opening balance.

### Assessment (25 marks)

- Procurement metrics: 6
- Composite joins: 6
- Ranking and scenario: 5
- Checks: 5
- Limitations: 3

## M-P3 · Mastery: Behavioural lifecycle and campaign association

**Prerequisites:** M5, M1, A7

Marketing needs observed customer behaviour and a careful interpretation of contacts.

### Tasks

1. Build ordered session funnels using earliest event positions.
2. Calculate identified visitor cohorts and repeat visits.
3. Count contacts with completed purchases within a 30-day window and compare campaign response rates.
4. Explain why contact association is not causal attribution.

### Deliverables

- Session-grain pipeline; cohort and campaign tables; methodology and bias note.

### Verification

- Check stage order; avoid treating anonymous visits as one customer; count each contact once; compare results on a second seed.

### Assessment (25 marks)

- Event sequence: 6
- Cohort logic: 5
- Contact window: 5
- Checks: 5
- Limitations: 4

## M-P4 · Mastery: Historical price and service lifecycle

**Prerequisites:** M6, A4, A6

An operations analyst needs to reconstruct facts as of particular dates.

### Tasks

1. Create price validity intervals and as-of joins to historical order dates.
2. Compare reference prices with recorded transaction prices without overwriting them.
3. Build monthly open-ticket backlogs and delivery-to-ticket windows.
4. Test interval boundaries and missing matches explicitly.

### Deliverables

- Temporal SQL; exception tables; example timeline and test cases.

### Verification

- Latest price before sale; no overlapping intervals; count tickets open at each historical date; no causal claim from ticket timing.

### Assessment (25 marks)

- Temporal joins: 7
- Backlog and events: 6
- Boundary tests: 5
- Grain: 4
- Explanation: 3

## M-P5 · Mastery: Cross-engine analytical and integrity audit

**Prerequisites:** M7, engineering guide

A data engineering team needs the same small audit to work across three SQL engines.

### Tasks

1. Implement order/line reconciliation, settlement exceptions and supplier catalogue checks.
2. Port at least five queries to PostgreSQL and SQL Server using engine-specific syntax where needed.
3. Compare indexed and unindexed execution plans on a larger dataset.
4. Document constraints, dialect differences, test inputs and independent checks.

### Deliverables

- Three engine scripts; result comparison; plan evidence; reproducible setup instructions.

### Verification

- Compare equivalent results across engines on the same seed; demonstrate constraints; no benchmark claim without measured execution; document unsupported features.

### Assessment (25 marks)

- Correct audit metrics: 6
- Cross-engine equivalence: 6
- Plans and design: 5
- Testing: 5
- Documentation: 3
