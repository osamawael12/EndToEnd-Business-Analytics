# Stakeholders & Business Questions

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the key business questions that the Emirates Retail Group analytics solution must answer.

These questions translate the approved business requirements into specific analytical problems.

They will later be mapped to:

- KPIs
- Required data fields
- Database entities
- SQL analyses
- Statistical analyses
- Machine learning use cases
- Power BI pages
- Streamlit applications
- Management recommendations


# 2. CEO / Executive Management

The executive team needs a high-level view of overall company performance, growth, risks, and opportunities.

## Performance

- What is total gross revenue?
- What is total net revenue?
- What is total gross profit?
- What is the overall gross margin?
- How many orders were completed?
- How many units were sold?
- How many customers purchased?
- What is the average order value?

## Growth

- How is revenue changing month over month?
- How is revenue changing year over year?
- How is profit changing over time?
- Is margin improving or declining?
- Which business areas are growing fastest?
- Which business areas are declining?

## Performance Drivers

- Which emirates contribute most to revenue?
- Which emirates contribute most to profit?
- Which stores contribute most to performance?
- How does e-commerce compare with physical stores?
- Which departments drive company growth?
- Which categories contribute most to profit?
- Which customer groups create the most value?

## Risk & Opportunity

- Where are the largest revenue opportunities?
- Where are the largest profitability risks?
- Which areas show declining performance?
- Which products create high revenue but weak profit?
- Where are customer retention risks concentrated?
- Where are inventory problems affecting the business?
- Which operational issues require management attention?


# 3. Sales Management

## Overall Sales

- What are sales by day, month, quarter, and year?
- What are sales by emirate?
- What are sales by store?
- What are sales by channel?
- What are sales by department?
- What are sales by category?
- What are sales by brand?
- What are sales by product?

## Store Performance

- Which stores generate the highest revenue?
- Which stores generate the highest profit?
- Which stores have the strongest growth?
- Which stores are declining?
- Which stores have the highest average order value?
- Which stores have the highest customer traffic?
- Are high-revenue stores also high-profit stores?

## Channel Performance

- What percentage of revenue comes from e-commerce?
- What percentage comes from physical stores?
- Which channel is growing faster?
- Which channel has the higher average order value?
- Which channel has the higher gross margin?
- Which channel experiences more returns?

## Sales Concentration

- What percentage of revenue comes from the top 10 products?
- What percentage comes from the top 20% of products?
- What percentage comes from the top customers?
- Is the company overly dependent on a small number of categories or brands?


# 4. Finance Management

## Revenue & Profitability

- How much gross revenue does the company generate?
- How much revenue is lost through discounts?
- What is net revenue after discounts?
- What is total product cost?
- What is gross profit?
- What is gross margin?

## Profitability Drivers

- Which products have the highest margins?
- Which products have the lowest margins?
- Which categories generate the most profit?
- Which brands generate the most profit?
- Which stores generate the most profit?
- Which channels are most profitable?
- Which customer groups are most profitable?

## Low-Margin Transactions

- How many transactions have unusually low margins?
- Which products frequently create low-margin sales?
- Are discounts responsible for low-margin transactions?
- Are some promotions generating revenue but destroying profitability?

## Scenario Questions

- What happens to profit if product cost increases by 5%?
- What happens if average prices increase by 5%?
- What happens if average discount levels decrease?
- What happens if order volume increases by 10%?
- What happens if sales mix shifts toward higher-margin categories?


# 5. Customer / CRM Management

## Customer Base

- How many unique customers does ERG have?
- How many new customers are acquired each month?
- How many customers make repeat purchases?
- What percentage of customers purchase only once?
- How frequently does the average customer purchase?

## Customer Value

- Who are the highest-spending customers?
- Who are the most profitable customers?
- Which customers purchase most frequently?
- What percentage of revenue comes from the top customers?
- How concentrated is customer value?

## RFM

- Which customers purchased recently?
- Which customers purchase frequently?
- Which customers spend the most?
- Which customers qualify as Champions?
- Which customers are Loyal?
- Which customers are At Risk?
- Which customers appear Lost or Inactive?

## Retention & Cohorts

- What percentage of customers return after their first purchase?
- How does retention change by acquisition cohort?
- Which acquisition channels produce the strongest retention?
- Which customer groups have the highest repeat rate?
- Does retention differ between online and store customers?

## Customer Risk

- Which previously active customers are becoming inactive?
- Which behaviors are associated with customer inactivity?
- Can customer inactivity risk be predicted?
- Which at-risk customers have enough value to justify retention actions?

## Customer Segmentation

- Can customers be grouped according to purchasing behavior?
- What characteristics distinguish each segment?
- Which segments should receive retention campaigns?
- Which segments should receive premium offers?
- Which segments are highly discount-sensitive?


