# A/B Testing Report

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the simulated A/B experiment included in the ERG analytics project.

The experiment is designed to demonstrate how ERG could evaluate a marketing intervention using controlled experimentation and statistical analysis.

Important:

This is a synthetic experiment based entirely on generated data.

It does not represent an experiment conducted by a real UAE retailer.


# 2. Business Problem

ERG wants to improve e-commerce conversion among existing customers who have recently shown purchasing activity but have not completed another purchase during a short recent period.

Marketing proposes sending a personalized promotional message to eligible customers.

Management wants to know whether the treatment produces a meaningful increase in conversion compared with the existing marketing experience.


# 3. Business Question

Does a personalized promotional message increase e-commerce conversion among eligible existing customers compared with the control experience?


# 4. Experimental Unit

Experimental unit:

Customer

Each eligible customer may be assigned to only one experimental group for this experiment.


# 5. Population

The experiment targets eligible existing ERG customers.

Example eligibility criteria:

- Customer existed before experiment start.
- Customer has at least one previous completed purchase.
- Customer has valid marketing eligibility in the synthetic model.
- Customer is considered recently active enough to be commercially relevant.
- Customer has not already converted before assignment.
- Customer is not simultaneously enrolled in a conflicting experiment.


# 6. Exclusions

Potential exclusions:

- New customers with no purchase history
- Customers with invalid records
- Customers outside the approved experiment population
- Customers assigned after the experiment starts
- Customers participating in conflicting experiments
- Customers with insufficient observation time


# 7. Experiment Groups

Two groups will be created.


## Control

Customers receive the normal marketing experience.

No experimental personalized promotion is applied.


## Treatment

Customers receive the personalized promotional intervention.


# 8. Random Assignment

Eligible customers must be randomly assigned to:

- Control
- Treatment

The generator must perform assignment before outcomes are generated.

Assignment should use a documented random seed for reproducibility.


# 9. Allocation Ratio

Default planned allocation:

50% Control

50% Treatment

Minor differences in final group counts are acceptable where probabilistic assignment is used.


# 10. Experiment Timing

The experiment must have explicitly defined:

- Assignment date
- Exposure date
- Experiment start
- Experiment end
- Conversion observation window

Outcomes occurring before assignment cannot count as experiment conversions.


# 11. Treatment

Example treatment:

A personalized e-commerce promotional message containing a targeted offer.

The exact synthetic offer may later be configured based on:

- Customer history
- Preferred category
- Recent purchasing behavior

The treatment must remain consistent enough for valid interpretation.


# 12. Primary Metric

Primary metric:

Conversion Rate


Conversion is defined as:

An eligible customer completing the defined qualifying e-commerce purchase within the approved experiment observation window.


Formula:

```text
Conversion Rate =
Converted Customers
/
Eligible Assigned Customers
```

The final analysis must state clearly whether the denominator uses:

- Assigned customers

or

- Exposed customers

The primary intention-to-treat analysis should normally preserve randomized assignment.


# 13. Primary Hypothesis

Null Hypothesis:

```text
H0:
Treatment Conversion Rate = Control Conversion Rate
```

Alternative Hypothesis:

```text
H1:
Treatment Conversion Rate ≠ Control Conversion Rate
```

A two-sided test is the default unless a one-sided design is justified before observing results.


# 14. Expected Synthetic Effect

The data generator will intentionally embed a modest treatment effect.

Example generation assumptions:

```text
Control underlying conversion probability:
Approximately 8%

Treatment underlying conversion probability:
Approximately 9%
```

Expected underlying absolute lift:

Approximately:

```text
+1 percentage point
```

Expected relative lift:

Approximately:

```text
12.5%
```

These are generator assumptions, not final analytical results.

Observed conversion rates must be calculated from the generated sample.


# 15. Why the Final Result Is Not Hard-Coded

The generator defines underlying probabilities.

It does not directly write the final statistical conclusion.

Random variation means observed results may differ from the configured probabilities.

The analysis must calculate:

- Actual control conversion
- Actual treatment conversion
- Actual lift
- Confidence interval
- P-value

from the generated observations.


# 16. Secondary Metrics

Potential secondary metrics include:

- Revenue per assigned customer
- Average order value among converters
- Gross profit per assigned customer
- Units per converted customer
- Post-conversion return rate

Secondary metrics are exploratory unless explicitly designated otherwise before analysis.


# 17. Guardrail Metrics

A successful conversion lift should not automatically be considered a successful business outcome.

Potential guardrails:

- Gross margin
- Discount cost
- Return rate
- Customer profit

Example concern:

Treatment increases conversion but produces excessive discount cost and weak profit.


# 18. Sample Size

Sample size must be large enough to detect a commercially meaningful effect.

Inputs include:

- Baseline conversion rate
- Minimum detectable effect
- Significance level
- Statistical power
- Allocation ratio


