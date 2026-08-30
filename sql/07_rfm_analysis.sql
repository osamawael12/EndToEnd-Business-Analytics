/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 07_rfm_analysis.sql
Purpose      : Customer RFM Analysis and Behavioral Segmentation
Schema       : dbo

RFM Definitions
---------------
Recency:
Number of days since the customer's latest completed purchase.

Frequency:
Number of distinct completed orders made by the customer.

Monetary:
Total NetSalesAmount from completed orders before returns.

Scoring:
Each RFM dimension receives a score from 1 to 5.

Recency:
5 = Most recent customers
1 = Least recent customers

Frequency:
5 = Highest purchase frequency
1 = Lowest purchase frequency

Monetary:
5 = Highest customer revenue
1 = Lowest customer revenue

Important Business Rules
------------------------
1. Completed orders only.
2. Monetary value uses transaction-level NetSalesAmount.
3. Cancelled orders are excluded.
4. Customers without completed purchases are excluded from RFM scoring.
5. Revenue is before returns.
6. Analysis date is defined explicitly and reproducibly.
7. Raw numeric values are retained alongside display values.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. DEFINE RFM ANALYSIS DATE

Method:
Analysis date = one day after the latest completed order date.

Why:
This prevents Recency = 0 for customers purchasing on the final transaction
date and makes the analysis reproducible against the dataset.

For production reporting, this may be replaced with an approved reporting date.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';

SELECT
    @AnalysisDate AS RFMAnalysisDate;
GO


