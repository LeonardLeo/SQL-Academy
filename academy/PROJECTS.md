# Independent practice projects

These assignments are intentionally open-ended. They are not automatically graded. Use the course database and submit SQL, results and a short explanation of grain, assumptions and limitations. Do not invent business findings.

## Beginner: catalogue and inventory briefing
1. List active products, identify the highest and lowest catalogue prices (including ties), and count products by category.
2. Identify low-stock combinations and count them by store.
3. Explain NULL versus zero, filter boundaries and the difference between stock and sold units.
**Assessment (10 marks):** correct filters (3), aggregation (3), tie handling (2), readable output (2).

## Intermediate: retail performance review
1. Produce completed orders, distinct buyers, units and line revenue by store and month.
2. Identify products that never appear in order lines and customers without completed purchases.
3. Compare average order values across channels and explain the order-grain denominator.
**Assessment (10 marks):** joins and grain (4), correct metrics (3), missing groups (2), explanation (1).

## Advanced: order and payment audit
1. Reconcile completed revenue to settled payments by order and store.
2. Calculate return rates by product using returned units / completed units.
3. Use a calendar spine to compare daily activity and seven-day moving counts.
4. Demonstrate a direct lines-to-payments join that multiplies rows, then correct it.
**Assessment (15 marks):** independent aggregation (5), reconciliation (4), time series (3), explanation of fan-out and missing values (3).

## Mastery: customer lifecycle and financial exposure
1. Construct first-purchase cohorts and next-month retention. Define follow-up eligibility.
2. Rank products within categories by completed net revenue and identify top stores monthly.
3. Produce revenue after returns and simplified gross margin after returns by category.
4. Reconcile customer-level settlement and revenue; present the top 20 buyers with exposure.
5. Export a second seeded database and verify totals independently. Include at least two edge-case checks, an EXPLAIN QUERY PLAN comparison and a discussion of index trade-offs.
**Assessment (25 marks):** correct cohort definition (5), multi-grain metrics (7), window and ranking correctness (4), reconciliation and independent checks (5), explanation and reproducibility (4).

The course supplies synthetic records, not commercial data. A grade on this rubric indicates performance on these tasks, not a professional certification.
