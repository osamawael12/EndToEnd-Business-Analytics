/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 08_cohort_retention.sql
Purpose      : Customer Cohort and Retention Analysis
Schema       : dbo

Cohort Definition
-----------------
A customer's cohort is the calendar month of their first completed purchase.

Cohort Month:
Month in which the customer placed their first completed order.

CohortIndex:
0 = First purchase month
1 = One month after first purchase
2 = Two months after first purchase
...

Retention Definition
--------------------
Retention % =
Active Customers in Cohort Period
/
Original Cohort Size
* 100

Business Rules
--------------
1. Completed orders only.
2. Each customer belongs to exactly one first-purchase cohort.
3. A customer counts once per activity month.
4. Cancelled orders do not represent retention activity.
5. Revenue uses NetSalesAmount before returns.
6. Month 0 should normally have 100% retention.
7. Acquisition-channel analysis uses Customers.AcquisitionChannel.
8. First-purchase-channel analysis uses the channel of the first completed order.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. CUSTOMER FIRST COMPLETED PURCHASE

Business Question:
When did each purchasing customer first purchase?

Grain:
One row per purchasing customer.
=============================================================================*/

WITH RankedCompletedOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderID,
        ord.OrderNumber,
        ord.OrderDateTime,
        ord.ChannelID,
        ord.StoreID,
        ord.BillingEmirateID,

        ROW_NUMBER() OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY
                ord.OrderDateTime,
                ord.OrderID
        ) AS PurchaseSequence

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    rankedOrder.OrderID AS FirstOrderID,
    rankedOrder.OrderNumber AS FirstOrderNumber,

    CAST(
        rankedOrder.OrderDateTime AS DATE
    ) AS FirstPurchaseDate,

    DATEFROMPARTS
    (
        YEAR(rankedOrder.OrderDateTime),
        MONTH(rankedOrder.OrderDateTime),
        1
    ) AS CohortMonth,

    channel.ChannelName AS FirstPurchaseChannel,

    store.StoreName AS FirstPurchaseStore,

    emirate.EmirateName AS FirstPurchaseBillingEmirate,

    customer.AcquisitionChannel,
    customer.IsLoyaltyMember

FROM RankedCompletedOrders AS rankedOrder

INNER JOIN dbo.Customers AS customer
    ON rankedOrder.CustomerID = customer.CustomerID

INNER JOIN dbo.SalesChannels AS channel
    ON rankedOrder.ChannelID = channel.ChannelID

LEFT JOIN dbo.Stores AS store
    ON rankedOrder.StoreID = store.StoreID

INNER JOIN dbo.Emirates AS emirate
    ON rankedOrder.BillingEmirateID = emirate.EmirateID

WHERE rankedOrder.PurchaseSequence = 1

ORDER BY
    CohortMonth,
    customer.CustomerID;
GO


