# Synthetic Data Generation Specification

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines how the synthetic ERG retail dataset will be generated.

The goal is not to create purely random records.

The generated data must contain realistic and documented business relationships that support:

- SQL analytics
- Excel analysis
- Python EDA
- Statistical testing
- A/B testing
- Customer segmentation
- Machine learning
- Forecasting
- Power BI
- Streamlit
- Business recommendations

All generated data is fictional.


# 2. Generation Architecture

The primary data pipeline is:

Python
→ Generate DataFrames
→ Validate Data
→ Load Directly to SQL Server

Optional:

Python
→ CSV Export

CSV files are not required for SQL Server ingestion.


# 3. Reproducibility

The generator must use a fixed random seed.

Default:

RANDOM_SEED = 42

Primary libraries:

- NumPy
- pandas
- Faker

The same:

- Code
- Configuration
- Random seed

should reproduce the same dataset.


# 4. Historical Period

Planned transaction history:

2022-01-01
through
2025-12-31

This provides four complete years of historical data.

The period supports:

- YoY analysis
- Cohort analysis
- Retention
- Seasonality
- Forecasting
- Customer lifecycle analysis


# 5. Dataset Scale Profiles

Three generation modes should be supported.


## Development

Used while writing and testing code.

Approximate targets:

Customers: 5,000

Products: 500

Orders: 30,000–50,000


## Standard

Used for normal analysis.

Approximate targets:

Customers: 30,000

Products: 2,000

Orders: 250,000–400,000


## Portfolio

Final large dataset.

Approximate targets:

Customers: 100,000+

Products: 3,000–5,000

Orders: 750,000–1,000,000+

Order Items:

Approximately 2–4 million rows depending on basket size.

Inventory snapshots may contain several million rows.

Exact row counts may vary because business behavior is probabilistic.


# 6. UAE Geography

The synthetic company operates across all seven emirates:

- Dubai
- Abu Dhabi
- Sharjah
- Ajman
- Ras Al Khaimah
- Fujairah
- Umm Al Quwain

Sales and customer distributions should not be equal across emirates.

Larger commercial markets should generally produce greater transaction volume.

Example starting distribution:

Dubai: 38%

Abu Dhabi: 27%

Sharjah: 16%

Ajman: 7%

Ras Al Khaimah: 5%

Fujairah: 4%

Umm Al Quwain: 3%

These values are generation assumptions, not real market statistics.


# 7. Stores

Target:

Approximately 60–80 physical stores.

Store counts should vary by emirate.

Example:

Dubai: 22

Abu Dhabi: 18

Sharjah: 12

Ajman: 7

Ras Al Khaimah: 5

Fujairah: 4

Umm Al Quwain: 2

Total:

70 stores

Store types:

- Mall
- High Street
- Community

Stores should differ in:

- Transaction volume
- Product mix
- Average order value
- Customer mix
- Size
- Growth pattern

Not every store should perform equally.


# 8. Sales Channels

Two primary channels:

- Physical Store
- E-commerce

Starting order mix:

Physical Store:

Approximately 65%

E-commerce:

Approximately 35%

E-commerce share should gradually increase over time.

Example behavior:

2022:
~25–30%

2025:
~40–45%

This creates a deliberate omnichannel growth pattern.


# 9. Product Hierarchy

Product hierarchy:

Department
→ Category
→ Subcategory
→ Brand
→ Product / SKU

Departments:

1. Electronics
2. Fashion
3. Beauty & Personal Care
4. Home & Kitchen
5. Sports & Fitness
6. Toys & Kids
7. Grocery & Essentials

Products should not be distributed equally across departments.


# 10. Department Economics

Each department should have different business characteristics.


## Electronics

Characteristics:

- High average price
- Moderate margins
- Lower purchase frequency
- Strong promotional periods
- Defect-related returns possible


## Fashion

Characteristics:

- Medium prices
- Higher gross margins
- High promotional activity
- Higher return rates
- Size/Fit is an important return reason


## Beauty & Personal Care

Characteristics:

- Medium-to-high margins
- Strong repeat behavior
- Brand sensitivity
- Promotion response


## Home & Kitchen

Characteristics:

- Broad price distribution
- Medium purchase frequency
- Stable demand


## Sports & Fitness

Characteristics:

- Moderate seasonality
- Medium margins
- Lifestyle-driven purchasing


## Toys & Kids

Characteristics:

- Strong seasonal peaks
- Gift-related purchases
- Higher Q4 demand


## Grocery & Essentials

Characteristics:

- Lower unit prices
- Higher purchase frequency
- Lower margins
- Larger unit quantities


# 11. Brands

Target:

Approximately 150–250 synthetic brands.

Brand tiers:

- Value
- Mid-Market
- Premium

Premium brands should generally have:

- Higher prices
- Different customer profiles
- Lower discount sensitivity

Value brands should generally have:

- Lower prices
- Higher price sensitivity
- Higher unit volume


# 12. Product Pricing

Prices must depend on department and brand tier.

Do not generate one universal random price distribution.

Example conceptual ranges:

Grocery:

5–200 AED

Beauty:

15–1,000 AED

Fashion:

30–2,500 AED

Sports:

30–4,000 AED