# 6. Product & Merchandising Management

## Product Performance

- Which products generate the highest revenue?
- Which products generate the highest units sold?
- Which products generate the highest profit?
- Which products generate high revenue but weak profit?
- Which products are declining?
- Which products are growing fastest?

## Category Performance

- Which departments contribute most to revenue?
- Which categories contribute most to profit?
- Which subcategories are growing?
- Which categories have weak margins?
- Which categories experience the highest returns?

## Brand Performance

- Which brands generate the most revenue?
- Which brands generate the highest profit?
- Which brands have the strongest margins?
- Which brands have high return rates?

## Product Portfolio

- Which products should receive more inventory?
- Which products should receive more promotion?
- Which products require a pricing review?
- Which products may require supplier review?
- Which slow-moving products may require inventory reduction?
- Which products should be considered for discontinuation?

## Basket Analysis

- Which products are frequently purchased together?
- Which categories frequently occur in the same order?
- What cross-selling opportunities exist?
- What product bundles could be tested?


# 7. Marketing Management

## Acquisition

- How many customers are acquired from each acquisition channel?
- Which acquisition channels generate the highest-value customers?
- Which acquisition channels produce the strongest retention?
- Which channels generate customers with the highest future value?

## Campaign Performance

- Which campaigns generate the most conversions?
- Which campaigns generate the most revenue?
- Which campaigns generate the most profit?
- What is campaign cost?
- What is revenue per campaign?
- What is campaign ROI / ROMI?
- Which campaigns underperform?

## A/B Testing

- Does the treatment group outperform the control group?
- What is the absolute difference in the primary metric?
- What is the relative uplift?
- Is the difference statistically significant?
- What is the confidence interval?
- What is the effect size?
- Is the effect large enough to matter commercially?
- Should management adopt the treatment?


# 8. Promotions & Pricing Management

## Discounts

- What is the average discount?
- Which products receive the highest discounts?
- Which categories rely most heavily on discounts?
- How does demand change at different discount levels?
- How does margin change at different discount levels?

## Promotions

- Which promotions generate the greatest sales uplift?
- Which promotions generate the greatest profit?
- Which promotions increase sales but reduce profit?
- Which customer segments respond most strongly to promotions?
- Which products are most promotion-sensitive?

## Pricing

- What relationship exists between price and demand?
- Which products may have pricing opportunities?
- Where could discount reductions improve margin without severely affecting demand?


# 9. Inventory Management

## Inventory Position

- How much stock is available by location?
- How much stock is available by product?
- What is the inventory value?
- Which stores carry the highest inventory levels?

## Stock Availability

- Which products are currently low in stock?
- Which products experience frequent stockouts?
- Which locations experience the most stockouts?
- How often does strong demand coincide with poor stock availability?

## Slow-Moving Inventory

- Which products sell slowly?
- Which products have excessive inventory?
- Which products have low inventory turnover?
- How much capital may be tied up in slow-moving inventory?

## Inventory Efficiency

- What is inventory turnover?
- What is sell-through rate?
- What are estimated days of inventory?
- Which products require replenishment changes?


# 10. Procurement Management

## Purchasing

- How much is purchased from each supplier?
- What is total procurement cost?
- Which products account for the highest procurement spend?
- How is procurement spend changing over time?

## Supplier Concentration

- How dependent is ERG on its largest suppliers?
- What percentage of procurement value comes from the top suppliers?
- Are critical products dependent on a single supplier?


# 11. Supplier Management

## Supplier Performance

- Which suppliers have the shortest lead times?
- Which suppliers frequently deliver late?
- Which suppliers have the strongest delivery reliability?
- Which suppliers provide the highest-value products?

## Supplier Quality

- Which suppliers are associated with higher product return rates?
- Which suppliers are associated with product-quality complaints?
- Is poor supplier performance contributing to stockouts?

## Supplier Risk

- Which suppliers combine high business importance with weak performance?
- Which suppliers should management review?


# 12. Store Operations

## Store Performance

- How does each store perform commercially?
- Which stores have declining sales?
- Which stores have weak margins?
- Which stores have high return rates?
- Which stores frequently experience inventory problems?

## Geographic Analysis

- How does performance differ across emirates?
- Which emirates have the strongest growth?
- Does product demand differ by emirate?
- Does customer behavior differ geographically?


# 13. Returns & Customer Service

## Returns

- What is the overall return rate?
- How much revenue is affected by returns?
- Which products have the highest return rates?
- Which categories have the highest return rates?
- Which brands have the highest return rates?
- Which suppliers are associated with high-return products?
- Does e-commerce have a higher return rate than stores?