/*=============================================================================
2. COHORT SIZE

Business Question:
How many customers entered in each first-purchase month?

Grain:
One row per cohort month.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,

        MIN(
            CAST(ord.OrderDateTime AS DATE)
        ) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        CustomerID,

        DATEFROMPARTS
        (
            YEAR(FirstPurchaseDate),
            MONTH(FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase
)
SELECT
    CohortMonth,

    CONVERT(
        CHAR(7),
        CohortMonth,
        126
    ) AS CohortYearMonth,

    COUNT(*) AS CohortSize

FROM CustomerCohorts

GROUP BY CohortMonth

ORDER BY CohortMonth;
GO


/*=============================================================================
3. CUSTOMER COHORT ACTIVITY

Business Question:
In which months after acquisition did each customer make a completed purchase?

Grain:
One row per Customer per ActivityMonth.

Important:
Multiple orders by the same customer in one month count as one retention event.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,

        MIN(
            CAST(ord.OrderDateTime AS DATE)
        ) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        CustomerID,

        DATEFROMPARTS
        (
            YEAR(FirstPurchaseDate),
            MONTH(FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase
),
MonthlyCustomerActivity AS
(
    SELECT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth,

        COUNT(DISTINCT ord.OrderID) AS CompletedOrders

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        )
)
SELECT
    cohort.CustomerID,
    cohort.CohortMonth,
    activity.ActivityMonth,

    DATEDIFF
    (
        MONTH,
        cohort.CohortMonth,
        activity.ActivityMonth
    ) AS CohortIndex,

    activity.CompletedOrders

FROM CustomerCohorts AS cohort

INNER JOIN MonthlyCustomerActivity AS activity
    ON cohort.CustomerID = activity.CustomerID

ORDER BY
    cohort.CohortMonth,
    cohort.CustomerID,
    activity.ActivityMonth;
GO


/*=============================================================================
4. COHORT RETENTION - LONG FORMAT

Business Question:
What percentage of each cohort remains active in subsequent months?

Grain:
One row per CohortMonth + CohortIndex.

This format is ideal for:
- Power BI
- Python
- Streamlit
- Heatmaps
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,

        MIN(
            CAST(ord.OrderDateTime AS DATE)
        ) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        CustomerID,

        DATEFROMPARTS
        (
            YEAR(FirstPurchaseDate),
            MONTH(FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase
),
CohortSizes AS
(
    SELECT
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerCohorts

    GROUP BY CohortMonth
),
MonthlyCustomerActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CohortActivity AS
(
    SELECT
        cohort.CustomerID,
        cohort.CohortMonth,
        activity.ActivityMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyCustomerActivity AS activity
        ON cohort.CustomerID = activity.CustomerID
),
RetentionCounts AS
(
    SELECT
        CohortMonth,
        CohortIndex,

        COUNT(DISTINCT CustomerID) AS ActiveCustomers

    FROM CohortActivity

    WHERE CohortIndex >= 0

    GROUP BY
        CohortMonth,
        CohortIndex
)
SELECT
    retention.CohortMonth,

    CONVERT(
        CHAR(7),
        retention.CohortMonth,
        126
    ) AS CohortYearMonth,

    retention.CohortIndex,

    CONCAT(
        'Month ',
        retention.CohortIndex
    ) AS CohortPeriod,

    cohortSize.CohortSize,

    retention.ActiveCustomers,

    CAST
    (
        100.0 * retention.ActiveCustomers
        / NULLIF(cohortSize.CohortSize, 0)
        AS DECIMAL(10,2)
    ) AS RetentionPct,

    CONCAT
    (
        CAST
        (
            100.0 * retention.ActiveCustomers
            / NULLIF(cohortSize.CohortSize, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RetentionDisplay

FROM RetentionCounts AS retention

INNER JOIN CohortSizes AS cohortSize
    ON retention.CohortMonth = cohortSize.CohortMonth

ORDER BY
    retention.CohortMonth,
    retention.CohortIndex;
GO


/*=============================================================================
5. COHORT RETENTION MATRIX

Business Question:
What does the standard retention heatmap dataset look like?

Grain:
One row per CohortMonth.

Columns:
Month 0 through Month 12.

Important:
Long format in Section 4 remains the preferred reusable dataset.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,
        MIN(CAST(ord.OrderDateTime AS DATE)) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        CustomerID,

        DATEFROMPARTS
        (
            YEAR(FirstPurchaseDate),
            MONTH(FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase
),
MonthlyCustomerActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CohortActivity AS
(
    SELECT
        cohort.CustomerID,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyCustomerActivity AS activity
        ON cohort.CustomerID = activity.CustomerID
),
RetentionCounts AS
(
    SELECT
        CohortMonth,
        CohortIndex,
        COUNT(DISTINCT CustomerID) AS ActiveCustomers

    FROM CohortActivity

    WHERE CohortIndex BETWEEN 0 AND 12

    GROUP BY
        CohortMonth,
        CohortIndex
),
RetentionBase AS
(
    SELECT
        CohortMonth,
        CohortIndex,
        ActiveCustomers,

        MAX
        (
            CASE
                WHEN CohortIndex = 0
                THEN ActiveCustomers
            END
        ) OVER
        (
            PARTITION BY CohortMonth
        ) AS CohortSize

    FROM RetentionCounts
)
SELECT
    CohortMonth,

    MAX(CohortSize) AS CohortSize,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 0 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month0,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 1 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month1,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 2 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month2,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 3 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month3,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 4 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month4,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 5 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month5,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 6 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month6,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 7 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month7,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 8 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month8,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 9 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month9,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 10 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month10,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 11 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month11,

    CONCAT(
        CAST(
            100.0 *
            MAX(CASE WHEN CohortIndex = 12 THEN ActiveCustomers END)
            / NULLIF(MAX(CohortSize),0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS Month12

FROM RetentionBase

GROUP BY CohortMonth

ORDER BY CohortMonth;
GO


/*=============================================================================
6. COHORT REVENUE

Business Question:
How much revenue does each customer cohort generate over time?

Grain:
One row per CohortMonth + CohortIndex.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,
        MIN(CAST(ord.OrderDateTime AS DATE)) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        CustomerID,

        DATEFROMPARTS
        (
            YEAR(FirstPurchaseDate),
            MONTH(FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase
),
MonthlyCustomerRevenue AS
(
    SELECT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth,

        SUM(item.NetSalesAmount) AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        )
)
SELECT
    cohort.CohortMonth,

    DATEDIFF
    (
        MONTH,
        cohort.CohortMonth,
        monthlyRevenue.ActivityMonth
    ) AS CohortIndex,

    COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers,

    SUM(monthlyRevenue.TotalRevenue) AS TotalRevenue,

    CASE
        WHEN ABS(SUM(monthlyRevenue.TotalRevenue)) >= 1000000000
            THEN CONCAT(
                CAST(
                    SUM(monthlyRevenue.TotalRevenue) / 1000000000.0
                    AS DECIMAL(10,2)
                ),
                'B'
            )

        WHEN ABS(SUM(monthlyRevenue.TotalRevenue)) >= 1000000
            THEN CONCAT(
                CAST(
                    SUM(monthlyRevenue.TotalRevenue) / 1000000.0
                    AS DECIMAL(10,2)
                ),
                'M'
            )

        WHEN ABS(SUM(monthlyRevenue.TotalRevenue)) >= 1000
            THEN CONCAT(
                CAST(
                    SUM(monthlyRevenue.TotalRevenue) / 1000.0
                    AS DECIMAL(10,2)
                ),
                'K'
            )

        ELSE CAST(
            CAST(
                SUM(monthlyRevenue.TotalRevenue)
                AS DECIMAL(18,2)
            )
            AS VARCHAR(30)
        )
    END AS RevenueDisplay,

    CAST
    (
        SUM(monthlyRevenue.TotalRevenue)
        / NULLIF(COUNT(DISTINCT cohort.CustomerID), 0)
        AS DECIMAL(18,2)
    ) AS RevenuePerActiveCustomer

FROM CustomerCohorts AS cohort

INNER JOIN MonthlyCustomerRevenue AS monthlyRevenue
    ON cohort.CustomerID = monthlyRevenue.CustomerID

WHERE
    DATEDIFF
    (
        MONTH,
        cohort.CohortMonth,
        monthlyRevenue.ActivityMonth
    ) >= 0

GROUP BY
    cohort.CohortMonth,

    DATEDIFF
    (
        MONTH,
        cohort.CohortMonth,
        monthlyRevenue.ActivityMonth
    )

ORDER BY
    cohort.CohortMonth,
    CohortIndex;
GO


/*=============================================================================
7. RETENTION BY ACQUISITION CHANNEL

Business Question:
How does retention vary by original customer acquisition channel?

Grain:
One row per AcquisitionChannel + CohortMonth + CohortIndex.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,
        MIN(CAST(ord.OrderDateTime AS DATE)) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        firstPurchase.CustomerID,
        customer.AcquisitionChannel,

        DATEFROMPARTS
        (
            YEAR(firstPurchase.FirstPurchaseDate),
            MONTH(firstPurchase.FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase AS firstPurchase

    INNER JOIN dbo.Customers AS customer
        ON firstPurchase.CustomerID = customer.CustomerID
),
CohortSizes AS
(
    SELECT
        AcquisitionChannel,
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerCohorts

    GROUP BY
        AcquisitionChannel,
        CohortMonth
),
MonthlyActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RetentionCounts AS
(
    SELECT
        cohort.AcquisitionChannel,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex,

        COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyActivity AS activity
        ON cohort.CustomerID = activity.CustomerID

    WHERE
        activity.ActivityMonth >= cohort.CohortMonth

    GROUP BY
        cohort.AcquisitionChannel,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        )
)
SELECT
    retention.AcquisitionChannel,
    retention.CohortMonth,
    retention.CohortIndex,

    cohortSize.CohortSize,
    retention.ActiveCustomers,

    CAST
    (
        100.0 * retention.ActiveCustomers
        / NULLIF(cohortSize.CohortSize, 0)
        AS DECIMAL(10,2)
    ) AS RetentionPct,

    CONCAT
    (
        CAST
        (
            100.0 * retention.ActiveCustomers
            / NULLIF(cohortSize.CohortSize, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RetentionDisplay

FROM RetentionCounts AS retention

INNER JOIN CohortSizes AS cohortSize
    ON retention.AcquisitionChannel = cohortSize.AcquisitionChannel
   AND retention.CohortMonth = cohortSize.CohortMonth

ORDER BY
    retention.AcquisitionChannel,
    retention.CohortMonth,
    retention.CohortIndex;
GO


/*=============================================================================
8. RETENTION BY FIRST PURCHASE CHANNEL

Business Question:
Does retention differ according to the channel used for the first purchase?
=============================================================================*/