Home & Kitchen:

20–8,000 AED

Toys:

15–2,000 AED

Electronics:

50–15,000+ AED

Outliers may occur but should be controlled.


# 13. Product Cost & Margin

Product cost should be generated from target margin behavior.

Conceptual relationship:

Cost < Selling Price

Typical margin profiles should differ by department.

For example:

Electronics:
Lower percentage margin

Fashion / Beauty:
Higher percentage margin

Grocery:
Lower margin but higher purchase frequency

Costs should also vary by supplier.


# 14. Customers

Portfolio target:

100,000+ synthetic customers.

Customer attributes may include:

- Age
- Gender
- Emirate
- Preferred language
- Acquisition channel
- Join date
- Loyalty membership

Personally identifiable records are entirely synthetic.


# 15. Customer Behavioral Profiles

Customers should not purchase with equal probability.

Internally, the generator may assign latent behavioral profiles such as:

- Low Frequency / Low Value
- Low Frequency / High Value
- High Frequency / Medium Value
- Loyal High Value
- Discount Sensitive
- Premium Customer

These hidden generation profiles do not have to be exposed directly in the final customer table.

Their purpose is to create realistic behavior that can later be rediscovered analytically.


# 16. Customer Purchase Frequency

Purchase frequency should be skewed.

Most customers:

Low-to-moderate number of orders.

Smaller customer group:

Frequent purchasers.

Very small group:

Extremely valuable / frequent customers.

This supports:

- RFM
- Pareto analysis
- Segmentation
- Customer value analysis


# 17. Customer Acquisition

Acquisition channels may include:

- Organic Search
- Paid Search
- Social Media
- Referral
- In-Store
- Email
- Affiliate

Acquisition mix should change over time.

Online acquisition should become relatively more important as e-commerce grows.


# 18. Loyalty Program

Not every customer is a loyalty member.

Suggested membership:

Approximately 35–50% of customers.

Loyalty members should have, on average:

- Higher purchase frequency
- Better retention
- Slightly larger total customer value

The effect must not be deterministic.


# 19. Orders

Orders must depend on:

- Customer behavior
- Date
- Channel
- Seasonality
- Store availability
- Product demand

Orders should not be distributed uniformly across dates.


# 20. Basket Size

Order item counts should vary.

Example conceptual distribution:

1 item:
Common

2–3 items:
Very common

4–6 items:
Less common

7+:
Possible but increasingly rare

Grocery baskets may contain more units/items.

Electronics orders may contain fewer products with higher value.


# 21. Channel-Specific Behavior

Physical-store customers may show:

- Lower returns
- Immediate product receipt
- Store-specific product availability

E-commerce customers may show:

- Higher return probability
- Delivery requirements
- Greater campaign attribution
- Different payment-method mix

These are synthetic modeling assumptions.


# 22. Sales Growth

The company should show moderate long-term growth.

Example baseline annual trend:

2022 → baseline

2023 → positive growth

2024 → positive but variable growth

2025 → continued growth

Growth should not be identical across:

- Channels
- Emirates
- Stores
- Departments

Some stores/categories should decline despite overall company growth.


# 23. Seasonality

The data should contain controlled seasonal patterns.

Potential synthetic effects include:

- Ramadan-related demand changes
- Eid shopping periods
- Back-to-school
- November promotional activity
- UAE National Day period
- Year-end / holiday shopping

Important:

Dates for lunar-calendar events such as Ramadan and Eid must use the correct date range for each generated year rather than a fixed Gregorian date.


# 24. Weekly Patterns

Sales should vary by day of week.

Weekend and weekday behavior may differ by:

- Store type
- Channel
- Department

The pattern should be noticeable but not extreme.


# 25. Promotions

Promotions should include:

- Percentage Discount
- Fixed Discount
- Bundle
- Seasonal
- Loyalty

Promotion probability should depend on:

- Time
- Product/category
- Customer profile
- Campaign period

Promotion usage should not be randomly independent of customer and product behavior.


# 26. Discount Behavior

Discount rates may commonly include:

- 0%
- 5%
- 10%
- 15%
- 20%
- 25%
- 30%+

Most transactions should not receive extreme discounts.

Embedded relationship:

Moderate discounts
→ generally higher purchase probability / quantity

Large discounts
→ stronger revenue volume but lower margin

This relationship should contain random noise.


# 27. Marketing Campaigns

Campaign types:

- Acquisition
- Retention
- Reactivation
- Brand
- Promotional
- A/B Test

Campaigns should differ in:

- Target audience
- Reach
- Cost
- Conversion probability
- Revenue impact


# 28. Simulated A/B Experiment

At least one controlled synthetic experiment must be generated.

Example:

Business Question:

Does a targeted promotional message improve conversion?

Groups:

Control

Treatment

Assignment should be randomized among eligible customers.

Example underlying effect:

Control conversion:
~8%

Treatment conversion:
~9%

This represents an approximate:

1 percentage-point absolute lift.

The exact observed result should emerge from generated samples.

The statistical analysis must not hard-code the final conclusion.


# 29. Returns

Return probability must depend on business characteristics.

Potential drivers:

- Department
- Product
- Channel
- Discount
- Delivery experience