/*=============================================================================
2. CUSTOMER RFM BASE METRICS

Business Question:
What are the Recency, Frequency and Monetary values for every purchasing
customer?

Grain:
One row per customer.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH OrderRevenue AS
(
    /*
    Aggregate revenue to OrderID first.

    This preserves order grain and guarantees that Frequency is based on
    distinct commercial orders rather than order-item rows.
    */

    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE)
),
CustomerRFMMetrics AS
(
    SELECT
        orderRevenue.CustomerID,

        MIN(orderRevenue.OrderDate) AS FirstPurchaseDate,
        MAX(orderRevenue.OrderDate) AS LastPurchaseDate,

        DATEDIFF(
            DAY,
            MAX(orderRevenue.OrderDate),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(orderRevenue.OrderID) AS FrequencyOrders,

        SUM(orderRevenue.OrderRevenue) AS MonetaryValue

    FROM OrderRevenue AS orderRevenue

    GROUP BY
        orderRevenue.CustomerID
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    customer.AcquisitionChannel,
    customer.IsLoyaltyMember,

    rfm.FirstPurchaseDate,
    rfm.LastPurchaseDate,

    @AnalysisDate AS RFMAnalysisDate,

    rfm.RecencyDays,
    rfm.FrequencyOrders,
    rfm.MonetaryValue,

    CASE
        WHEN ABS(rfm.MonetaryValue) >= 1000000
            THEN CONCAT(
                CAST(
                    rfm.MonetaryValue / 1000000.0
                    AS DECIMAL(10,2)
                ),
                'M'
            )

        WHEN ABS(rfm.MonetaryValue) >= 1000
            THEN CONCAT(
                CAST(
                    rfm.MonetaryValue / 1000.0
                    AS DECIMAL(10,2)
                ),
                'K'
            )

        ELSE
            CAST(
                CAST(rfm.MonetaryValue AS DECIMAL(18,2))
                AS VARCHAR(30)
            )
    END AS MonetaryValueDisplay

FROM CustomerRFMMetrics AS rfm

INNER JOIN dbo.Customers AS customer
    ON rfm.CustomerID = customer.CustomerID

ORDER BY
    rfm.MonetaryValue DESC;
GO


/*=============================================================================
3. RFM SCORING

Business Question:
How does each purchasing customer rank across Recency, Frequency and Monetary?

Scoring:
1 to 5 using NTILE.

Important:
Recency sorts DESC inside NTILE because fewer RecencyDays should receive the
higher final score.

Formula:
RecencyScore = 6 - RecencyTile
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH OrderRevenue AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE)
),
CustomerRFMMetrics AS
(
    SELECT
        orderRevenue.CustomerID,

        MAX(orderRevenue.OrderDate) AS LastPurchaseDate,

        DATEDIFF(
            DAY,
            MAX(orderRevenue.OrderDate),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(orderRevenue.OrderID) AS FrequencyOrders,

        SUM(orderRevenue.OrderRevenue) AS MonetaryValue

    FROM OrderRevenue AS orderRevenue

    GROUP BY
        orderRevenue.CustomerID
),
RFMTiles AS
(
    SELECT
        CustomerID,
        LastPurchaseDate,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyTile,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
),
RFMScores AS
(
    SELECT
        CustomerID,
        LastPurchaseDate,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        6 - RecencyTile AS RecencyScore,
        FrequencyScore,
        MonetaryScore

    FROM RFMTiles
)
SELECT
    CustomerID,
    LastPurchaseDate,

    RecencyDays,
    FrequencyOrders,
    MonetaryValue,

    RecencyScore,
    FrequencyScore,
    MonetaryScore,

    CONCAT(
        RecencyScore,
        FrequencyScore,
        MonetaryScore
    ) AS RFMCode,

    RecencyScore
        + FrequencyScore
        + MonetaryScore AS RFMTotalScore,

    CAST(
        (
            RecencyScore
            + FrequencyScore
            + MonetaryScore
        ) / 3.0
        AS DECIMAL(4,2)
    ) AS RFMAverageScore

FROM RFMScores

ORDER BY
    RFMTotalScore DESC,
    MonetaryValue DESC;
GO


/*=============================================================================
4. CUSTOMER RFM SEGMENTATION

Segments:
- Champions
- Loyal Customers
- Potential Loyalists
- Promising
- New Customers
- Need Attention
- At Risk
- Cannot Lose Them
- Hibernating
- Lost

Approach:
Segmentation emphasizes Recency + Frequency.
Monetary remains available for value analysis.

Grain:
One row per purchasing customer.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH OrderRevenue AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE)
),
CustomerRFMMetrics AS
(
    SELECT
        orderRevenue.CustomerID,

        MIN(orderRevenue.OrderDate) AS FirstPurchaseDate,
        MAX(orderRevenue.OrderDate) AS LastPurchaseDate,

        DATEDIFF(
            DAY,
            MAX(orderRevenue.OrderDate),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(orderRevenue.OrderID) AS FrequencyOrders,

        SUM(orderRevenue.OrderRevenue) AS MonetaryValue

    FROM OrderRevenue AS orderRevenue

    GROUP BY
        orderRevenue.CustomerID
),
RFMTiles AS
(
    SELECT
        CustomerID,
        FirstPurchaseDate,
        LastPurchaseDate,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyTile,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
),
RFMScores AS
(
    SELECT
        CustomerID,
        FirstPurchaseDate,
        LastPurchaseDate,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        6 - RecencyTile AS RecencyScore,
        FrequencyScore,
        MonetaryScore

    FROM RFMTiles
),
CustomerSegments AS
(
    SELECT
        CustomerID,
        FirstPurchaseDate,
        LastPurchaseDate,

        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        RecencyScore,
        FrequencyScore,
        MonetaryScore,

        CONCAT(
            RecencyScore,
            FrequencyScore,
            MonetaryScore
        ) AS RFMCode,

        RecencyScore
            + FrequencyScore
            + MonetaryScore AS RFMTotalScore,

        CASE

            WHEN RecencyScore >= 4
             AND FrequencyScore >= 4
                THEN 'Champions'

            WHEN RecencyScore >= 3
             AND FrequencyScore >= 4
                THEN 'Loyal Customers'

            WHEN RecencyScore >= 4
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'Potential Loyalists'

            WHEN RecencyScore = 5
             AND FrequencyScore = 1
                THEN 'New Customers'

            WHEN RecencyScore = 4
             AND FrequencyScore = 1
                THEN 'Promising'

            WHEN RecencyScore = 3
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'Need Attention'

            WHEN RecencyScore <= 2
             AND FrequencyScore >= 4
                THEN 'Cannot Lose Them'

            WHEN RecencyScore = 2
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'At Risk'

            WHEN RecencyScore <= 2
             AND FrequencyScore = 1
                THEN 'Lost'

            ELSE 'Hibernating'

        END AS RFMSegment

    FROM RFMScores
)
SELECT
    segment.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    customer.AcquisitionChannel,
    customer.IsLoyaltyMember,

    segment.FirstPurchaseDate,
    segment.LastPurchaseDate,

    @AnalysisDate AS RFMAnalysisDate,

    segment.RecencyDays,
    segment.FrequencyOrders,
    segment.MonetaryValue,

    CASE
        WHEN ABS(segment.MonetaryValue) >= 1000000
            THEN CONCAT(
                CAST(
                    segment.MonetaryValue / 1000000.0
                    AS DECIMAL(10,2)
                ),
                'M'
            )

        WHEN ABS(segment.MonetaryValue) >= 1000
            THEN CONCAT(
                CAST(
                    segment.MonetaryValue / 1000.0
                    AS DECIMAL(10,2)
                ),
                'K'
            )

        ELSE CAST(
            CAST(segment.MonetaryValue AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS MonetaryValueDisplay,

    segment.RecencyScore,
    segment.FrequencyScore,
    segment.MonetaryScore,

    segment.RFMCode,
    segment.RFMTotalScore,
    segment.RFMSegment

FROM CustomerSegments AS segment

INNER JOIN dbo.Customers AS customer
    ON segment.CustomerID = customer.CustomerID

ORDER BY
    segment.RFMTotalScore DESC,
    segment.MonetaryValue DESC;
GO


/*=============================================================================
5. RFM SEGMENT SUMMARY

Business Question:
How large and valuable is each RFM segment?

Grain:
One row per RFM segment.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH OrderRevenue AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE)
),
CustomerRFMMetrics AS
(
    SELECT
        orderRevenue.CustomerID,

        DATEDIFF(
            DAY,
            MAX(orderRevenue.OrderDate),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(orderRevenue.OrderID) AS FrequencyOrders,

        SUM(orderRevenue.OrderRevenue) AS MonetaryValue

    FROM OrderRevenue AS orderRevenue

    GROUP BY
        orderRevenue.CustomerID
),
RFMTiles AS
(
    SELECT
        CustomerID,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyTile,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
),
RFMScores AS
(
    SELECT
        CustomerID,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        6 - RecencyTile AS RecencyScore,
        FrequencyScore,
        MonetaryScore

    FROM RFMTiles
),
CustomerSegments AS
(
    SELECT
        CustomerID,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,
        RecencyScore,
        FrequencyScore,
        MonetaryScore,

        CASE
            WHEN RecencyScore >= 4
             AND FrequencyScore >= 4
                THEN 'Champions'

            WHEN RecencyScore >= 3
             AND FrequencyScore >= 4
                THEN 'Loyal Customers'

            WHEN RecencyScore >= 4
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'Potential Loyalists'

            WHEN RecencyScore = 5
             AND FrequencyScore = 1
                THEN 'New Customers'

            WHEN RecencyScore = 4
             AND FrequencyScore = 1
                THEN 'Promising'

            WHEN RecencyScore = 3
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'Need Attention'

            WHEN RecencyScore <= 2
             AND FrequencyScore >= 4
                THEN 'Cannot Lose Them'

            WHEN RecencyScore = 2
             AND FrequencyScore BETWEEN 2 AND 3
                THEN 'At Risk'

            WHEN RecencyScore <= 2
             AND FrequencyScore = 1
                THEN 'Lost'

            ELSE 'Hibernating'
        END AS RFMSegment

    FROM RFMScores
),
SegmentSummary AS
(
    SELECT
        RFMSegment,

        COUNT(*) AS TotalCustomers,

        SUM(MonetaryValue) AS TotalRevenue,

        AVG(
            CAST(RecencyDays AS DECIMAL(18,2))
        ) AS AverageRecencyDays,

        AVG(
            CAST(FrequencyOrders AS DECIMAL(18,2))
        ) AS AverageOrdersPerCustomer,

        AVG(
            CAST(MonetaryValue AS DECIMAL(18,2))
        ) AS AverageRevenuePerCustomer

    FROM CustomerSegments

    GROUP BY RFMSegment
)
SELECT
    RFMSegment,
    TotalCustomers,

    CONCAT(
        CAST(
            100.0 * TotalCustomers
            / NULLIF(SUM(TotalCustomers) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay,

    TotalRevenue,

    CASE
        WHEN ABS(TotalRevenue) >= 1000000000
            THEN CONCAT(
                CAST(TotalRevenue / 1000000000.0 AS DECIMAL(10,2)),
                'B'
            )

        WHEN ABS(TotalRevenue) >= 1000000
            THEN CONCAT(
                CAST(TotalRevenue / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )

        WHEN ABS(TotalRevenue) >= 1000
            THEN CONCAT(
                CAST(TotalRevenue / 1000.0 AS DECIMAL(10,2)),
                'K'
            )

        ELSE CAST(
            CAST(TotalRevenue AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS RevenueDisplay,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueShareDisplay,

    CAST(
        AverageRecencyDays
        AS DECIMAL(18,2)
    ) AS AverageRecencyDays,

    CAST(
        AverageOrdersPerCustomer
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    CAST(
        AverageRevenuePerCustomer
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer

FROM SegmentSummary

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
6. RFM SEGMENT BY LOYALTY MEMBERSHIP

Business Question:
How are loyalty members distributed across behavioral RFM characteristics?

Important:
This shows association only. It does not establish that loyalty membership
caused the behavior.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH CustomerRFMMetrics AS
(
    SELECT
        ord.CustomerID,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(DISTINCT ord.OrderID) AS FrequencyOrders,

        SUM(item.NetSalesAmount) AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
RFMScores AS
(
    SELECT
        CustomerID,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        6 - NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyScore,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
)
SELECT
    CASE
        WHEN customer.IsLoyaltyMember = 1
            THEN 'Loyalty Member'
        ELSE 'Non-Loyalty Member'
    END AS LoyaltyStatus,

    COUNT(*) AS TotalCustomers,

    CAST(
        AVG(CAST(rfm.RecencyDays AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageRecencyDays,

    CAST(
        AVG(CAST(rfm.FrequencyOrders AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageCompletedOrders,

    CAST(
        AVG(CAST(rfm.MonetaryValue AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageCustomerRevenue,

    CAST(
        AVG(CAST(rfm.RecencyScore AS DECIMAL(18,2)))
        AS DECIMAL(10,2)
    ) AS AverageRecencyScore,

    CAST(
        AVG(CAST(rfm.FrequencyScore AS DECIMAL(18,2)))
        AS DECIMAL(10,2)
    ) AS AverageFrequencyScore,

    CAST(
        AVG(CAST(rfm.MonetaryScore AS DECIMAL(18,2)))
        AS DECIMAL(10,2)
    ) AS AverageMonetaryScore

FROM RFMScores AS rfm

INNER JOIN dbo.Customers AS customer
    ON rfm.CustomerID = customer.CustomerID

GROUP BY
    customer.IsLoyaltyMember

ORDER BY AverageCustomerRevenue DESC;
GO


/*=============================================================================
7. RFM BY ACQUISITION CHANNEL

Business Question:
Which acquisition channels are associated with stronger customer value and
repeat-purchase behavior?
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH CustomerRFMMetrics AS
(
    SELECT
        ord.CustomerID,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(DISTINCT ord.OrderID) AS FrequencyOrders,

        SUM(item.NetSalesAmount) AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    customer.AcquisitionChannel,

    COUNT(*) AS TotalPurchasingCustomers,

    CAST(
        AVG(CAST(rfm.RecencyDays AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageRecencyDays,

    CAST(
        AVG(CAST(rfm.FrequencyOrders AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    SUM(rfm.MonetaryValue) AS TotalRevenue,

    CAST(
        AVG(CAST(rfm.MonetaryValue AS DECIMAL(18,2)))
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer,

    CONCAT(
        CAST(
            100.0 * SUM(rfm.MonetaryValue)
            / NULLIF(
                SUM(SUM(rfm.MonetaryValue)) OVER (),
                0
            )
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueContributionDisplay

FROM CustomerRFMMetrics AS rfm

INNER JOIN dbo.Customers AS customer
    ON rfm.CustomerID = customer.CustomerID

GROUP BY
    customer.AcquisitionChannel

ORDER BY
    TotalRevenue DESC;
GO


/*=============================================================================
8. HIGH-VALUE AT-RISK CUSTOMER WATCHLIST

Business Question:
Which historically valuable customers currently show weak recency?

Definition:
- Recency Score <= 2
- Monetary Score >= 4

Purpose:
Provides an actionable retention / reactivation watchlist.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH CustomerRFMMetrics AS
(
    SELECT
        ord.CustomerID,

        MAX(CAST(ord.OrderDateTime AS DATE)) AS LastPurchaseDate,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(DISTINCT ord.OrderID) AS FrequencyOrders,

        SUM(item.NetSalesAmount) AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.CustomerID
),
RFMScores AS
(
    SELECT
        CustomerID,
        LastPurchaseDate,
        RecencyDays,
        FrequencyOrders,
        MonetaryValue,

        6 - NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyScore,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    customer.AcquisitionChannel,
    customer.IsLoyaltyMember,

    rfm.LastPurchaseDate,
    rfm.RecencyDays,
    rfm.FrequencyOrders,
    rfm.MonetaryValue,

    rfm.RecencyScore,
    rfm.FrequencyScore,
    rfm.MonetaryScore,

    CASE
        WHEN rfm.RecencyScore = 1
            THEN 'Critical'

        WHEN rfm.RecencyScore = 2
            THEN 'High'

        ELSE 'Normal'
    END AS ReactivationPriority

FROM RFMScores AS rfm

INNER JOIN dbo.Customers AS customer
    ON rfm.CustomerID = customer.CustomerID

WHERE
    rfm.RecencyScore <= 2
    AND rfm.MonetaryScore >= 4

ORDER BY
    rfm.MonetaryScore DESC,
    rfm.MonetaryValue DESC,
    rfm.RecencyDays DESC;
GO


/*=============================================================================
9. RFM SCORE DISTRIBUTION

Business Question:
How are customers distributed across total RFM scores?

Possible Total Score:
3 through 15.
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH CustomerRFMMetrics AS
(
    SELECT
        ord.CustomerID,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(DISTINCT ord.OrderID) AS FrequencyOrders,

        SUM(item.NetSalesAmount) AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.CustomerID
),
RFMScores AS
(
    SELECT
        CustomerID,

        6 - NTILE(5) OVER
        (
            ORDER BY RecencyDays DESC, CustomerID
        ) AS RecencyScore,

        NTILE(5) OVER
        (
            ORDER BY FrequencyOrders ASC, CustomerID
        ) AS FrequencyScore,

        NTILE(5) OVER
        (
            ORDER BY MonetaryValue ASC, CustomerID
        ) AS MonetaryScore

    FROM CustomerRFMMetrics
),
ScoreDistribution AS
(
    SELECT
        RecencyScore
            + FrequencyScore
            + MonetaryScore AS RFMTotalScore,

        COUNT(*) AS TotalCustomers

    FROM RFMScores

    GROUP BY
        RecencyScore
        + FrequencyScore
        + MonetaryScore
)
SELECT
    RFMTotalScore,
    TotalCustomers,

    CONCAT(
        CAST(
            100.0 * TotalCustomers
            / NULLIF(SUM(TotalCustomers) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay

FROM ScoreDistribution

ORDER BY RFMTotalScore DESC;
GO


/*=============================================================================
10. RFM VALIDATION / CONTROL TOTALS

Purpose:
Validate that every eligible purchasing customer receives exactly one RFM row.

Expected:
EligiblePurchasingCustomers = RFMCustomerCount
=============================================================================*/

DECLARE @AnalysisDate DATE;

SELECT
    @AnalysisDate =
        DATEADD(
            DAY,
            1,
            MAX(CAST(ord.OrderDateTime AS DATE))
        )
FROM dbo.Orders AS ord
WHERE ord.OrderStatus = 'Completed';


WITH EligibleCustomers AS
(
    SELECT DISTINCT
        ord.CustomerID

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerRFM AS
(
    SELECT
        ord.CustomerID,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS RecencyDays,

        COUNT(DISTINCT ord.OrderID) AS FrequencyOrders,

        SUM(item.NetSalesAmount) AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    (
        SELECT COUNT(*)
        FROM EligibleCustomers
    ) AS EligiblePurchasingCustomers,

    (
        SELECT COUNT(*)
        FROM CustomerRFM
    ) AS RFMCustomerCount,

    (
        SELECT COUNT(*)
        FROM CustomerRFM
        WHERE
               RecencyDays IS NULL
            OR FrequencyOrders IS NULL
            OR MonetaryValue IS NULL
    ) AS CustomersWithMissingRFM,

    CASE
        WHEN
            (SELECT COUNT(*) FROM EligibleCustomers)
            =
            (SELECT COUNT(*) FROM CustomerRFM)

            AND

            (
                SELECT COUNT(*)
                FROM CustomerRFM
                WHERE
                       RecencyDays IS NULL
                    OR FrequencyOrders IS NULL
                    OR MonetaryValue IS NULL
            ) = 0

            THEN 'PASS'

        ELSE 'CHECK'

    END AS RFMValidationStatus;
GO


/*=============================================================================
END OF SCRIPT

07_rfm_analysis.sql Coverage
----------------------------
01. Reproducible Analysis Date
02. Customer RFM Base Metrics
03. RFM Scoring
04. Customer Segmentation
05. Segment Summary
06. Loyalty vs RFM
07. Acquisition Channel vs RFM
08. High-Value At-Risk Watchlist
09. RFM Score Distribution
10. RFM Validation

Core Techniques Demonstrated
----------------------------
- CTEs
- Multi-stage analytical transformations
- COUNT DISTINCT
- MIN / MAX / SUM / AVG
- DATEDIFF
- NTILE
- CASE WHEN
- Window functions
- Conditional segmentation
- NULLIF
- Customer-level aggregation
- Control totals

Next Script:
08_cohort_retention.sql
=============================================================================*/