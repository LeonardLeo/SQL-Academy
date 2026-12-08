# Chart Studio

Write a SQL query that supplies the data for a requested chart. The application draws the chart from your result. You are not being marked on the colour or style of the chart.

## How to practise

1. Choose a challenge and read the business question and required columns.
2. Inspect the target chart or hide it if you want to work from the description.
3. Write your SQL and choose Run & plot. This produces a chart from the visible dataset without recording a mark.
4. Choose Submit for score. The same query runs on the visible database and on a second database with a different seed and twice as many orders.
5. Read the breakdown and try again. The history keeps your attempts in this browser. Opening the reference answer makes later attempts assisted.

## Marking

| Criterion | Marks |
| --- | ---: |
| Correct number of output columns | 10 |
| Visible database: matching categories | 10 |
| Visible database: matching values | 25 |
| Visible database: category order | 5 |
| Second database: matching categories | 10 |
| Second database: matching values | 35 |
| Second database: category order | 5 |
| **Total** | **100** |

Category and value marks are proportional to matches. Extra and missing rows reduce those marks. Values are compared against their category, not just against an unrelated list of numbers. Column aliases may differ. The numeric comparison uses the same six-decimal normalisation as ordinary assessment. A perfect score requires an exact ordered match on both datasets. All 20 reference charts differ between the two assessment datasets. A hard-coded copy of the visible chart therefore cannot earn full marks. These checks still cannot prove a query is correct for all possible data.

Scores are for local practice. They are not tamper-resistant examination records. The answer checker accepts read-only queries with up to 100 rows. Charts display up to 60 rows with finite numeric values. Results that cannot be plotted are returned as a table. Use the other practice workspace for larger result sets. Chart Studio does not execute PostgreSQL or SQL Server queries.

## Challenges

### V-B1: Orders by sales channel

**Level:** Beginner

The sales team wants a bar chart showing how many orders came through each channel, regardless of status. Return channel and order count, sorted by channel.

**Output:** Channel, Orders.

### V-B2: Customer registrations by year

**Level:** Beginner

Plot the number of customers who joined in each calendar year. Return the four-character year and number of customers in chronological order.

**Output:** Year, Customers.

### V-B3: Higher-priced products by category

**Level:** Beginner

Show how many products in each category have a list price of at least 15,000 cents. Return category ID and product count in ascending category ID order.

**Output:** Category ID, Products.

### V-B4: Support tickets by priority

**Level:** Beginner

Show the number of support tickets for each priority. Count all tickets and sort the priority names alphabetically.

**Output:** Priority, Tickets.

### V-B5: Website visits by device

**Level:** Beginner

Compare the number of web sessions on each device. Return device and session count in alphabetical device order.

**Output:** Device, Sessions.

### V-I1: Revenue by product category

**Level:** Intermediate

The commercial team needs total completed-order revenue by category after discounts and before returns. Return category name and revenue in currency units, rounded to two decimals. Sort by category name.

**Output:** Category, Revenue.

### V-I2: Monthly registrations

**Level:** Intermediate

Build a line chart showing new customer registrations by month from January 2024 through December 2024, including zero months. Return YYYY-MM and count in chronological order.

**Output:** Month, Customers.

### V-I3: Procurement status by supplier

**Level:** Intermediate

Compare received and open purchase orders for suppliers 1 through 8. Return supplier ID, received count and open count in ascending supplier ID order. Keep suppliers with no matching orders.

**Output:** Supplier ID, Received, Open.

### V-I4: Known and anonymous visits

**Level:** Intermediate

Show identified and anonymous web sessions by source. Return source, identified count and anonymous count. Sort by source.

**Output:** Source, Identified, Anonymous.

### V-I5: Campaign response rate

**Level:** Intermediate

Compare response rates for campaigns 1 through 10. Return campaign ID and percentage of contacts responding, rounded to two decimal places. Sort by campaign ID.

**Output:** Campaign ID, Response %.

### V-A1: Daily sales and seven-day average

**Level:** Advanced

Plot completed-order counts and their trailing seven-day average for every day in March 2025. Include quiet days and use the six preceding February days for the first window. Return date, daily count and average rounded to two decimals. Sort by date.

**Output:** Date, Orders, 7-day average.

### V-A2: Session conversion funnel

**Level:** Advanced

Show the number of sessions containing a Product view, Add to cart, Checkout or Purchase event. Count each session at most once per stage. Display stages in that order, regardless of the sequence of events within a session. Return stage label and session count.

**Output:** Stage, Sessions.

### V-A3: Support SLA by topic

**Level:** Advanced

Compare closed tickets resolved within three days with closed tickets taking longer. Return topic, within-target count and late count, in alphabetical order. Do not include open tickets.

**Output:** Topic, Within 3 days, Over 3 days.

### V-A4: Supplier lead time versus spend

**Level:** Advanced

Make a scatter plot with one point per supplier who has received purchase orders. Return supplier ID, mean elapsed receipt days rounded to two decimals and total received procurement spend in currency units rounded to two decimals. Sort by supplier ID.

**Output:** Supplier ID, Mean receipt days, Spend.

### V-A5: Stock movement by month

**Level:** Advanced

Chart positive received units and positive sold units by month for store 1 in 2025. Include all twelve calendar months. Return month, received units and sold units. Sort by month.

**Output:** Month, Received units, Sold units.

### V-M1: First-purchase cohort retention

**Level:** Mastery

Create a line chart of next-month retention for completed-order customer cohorts whose first purchase occurred in 2024. Include cohorts with no returning customers. Return first purchase month and next-month retention percentage rounded to two decimals. Sort chronologically.

**Output:** Cohort month, Retention %.

### V-M2: Settlement exposure by store

**Level:** Mastery

Compare completed-order revenue and settled payments by store, in currency units rounded to two decimals. Keep completed orders with no settled payments. Return store ID, revenue and settled amount sorted by store ID.

**Output:** Store ID, Revenue, Settled.

### V-M3: Historical support backlog

**Level:** Mastery

Plot how many tickets were open on the last day of every month in 2025. A ticket counts when opened on or before month end and not closed by that date. Return YYYY-MM and count sorted chronologically.

**Output:** Month, Open tickets.

### V-M4: Procurement coverage at store level

**Level:** Mastery

Show total stock and units on open purchase orders for each store. Do not count stock multiple times when joining purchase lines. Return store ID, stock units and open units sorted by store ID.

**Output:** Store ID, Current stock, Open supply.

### V-M5: Supplier spend concentration

**Level:** Mastery

Show the cumulative percentage of received procurement spend as suppliers are added from largest to smallest spend. Return supplier ID and cumulative percentage rounded to two decimals, sorted by spend descending and ID ascending for ties.

**Output:** Supplier ID (spend rank), Cumulative spend %.