WITH RankedFirstOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderID,
        ord.OrderDateTime,
        ord.ChannelID,

        ROW_NUMBER() OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY ord.OrderDateTime, ord.OrderID
        ) AS PurchaseSequence

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerCohorts AS
(
    SELECT
        firstOrder.CustomerID,
        channel.ChannelName AS FirstPurchaseChannel,

        DATEFROMPARTS
        (
            YEAR(firstOrder.OrderDateTime),
            MONTH(firstOrder.OrderDateTime),
            1
        ) AS CohortMonth

    FROM RankedFirstOrders AS firstOrder

    INNER JOIN dbo.SalesChannels AS channel
        ON firstOrder.ChannelID = channel.ChannelID

    WHERE firstOrder.PurchaseSequence = 1
),
CohortSizes AS
(
    SELECT
        FirstPurchaseChannel,
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerCohorts

    GROUP BY
        FirstPurchaseChannel,
        CohortMonth
),
MonthlyActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RetentionCounts AS
(
    SELECT
        cohort.FirstPurchaseChannel,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex,

        COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyActivity AS activity
        ON cohort.CustomerID = activity.CustomerID

    WHERE activity.ActivityMonth >= cohort.CohortMonth

    GROUP BY
        cohort.FirstPurchaseChannel,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        )
)
SELECT
    retention.FirstPurchaseChannel,
    retention.CohortMonth,
    retention.CohortIndex,

    cohortSize.CohortSize,
    retention.ActiveCustomers,

    CONCAT
    (
        CAST
        (
            100.0 * retention.ActiveCustomers
            / NULLIF(cohortSize.CohortSize, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RetentionDisplay

FROM RetentionCounts AS retention

INNER JOIN CohortSizes AS cohortSize
    ON retention.FirstPurchaseChannel = cohortSize.FirstPurchaseChannel
   AND retention.CohortMonth = cohortSize.CohortMonth

ORDER BY
    retention.FirstPurchaseChannel,
    retention.CohortMonth,
    retention.CohortIndex;
GO


/*=============================================================================
9. RETENTION BY LOYALTY MEMBERSHIP

Important:
This shows association between current loyalty membership and retention.
It does not establish causal impact of the loyalty program.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,
        MIN(CAST(ord.OrderDateTime AS DATE)) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerCohorts AS
(
    SELECT
        firstPurchase.CustomerID,

        CASE
            WHEN customer.IsLoyaltyMember = 1
                THEN 'Loyalty Member'
            ELSE 'Non-Loyalty Member'
        END AS LoyaltyStatus,

        DATEFROMPARTS
        (
            YEAR(firstPurchase.FirstPurchaseDate),
            MONTH(firstPurchase.FirstPurchaseDate),
            1
        ) AS CohortMonth

    FROM CustomerFirstPurchase AS firstPurchase

    INNER JOIN dbo.Customers AS customer
        ON firstPurchase.CustomerID = customer.CustomerID
),
CohortSizes AS
(
    SELECT
        LoyaltyStatus,
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerCohorts

    GROUP BY
        LoyaltyStatus,
        CohortMonth
),
MonthlyActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RetentionCounts AS
(
    SELECT
        cohort.LoyaltyStatus,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex,

        COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyActivity AS activity
        ON cohort.CustomerID = activity.CustomerID

    WHERE activity.ActivityMonth >= cohort.CohortMonth

    GROUP BY
        cohort.LoyaltyStatus,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        )
)
SELECT
    retention.LoyaltyStatus,
    retention.CohortMonth,
    retention.CohortIndex,

    cohortSize.CohortSize,
    retention.ActiveCustomers,

    CAST
    (
        100.0 * retention.ActiveCustomers
        / NULLIF(cohortSize.CohortSize, 0)
        AS DECIMAL(10,2)
    ) AS RetentionPct,

    CONCAT
    (
        CAST
        (
            100.0 * retention.ActiveCustomers
            / NULLIF(cohortSize.CohortSize, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RetentionDisplay

FROM RetentionCounts AS retention

INNER JOIN CohortSizes AS cohortSize
    ON retention.LoyaltyStatus = cohortSize.LoyaltyStatus
   AND retention.CohortMonth = cohortSize.CohortMonth

ORDER BY
    retention.LoyaltyStatus,
    retention.CohortMonth,
    retention.CohortIndex;
GO


/*=============================================================================
10. RETENTION BY FIRST-PURCHASE BILLING EMIRATE

Geographic Definition:
Customer geography is represented by billing emirate on the customer's first
completed order.

This avoids mixing current/default address with historical first purchase.
=============================================================================*/

WITH RankedFirstOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderDateTime,
        ord.BillingEmirateID,

        ROW_NUMBER() OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY ord.OrderDateTime, ord.OrderID
        ) AS PurchaseSequence

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerCohorts AS
(
    SELECT
        firstOrder.CustomerID,
        emirate.EmirateName,

        DATEFROMPARTS
        (
            YEAR(firstOrder.OrderDateTime),
            MONTH(firstOrder.OrderDateTime),
            1
        ) AS CohortMonth

    FROM RankedFirstOrders AS firstOrder

    INNER JOIN dbo.Emirates AS emirate
        ON firstOrder.BillingEmirateID = emirate.EmirateID

    WHERE firstOrder.PurchaseSequence = 1
),
CohortSizes AS
(
    SELECT
        EmirateName,
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerCohorts

    GROUP BY
        EmirateName,
        CohortMonth
),
MonthlyActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RetentionCounts AS
(
    SELECT
        cohort.EmirateName,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex,

        COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers

    FROM CustomerCohorts AS cohort

    INNER JOIN MonthlyActivity AS activity
        ON cohort.CustomerID = activity.CustomerID

    WHERE activity.ActivityMonth >= cohort.CohortMonth

    GROUP BY
        cohort.EmirateName,
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        )
)
SELECT
    retention.EmirateName,
    retention.CohortMonth,
    retention.CohortIndex,

    cohortSize.CohortSize,
    retention.ActiveCustomers,

    CONCAT
    (
        CAST
        (
            100.0 * retention.ActiveCustomers
            / NULLIF(cohortSize.CohortSize, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RetentionDisplay

FROM RetentionCounts AS retention

INNER JOIN CohortSizes AS cohortSize
    ON retention.EmirateName = cohortSize.EmirateName
   AND retention.CohortMonth = cohortSize.CohortMonth

ORDER BY
    retention.EmirateName,
    retention.CohortMonth,
    retention.CohortIndex;
GO


/*=============================================================================
11. OVERALL MONTH-N RETENTION CURVE

Business Question:
Across mature cohorts, what is the average retention level at Month 0, Month 1,
Month 2, etc.?

Important:
Uses weighted retention:
Total active customers / total eligible original cohort customers.

A cohort contributes only to months that are observable by the dataset end date.
=============================================================================*/

DECLARE @DatasetEndMonth DATE;

SELECT
    @DatasetEndMonth =
        DATEFROMPARTS
        (
            YEAR(MAX(ord.OrderDateTime)),
            MONTH(MAX(ord.OrderDateTime)),
            1
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(MIN(ord.OrderDateTime)),
            MONTH(MIN(ord.OrderDateTime)),
            1
        ) AS CohortMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CohortSizes AS
(
    SELECT
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerFirstPurchase

    GROUP BY CohortMonth
),
MonthlyActivity AS
(
    SELECT DISTINCT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(ord.OrderDateTime),
            MONTH(ord.OrderDateTime),
            1
        ) AS ActivityMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RetentionCounts AS
(
    SELECT
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        ) AS CohortIndex,

        COUNT(DISTINCT cohort.CustomerID) AS ActiveCustomers

    FROM CustomerFirstPurchase AS cohort

    INNER JOIN MonthlyActivity AS activity
        ON cohort.CustomerID = activity.CustomerID

    WHERE activity.ActivityMonth >= cohort.CohortMonth

    GROUP BY
        cohort.CohortMonth,

        DATEDIFF
        (
            MONTH,
            cohort.CohortMonth,
            activity.ActivityMonth
        )
),
EligibleRetention AS
(
    SELECT
        retention.CohortIndex,
        retention.ActiveCustomers,
        cohortSize.CohortSize

    FROM RetentionCounts AS retention

    INNER JOIN CohortSizes AS cohortSize
        ON retention.CohortMonth = cohortSize.CohortMonth

    WHERE
        DATEADD
        (
            MONTH,
            retention.CohortIndex,
            retention.CohortMonth
        ) <= @DatasetEndMonth
)
SELECT
    CohortIndex,

    CONCAT(
        'Month ',
        CohortIndex
    ) AS CohortPeriod,

    SUM(ActiveCustomers) AS TotalActiveCustomers,

    SUM(CohortSize) AS TotalEligibleCohortCustomers,

    CAST
    (
        100.0 * SUM(ActiveCustomers)
        / NULLIF(SUM(CohortSize), 0)
        AS DECIMAL(10,2)
    ) AS WeightedRetentionPct,

    CONCAT
    (
        CAST
        (
            100.0 * SUM(ActiveCustomers)
            / NULLIF(SUM(CohortSize), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS WeightedRetentionDisplay

FROM EligibleRetention

GROUP BY CohortIndex

ORDER BY CohortIndex;
GO


/*=============================================================================
12. COHORT VALIDATION

Validation Rules:
1. Every purchasing customer belongs to exactly one cohort.
2. Month 0 active customers must equal cohort size.
3. Month 0 retention should therefore be 100%.
=============================================================================*/

WITH CustomerFirstPurchase AS
(
    SELECT
        ord.CustomerID,

        DATEFROMPARTS
        (
            YEAR(MIN(ord.OrderDateTime)),
            MONTH(MIN(ord.OrderDateTime)),
            1
        ) AS CohortMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CohortSizes AS
(
    SELECT
        CohortMonth,
        COUNT(*) AS CohortSize

    FROM CustomerFirstPurchase

    GROUP BY CohortMonth
),
MonthZeroActivity AS
(
    SELECT
        cohort.CohortMonth,
        COUNT(DISTINCT cohort.CustomerID) AS MonthZeroCustomers

    FROM CustomerFirstPurchase AS cohort

    INNER JOIN dbo.Orders AS ord
        ON cohort.CustomerID = ord.CustomerID
       AND ord.OrderStatus = 'Completed'

       AND DATEFROMPARTS
       (
           YEAR(ord.OrderDateTime),
           MONTH(ord.OrderDateTime),
           1
       ) = cohort.CohortMonth

    GROUP BY cohort.CohortMonth
)
SELECT
    cohortSize.CohortMonth,
    cohortSize.CohortSize,
    monthZero.MonthZeroCustomers,

    CAST
    (
        100.0 * monthZero.MonthZeroCustomers
        / NULLIF(cohortSize.CohortSize, 0)
        AS DECIMAL(10,2)
    ) AS MonthZeroRetentionPct,

    CASE
        WHEN cohortSize.CohortSize = monthZero.MonthZeroCustomers
            THEN 'PASS'
        ELSE 'CHECK'
    END AS CohortValidationStatus

FROM CohortSizes AS cohortSize

INNER JOIN MonthZeroActivity AS monthZero
    ON cohortSize.CohortMonth = monthZero.CohortMonth

ORDER BY cohortSize.CohortMonth;
GO


/*=============================================================================
13. OVERALL COHORT CONTROL TOTAL

Expected:
PurchasingCustomers = CustomersAssignedToCohorts
=============================================================================*/

WITH PurchasingCustomers AS
(
    SELECT DISTINCT
        ord.CustomerID

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerCohorts AS
(
    SELECT
        ord.CustomerID,
        MIN(ord.OrderDateTime) AS FirstPurchaseDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    (
        SELECT COUNT(*)
        FROM PurchasingCustomers
    ) AS PurchasingCustomers,

    (
        SELECT COUNT(*)
        FROM CustomerCohorts
    ) AS CustomersAssignedToCohorts,

    CASE
        WHEN
            (SELECT COUNT(*) FROM PurchasingCustomers)
            =
            (SELECT COUNT(*) FROM CustomerCohorts)
            THEN 'PASS'
        ELSE 'CHECK'
    END AS CustomerCohortValidationStatus;
GO


/*=============================================================================
END OF SCRIPT

08_cohort_retention.sql Coverage
--------------------------------
01. First Completed Purchase
02. Cohort Size
03. Customer Monthly Cohort Activity
04. Retention - Long Format
05. Month 0-12 Retention Matrix
06. Cohort Revenue
07. Retention by Acquisition Channel
08. Retention by First Purchase Channel
09. Retention by Loyalty Membership
10. Retention by First-Purchase Billing Emirate
11. Overall Weighted Retention Curve
12. Month-0 Validation
13. Customer Cohort Control Total

Core SQL Techniques
-------------------
- MIN
- ROW_NUMBER
- DATEFROMPARTS
- DATEDIFF
- DATEADD
- CTEs
- Conditional aggregation
- COUNT DISTINCT
- Window logic
- NULLIF
- CASE WHEN
- Cohort normalization
- Reconciliation checks

Expected Validation
-------------------
Month 0 Retention = 100.00%
Purchasing Customers = Customers Assigned to Cohorts

Next Script:
09_customer_analytics.sql
=============================================================================*/