# 19. Significance Level

Planned:

```text
alpha = 0.05
```


# 20. Statistical Power

Target:

```text
80%
```

or higher where practical.


# 21. Minimum Detectable Effect

The project should define a Minimum Detectable Effect (MDE) before final experiment generation.

Example:

Detect approximately a 1 percentage-point absolute conversion improvement from an 8% baseline.

The exact required sample size will be calculated rather than guessed.


# 22. Pre-Experiment Balance Checks

Because assignment is randomized, treatment and control should be broadly comparable before treatment.

Potential balance variables:

- Historical order count
- Historical spend
- Recency
- Loyalty membership
- Emirate
- Historical e-commerce usage

Small random differences are expected.

Large systematic differences may indicate an assignment problem.


# 23. Sample Ratio Mismatch

The analysis should verify that observed group allocation is reasonably consistent with the planned allocation.

For a 50/50 experiment, a large unexplained imbalance may indicate:

- Assignment bug
- Missing records
- Filtering problem

A formal Sample Ratio Mismatch check may be implemented where appropriate.


# 24. Experiment Data Structure

Primary experiment data comes from:

```text
MarketingCampaigns
        |
        +----< CampaignCustomers
                    |
                    +---- Customers
                            |
                            +----< Orders
                                    |
                                    +----< OrderItems
```

`CampaignCustomers` stores:

- CampaignID
- CustomerID
- ExperimentGroup
- AssignedDate
- WasExposed
- Converted
- ConversionDate


# 25. Source-of-Truth Principle

The final conversion outcome should be reconciled against qualifying order behavior where practical.

A stored `Converted` field must not contradict actual generated conversion events.


# 26. Intent-to-Treat Analysis

Primary analysis:

Intent-to-Treat (ITT)

Customers are analyzed according to the group they were originally assigned to.

This preserves the benefit of random assignment.


# 27. Exposure Analysis

A secondary analysis may compare customers who were actually exposed.

This should be labeled separately from the primary randomized ITT analysis because conditioning on exposure can change interpretation.


# 28. Primary Statistical Test

Because the primary outcome is binary:

Converted

vs

Not Converted

candidate methods include:

- Two-proportion z-test
- Chi-square test of independence

The final implementation will use an appropriate proportion-comparison method.


# 29. Primary Analysis Outputs

For each group calculate:

- Assigned customers
- Conversions
- Non-conversions
- Conversion rate

Then calculate:

- Absolute lift
- Relative lift
- Test statistic
- P-value
- Confidence interval
- Effect size where appropriate


# 30. Absolute Lift

Formula:

```text
Absolute Lift =
Treatment Conversion Rate
-
Control Conversion Rate
```

Example:

```text
Treatment = 9%
Control = 8%

Absolute Lift = 1 percentage point
```


# 31. Relative Lift

Formula:

```text
Relative Lift =
(Treatment Rate - Control Rate)
/
Control Rate
```

Example:

```text
(9% - 8%) / 8%
=
12.5%
```


# 32. Confidence Interval

A confidence interval should be calculated for the difference in conversion rates.

This provides information about plausible treatment-effect magnitude.

Reporting only the p-value is insufficient.


# 33. Statistical Decision

Example decision rule:

```text
If p-value < 0.05:

Reject H0 at the 5% significance level.

Otherwise:

Do not reject H0.
```

This statement concerns statistical evidence only.


# 34. Practical Significance

A statistically significant result may still be too small to justify implementation.

Management must consider:

- Incremental conversions
- Incremental revenue
- Incremental gross profit
- Campaign cost
- Discount cost
- Return behavior
- Operational complexity


# 35. Incremental Conversion Estimate

Potential calculation:

```text
Incremental Conversions =
Treatment Population
×
Absolute Conversion Lift
```

This converts statistical effect size into a business quantity.


# 36. Incremental Revenue

Potential estimate:

```text
Incremental Conversions
×
Expected Revenue per Incremental Conversion
```

Assumptions must be explicit.


# 37. Incremental Profit

A more useful commercial estimate:

```text
Incremental Revenue
-
Incremental COGS
-
Incremental Discount Cost
-
Incremental Campaign Cost
-
Relevant Return Impact
```

The exact formula will depend on the final treatment economics.


# 38. Segment Analysis

After the primary overall experiment analysis, exploratory segment analysis may examine:

- Loyalty status
- Emirate
- Customer value group
- Historical channel preference
- Preferred department

These analyses are secondary and should not replace the primary experiment result.


# 39. Multiple Testing Warning

Testing many customer segments increases false-positive risk.

Segment-level findings should be treated as exploratory unless:

- Pre-specified
- Properly powered
- Corrected for multiple testing where appropriate


# 40. Revenue Analysis

Revenue distributions are usually skewed.

When comparing revenue outcomes between experimental groups, the analysis should not automatically rely on a basic equal-variance t-test.