## Return Reasons

- What are the most common return reasons?
- Are defective items concentrated in specific products?
- Are size-related returns concentrated in Fashion?
- Are return reasons different between stores and e-commerce?

## Customer Behavior

- Which customers return products unusually frequently?
- Are frequent returns associated with lower profitability?
- Are delayed deliveries associated with higher returns?


# 14. E-commerce Management

## Online Sales

- How quickly is e-commerce growing?
- What percentage of company revenue comes from online sales?
- What is online average order value?
- Which products perform particularly well online?

## Online Customer Behavior

- Are online customers more or less valuable than store customers?
- Do online customers purchase more frequently?
- Are online customers more likely to return products?
- What proportion of customers shop across both channels?


# 15. Logistics & Fulfillment

## Shipping Performance

- How many online orders are shipped?
- What is the average delivery time?
- What percentage of deliveries are on time?
- How many deliveries are delayed?

## Carrier Performance

- Which carriers have the best on-time delivery rate?
- Which carriers have the shortest delivery time?
- Which carriers experience the most delays?

## Geographic Delivery

- Which emirates experience the longest delivery times?
- Where are delays concentrated?

## Business Impact

- Are delayed deliveries associated with higher returns?
- Do customers who experience delays purchase less frequently afterward?


# 16. Payment Analysis

- Which payment methods are most popular?
- How does payment preference vary by channel?
- How does payment preference vary by emirate?
- What is the payment failure rate?
- Which payment methods experience the most failures?
- Are high-value orders associated with different payment methods?
- How much value is refunded?


# 17. Forecasting & Planning

## Sales Forecasting

- What is expected future revenue?
- What is expected future order volume?
- What seasonal patterns exist?
- Which periods experience peak demand?

## Demand Planning

- Which categories are expected to experience growing demand?
- Which products may require increased inventory?
- Where could forecast demand exceed available stock?


# 18. Machine Learning Business Questions

## Customer Inactivity / Churn

- Can future customer inactivity be predicted?
- Which behaviors are most predictive of inactivity?
- Which high-value customers have the highest risk?

## Customer Value

- Can future customer spend be predicted?
- Which factors are associated with future customer value?

## Segmentation

- Can behavioral patterns reveal distinct customer groups?
- Are discovered groups commercially actionable?

## Forecasting

- Can historical demand provide useful forecasts for planning?

## Anomaly Detection

- Which transactions exhibit unusual commercial behavior?
- Which unusual transactions warrant investigation?


# 19. Cross-Functional Questions

Some of the strongest business questions require multiple business areas.

Examples:

- Do stockouts reduce future product sales?
- Are high discounts increasing returns?
- Are delivery delays associated with customer inactivity?
- Are poor supplier outcomes associated with product returns?
- Are high-revenue products actually profitable after discounts and returns?
- Do marketing campaigns acquire customers who remain valuable over time?
- Which combination of customer, product, channel, and location generates the greatest profit?
- Which products have strong demand but insufficient inventory?
- Which low-margin products also consume excessive inventory?
- Which customer segments respond profitably to promotions?


# 20. Analytical Levels

The project should support analysis at multiple levels.

## Time

- Day
- Week
- Month
- Quarter
- Year

## Geography

UAE
→ Emirate
→ Store / Fulfillment Location

## Product

Department
→ Category
→ Subcategory
→ Brand
→ Product / SKU

## Customer

Customer
→ Behavioral Segment
→ RFM Segment
→ Acquisition Channel

## Sales

Company
→ Channel
→ Store
→ Order
→ Order Item


# 21. Analytical Methods Implied by These Questions

The business questions create requirements for:

- Descriptive analytics
- Trend analysis
- Growth analysis
- Contribution analysis
- Pareto analysis
- Profitability analysis
- RFM analysis
- Cohort analysis
- Retention analysis
- Customer segmentation
- Basket analysis
- Inventory analysis
- Supplier analysis
- Statistical hypothesis testing
- A/B testing
- Correlation analysis
- Regression
- Classification
- Forecasting
- Anomaly detection
- Scenario analysis


# 22. Traceability Principle

Every major analysis created later in the project should be traceable to:

Business Requirement
→ Business Question
→ KPI / Metric
→ Required Data
→ Analytical Method
→ Output
→ Business Decision

This traceability will prevent unnecessary analysis and ensure the project remains business-driven.


# 23. Next Step

The next phase will define the KPI and metric catalog.

For each major KPI, the project will document:

- Business definition
- Formula
- Grain
- Required fields
- Filters
- Treatment of returns
- Treatment of discounts
- Time logic
- Interpretation

Database tables will be designed after the required metrics and data needs are sufficiently defined.