Potential approaches may include:

- Welch's test
- Bootstrap confidence intervals
- Robust methods

depending on the final generated distribution.


# 41. Return Guardrail

The treatment may generate more purchases while also generating more returns.

Compare:

```text
Treatment Return Rate
vs
Control Return Rate
```

A conversion increase accompanied by materially worse returns may reduce the intervention's business value.


# 42. Margin Guardrail

Compare:

- Revenue per customer
- Gross profit per customer
- Gross margin

The experiment should not be judged on conversion alone.


# 43. Data Quality Checks

Before statistical testing verify:

- Unique customer assignment
- Valid CampaignID
- Valid experiment groups
- Assignment before outcome
- No customer in both groups
- Valid conversion window
- Valid conversion values
- Group counts
- No duplicated analytical units


# 44. SQL Responsibilities

SQL Server will prepare and validate experiment data.

SQL should calculate/reconcile:

- Group counts
- Conversion counts
- Conversion rates
- Revenue by group
- Profit by group

SQL should not be the only implementation of inferential statistics.


# 45. Python Responsibilities

Python will perform the formal statistical analysis.

Primary file:

```text
python/analytics/ab_testing.py
```

Notebook:

```text
notebooks/03_AB_Testing.ipynb
```

Python will calculate:

- Sample-size analysis
- Conversion rates
- Lift
- Statistical test
- P-value
- Confidence interval
- Effect size
- Guardrail comparisons


# 46. Excel Responsibilities

Excel will provide a transparent business-facing experiment summary.

It may display:

- Group sizes
- Conversion rates
- Lift
- Revenue
- Profit
- Statistical output

Python remains the primary reproducible statistical implementation.


# 47. Power BI Responsibilities

Power BI may include an A/B Testing page showing:

- Control vs treatment
- Conversion rate
- Absolute lift
- Relative lift
- Revenue
- Profit
- Statistical conclusion
- Business recommendation

The dashboard must clearly label the experiment as synthetic.


# 48. Reproducibility

The experiment generation must record:

- Random seed
- Campaign ID
- Eligibility rules
- Assignment logic
- Baseline probability
- Treatment effect
- Experiment dates

This allows the synthetic experiment to be reproduced.


# 49. Anti-Leakage Rules

Experiment treatment assignment must occur before generated outcomes.

Do not:

1. Generate purchases.
2. Identify purchasers.
3. Assign more purchasers to treatment.

Correct conceptual process:

```text
Define eligible population
        ↓
Randomize assignment
        ↓
Apply treatment probability effect
        ↓
Generate future outcome
        ↓
Analyze observed result
```


# 50. Causal Interpretation

Because the experiment is synthetically randomized, the project can demonstrate the logic of causal A/B inference within the simulated environment.

However:

The result cannot be generalized as evidence about a real company or real UAE customers.


# 51. Decision Framework

Possible final outcomes:


## Statistically Significant + Commercially Valuable

Potential decision:

Adopt or expand treatment.


## Statistically Significant + Commercially Weak

Potential decision:

Do not scale automatically.

Review economics.


## Not Statistically Significant + Promising Effect

Potential decision:

Evidence is insufficient.

Consider sample size and further testing.


## Negative Treatment Effect

Potential decision:

Do not adopt treatment without further investigation.


# 52. Final Report Template

After the data is generated, this document will be updated with actual results.


## Experiment Summary

Campaign:

TBD

Experiment Period:

TBD

Eligible Customers:

TBD

Control Customers:

TBD

Treatment Customers:

TBD


## Primary Results

Control Conversion Rate:

TBD

Treatment Conversion Rate:

TBD

Absolute Lift:

TBD

Relative Lift:

TBD

P-value:

TBD

95% Confidence Interval:

TBD


## Business Results

Incremental Conversions:

TBD

Incremental Revenue:

TBD

Incremental Profit:

TBD

Return Impact:

TBD


## Decision

TBD


## Limitations

TBD


# 53. Definition of Done

The A/B testing workstream is complete when:

- Eligibility is documented.
- Experimental unit is defined.
- Assignment is randomized.
- Group integrity checks pass.
- Primary metric is defined before analysis.
- Sample size is justified.
- Control and treatment are reconciled.
- Statistical test is appropriate.
- Confidence interval is reported.
- Effect magnitude is reported.
- Practical significance is evaluated.
- Guardrail metrics are considered.
- SQL, Python, and dashboard results reconcile.
- The synthetic nature of the experiment is clearly disclosed.


# 54. Next Step

The next document is:

`14_Customer_Segmentation_Report.md`

It will define:

- Business purpose of segmentation
- RFM segmentation
- ML clustering
- Customer feature set
- Feature scaling
- K-Means evaluation
- Cluster selection
- Cluster profiling
- Business naming
- Recommended actions
- Validation and limitations