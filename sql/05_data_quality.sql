/*
===============================================================================
Project  : Emirates Retail Group (ERG)
Database : BusinessAnalyticsDB
Script   : 05_data_quality.sql
Purpose  : Complete Post-Load Data Quality Validation
===============================================================================
*/

USE BusinessAnalyticsDB;
GO

SET NOCOUNT ON;
GO

PRINT '============================================================';
PRINT 'ERG DATABASE QUALITY VALIDATION';
PRINT '============================================================';
GO


/*=============================================================================
1. DATABASE INFORMATION
=============================================================================*/

SELECT
    DB_NAME() AS CurrentDatabase,
    @@SERVERNAME AS ServerName,
    SUSER_SNAME() AS LoginName;
GO


/*=============================================================================
2. TABLE ROW COUNTS
=============================================================================*/

PRINT '';
PRINT 'TABLE ROW COUNTS';
PRINT '------------------------------------------------------------';

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    SUM(p.rows) AS TotalRows
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
INNER JOIN sys.partitions AS p
    ON t.object_id = p.object_id
   AND p.index_id IN (0, 1)
WHERE
    s.name = 'dbo'
GROUP BY
    s.name,
    t.name
ORDER BY
    t.name;
GO


/*=============================================================================
3. BUSINESS IDENTIFIER DUPLICATES
=============================================================================*/

PRINT '';
PRINT 'BUSINESS IDENTIFIER DUPLICATES';
PRINT 'Expected: All 0';
PRINT '------------------------------------------------------------';

SELECT
    'CustomerNumber' AS CheckName,
    COUNT(*) AS FailedRows
FROM
(
    SELECT CustomerNumber
    FROM dbo.Customers
    GROUP BY CustomerNumber
    HAVING COUNT(*) > 1
) AS x

UNION ALL

SELECT
    'Product SKU',
    COUNT(*)
FROM
(
    SELECT SKU
    FROM dbo.Products
    GROUP BY SKU
    HAVING COUNT(*) > 1
) AS x

UNION ALL

SELECT
    'OrderNumber',
    COUNT(*)
FROM
(
    SELECT OrderNumber
    FROM dbo.Orders
    GROUP BY OrderNumber
    HAVING COUNT(*) > 1
) AS x

UNION ALL

SELECT
    'PurchaseOrderNumber',
    COUNT(*)
FROM
(
    SELECT PurchaseOrderNumber
    FROM dbo.PurchaseOrders
    GROUP BY PurchaseOrderNumber
    HAVING COUNT(*) > 1
) AS x

UNION ALL

SELECT
    'Payment TransactionReference',
    COUNT(*)
FROM
(
    SELECT TransactionReference
    FROM dbo.Payments
    GROUP BY TransactionReference
    HAVING COUNT(*) > 1
) AS x;
GO


/*=============================================================================
4. CUSTOMER MISSINGNESS
=============================================================================*/

PRINT '';
PRINT 'CUSTOMER OPTIONAL MISSINGNESS';
PRINT 'Informational';
PRINT '------------------------------------------------------------';

SELECT
    COUNT(*) AS Customers,

    SUM(
        CASE
            WHEN Gender IS NULL
            THEN 1
            ELSE 0
        END
    ) AS MissingGender,

    CAST(
        100.0
        *
        SUM(
            CASE
                WHEN Gender IS NULL
                THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(COUNT(*), 0)
        AS DECIMAL(6,2)
    ) AS MissingGenderPct,

    SUM(
        CASE
            WHEN DateOfBirth IS NULL
            THEN 1
            ELSE 0
        END
    ) AS MissingDOB,

    CAST(
        100.0
        *
        SUM(
            CASE
                WHEN DateOfBirth IS NULL
                THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(COUNT(*), 0)
        AS DECIMAL(6,2)
    ) AS MissingDOBPct,

    SUM(
        CASE
            WHEN NationalityGroup IS NULL
            THEN 1
            ELSE 0
        END
    ) AS MissingNationality

FROM dbo.Customers;
GO


/*=============================================================================
5. PRODUCT HIERARCHY
=============================================================================*/

PRINT '';
PRINT 'PRODUCT HIERARCHY CHECK';
PRINT 'Expected: 0';
PRINT '------------------------------------------------------------';

SELECT
    COUNT(*) AS InvalidProductHierarchy
FROM dbo.Products AS p
LEFT JOIN dbo.Subcategories AS sc
    ON p.SubcategoryID = sc.SubcategoryID
LEFT JOIN dbo.Categories AS c
    ON sc.CategoryID = c.CategoryID
LEFT JOIN dbo.Departments AS d
    ON c.DepartmentID = d.DepartmentID
LEFT JOIN dbo.Brands AS b
    ON p.BrandID = b.BrandID
WHERE
       sc.SubcategoryID IS NULL
    OR c.CategoryID IS NULL
    OR d.DepartmentID IS NULL
    OR b.BrandID IS NULL;
GO


/*=============================================================================
6. CUSTOMER DATE CHECK
=============================================================================*/

PRINT '';
PRINT 'CUSTOMER DATE CHECK';
PRINT 'Expected: 0 / 0';
PRINT '------------------------------------------------------------';

SELECT
    SUM(
        CASE
            WHEN LoyaltyJoinDate < JoinDate
            THEN 1
            ELSE 0
        END
    ) AS LoyaltyBeforeJoin,

    SUM(
        CASE
            WHEN IsLoyaltyMember = 0
             AND LoyaltyJoinDate IS NOT NULL
            THEN 1
            ELSE 0
        END
    ) AS NonMemberWithLoyaltyDate
FROM dbo.Customers;
GO


/*=============================================================================
7. ORDER STRUCTURE
=============================================================================*/

PRINT '';
PRINT 'ORDER STRUCTURE';
PRINT 'Expected: All 0';
PRINT '------------------------------------------------------------';

SELECT
    SUM(
        CASE
            WHEN ChannelID = 1
             AND StoreID IS NULL
            THEN 1 ELSE 0
        END
    ) AS StoreOrderWithoutStore,

    SUM(
        CASE
            WHEN ChannelID = 1
             AND ShippingAddressID IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS StoreOrderWithShippingAddress,

    SUM(
        CASE
            WHEN ChannelID = 2
             AND StoreID IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS EcommerceOrderWithStore,

    SUM(
        CASE
            WHEN ChannelID = 2
             AND ShippingAddressID IS NULL
            THEN 1 ELSE 0
        END
    ) AS EcommerceOrderWithoutAddress
FROM dbo.Orders;
GO


/*=============================================================================
8. ORDER BEFORE CUSTOMER JOIN
=============================================================================*/

SELECT
    COUNT(*) AS OrdersBeforeCustomerJoin
FROM dbo.Orders AS o
INNER JOIN dbo.Customers AS c
    ON o.CustomerID = c.CustomerID
WHERE
    CAST(o.OrderDateTime AS DATE)
    < c.JoinDate;
GO


/*=============================================================================
9. COMPLETED ORDERS WITHOUT ITEMS
=============================================================================*/

SELECT
    COUNT(*) AS CompletedOrdersWithoutItems
FROM dbo.Orders AS o
WHERE
    o.OrderStatus = 'Completed'
    AND NOT EXISTS
    (
        SELECT 1
        FROM dbo.OrderItems AS oi
        WHERE oi.OrderID = o.OrderID
    );
GO


/*=============================================================================
10. CANCELLED ORDERS WITH ITEMS
=============================================================================*/

SELECT
    COUNT(*) AS CancelledOrdersWithItems
FROM dbo.Orders AS o
WHERE
    o.OrderStatus = 'Cancelled'
    AND EXISTS
    (
        SELECT 1
        FROM dbo.OrderItems AS oi
        WHERE oi.OrderID = o.OrderID
    );
GO


/*=============================================================================
11. PRODUCT SALES DATES
=============================================================================*/

SELECT
    SUM(
        CASE
            WHEN CAST(o.OrderDateTime AS DATE)
                 < p.LaunchDate
            THEN 1
            ELSE 0
        END
    ) AS SalesBeforeLaunch,

    SUM(
        CASE
            WHEN p.DiscontinuedDate IS NOT NULL
             AND CAST(o.OrderDateTime AS DATE)
                 > p.DiscontinuedDate
            THEN 1
            ELSE 0
        END
    ) AS SalesAfterDiscontinuation

FROM dbo.OrderItems AS oi

INNER JOIN dbo.Orders AS o
    ON oi.OrderID = o.OrderID

INNER JOIN dbo.Products AS p
    ON oi.ProductID = p.ProductID;
GO


/*=============================================================================
12. FINANCIAL FORMULAS
=============================================================================*/

PRINT '';
PRINT 'ORDER ITEM FINANCIAL VALIDATION';
PRINT 'Expected: 0';
PRINT '------------------------------------------------------------';

SELECT
    COUNT(*) AS FinancialFormulaErrors
FROM dbo.OrderItems
WHERE
       ABS(
            GrossSalesAmount
            - ROUND(
                Quantity * UnitListPrice,
                2
            )
       ) > 0.01

    OR ABS(
            DiscountAmount
            - ROUND(
                GrossSalesAmount * DiscountRate,
                2
            )
       ) > 0.01

    OR ABS(
            NetSalesAmount
            - (
                GrossSalesAmount
                - DiscountAmount
            )
       ) > 0.01

    OR ABS(
            COGSAmount
            - ROUND(
                Quantity * UnitCost,
                2
            )
       ) > 0.01

    OR ABS(
            GrossProfitAmount
            - (
                NetSalesAmount
                - COGSAmount
            )
       ) > 0.01;
GO


/*=============================================================================
13. COMMERCIAL CONTROL TOTALS
=============================================================================*/

PRINT '';
PRINT 'COMMERCIAL CONTROL TOTALS';
PRINT '------------------------------------------------------------';

SELECT
    COUNT(*) AS OrderItems,

    COUNT(
        DISTINCT OrderID
    ) AS OrdersWithItems,

    SUM(
        Quantity
    ) AS UnitsSold,

    CAST(
        SUM(GrossSalesAmount)
        AS DECIMAL(18,2)
    ) AS GrossSales,

    CAST(
        SUM(DiscountAmount)
        AS DECIMAL(18,2)
    ) AS DiscountAmount,

    CAST(
        SUM(NetSalesAmount)
        AS DECIMAL(18,2)
    ) AS NetRevenueBeforeReturns,

    CAST(
        SUM(COGSAmount)
        AS DECIMAL(18,2)
    ) AS COGSBeforeReturns,

    CAST(
        SUM(GrossProfitAmount)
        AS DECIMAL(18,2)
    ) AS GrossProfitBeforeReturns,

    CAST(
        100.0
        * SUM(GrossProfitAmount)
        /
        NULLIF(
            SUM(NetSalesAmount),
            0
        )
        AS DECIMAL(8,2)
    ) AS GrossMarginPct

FROM dbo.OrderItems;
GO


/*=============================================================================
14. NEGATIVE PROFIT LINES
=============================================================================*/

PRINT '';
PRINT 'NEGATIVE PROFIT LINES';
PRINT 'Warning only';
PRINT '------------------------------------------------------------';

SELECT
    COUNT(*) AS NegativeProfitLines,

    CAST(
        SUM(GrossProfitAmount)
        AS DECIMAL(18,2)
    ) AS NegativeProfitValue

FROM dbo.OrderItems

WHERE
    GrossProfitAmount < 0;
GO


/*=============================================================================
15. RETURNS EXCEEDING SOLD QUANTITY
=============================================================================*/

WITH ReturnTotals AS
(
    SELECT
        OrderItemID,
        SUM(ReturnQuantity)
            AS ReturnedQuantity
    FROM dbo.Returns
    GROUP BY
        OrderItemID
)
SELECT
    COUNT(*) AS ReturnsExceedingSoldQuantity
FROM ReturnTotals AS rt
INNER JOIN dbo.OrderItems AS oi
    ON rt.OrderItemID = oi.OrderItemID
WHERE
    rt.ReturnedQuantity > oi.Quantity;
GO


/*=============================================================================
16. RETURN BEFORE ORDER
=============================================================================*/

SELECT
    COUNT(*) AS ReturnsBeforeOrder
FROM dbo.Returns AS r
INNER JOIN dbo.OrderItems AS oi
    ON r.OrderItemID = oi.OrderItemID
INNER JOIN dbo.Orders AS o
    ON oi.OrderID = o.OrderID
WHERE
    r.ReturnDate
    < CAST(
        o.OrderDateTime
        AS DATE
    );
GO


/*=============================================================================
17. RETURN VALUE VALIDATION
=============================================================================*/

SELECT
    COUNT(*) AS ReturnValueErrors
FROM dbo.Returns AS r
INNER JOIN dbo.OrderItems AS oi
    ON r.OrderItemID = oi.OrderItemID
WHERE
    ABS(
        r.RefundAmount
        -
        ROUND(
            r.ReturnQuantity
            * oi.UnitSellingPrice,
            2
        )
    ) > 0.01;
GO


/*=============================================================================
18. RETURN TOTALS
=============================================================================*/

SELECT
    COUNT(*) AS ReturnRecords,

    COUNT(
        DISTINCT OrderItemID
    ) AS ReturnedOrderItems,

    SUM(
        ReturnQuantity
    ) AS ReturnedUnits,

    CAST(
        SUM(RefundAmount)
        AS DECIMAL(18,2)
    ) AS ReturnedSalesValue

FROM dbo.Returns;
GO


/*=============================================================================
19. PAYMENT COVERAGE
=============================================================================*/

SELECT
    COUNT(*) AS CompletedOrdersWithoutSuccessfulPayment
FROM dbo.Orders AS o
WHERE
    o.OrderStatus = 'Completed'
    AND NOT EXISTS
    (
        SELECT 1
        FROM dbo.Payments AS p
        WHERE
            p.OrderID = o.OrderID
            AND p.PaymentStatus = 'Successful'
    );
GO


/*=============================================================================
20. PAYMENT VALUE
=============================================================================*/

WITH OrderValues AS
(
    SELECT
        OrderID,
        SUM(NetSalesAmount)
            AS OrderValue
    FROM dbo.OrderItems
    GROUP BY
        OrderID
),
PaymentValues AS
(
    SELECT
        OrderID,

        SUM(
            CASE
                WHEN PaymentStatus = 'Successful'
                THEN Amount
                ELSE 0
            END
        ) AS PaymentValue

    FROM dbo.Payments

    GROUP BY
        OrderID
)
SELECT
    COUNT(*) AS PaymentValueMismatches
FROM dbo.Orders AS o
INNER JOIN OrderValues AS ov
    ON o.OrderID = ov.OrderID
LEFT JOIN PaymentValues AS pv
    ON o.OrderID = pv.OrderID
WHERE
    o.OrderStatus = 'Completed'
    AND ABS(
        ov.OrderValue
        - COALESCE(
            pv.PaymentValue,
            0
        )
    ) > 0.01;
GO


/*=============================================================================
21. E-COMMERCE CASH
=============================================================================*/

SELECT
    COUNT(*) AS EcommerceCashPayments
FROM dbo.Payments AS p
INNER JOIN dbo.Orders AS o
    ON p.OrderID = o.OrderID
WHERE
    o.ChannelID = 2
    AND p.PaymentMethod = 'Cash';
GO


/*=============================================================================
22. PAYMENT DATE
=============================================================================*/

SELECT
    COUNT(*) AS PaymentsBeforeOrder
FROM dbo.Payments AS p
INNER JOIN dbo.Orders AS o
    ON p.OrderID = o.OrderID
WHERE
    p.PaymentDateTime < o.OrderDateTime;
GO


/*=============================================================================
23. E-COMMERCE SHIPMENT COVERAGE
=============================================================================*/

SELECT
    COUNT(*) AS EcommerceOrdersWithoutShipment
FROM dbo.Orders AS o
WHERE
    o.ChannelID = 2
    AND o.OrderStatus = 'Completed'
    AND NOT EXISTS
    (
        SELECT 1
        FROM dbo.Shipments AS s
        WHERE s.OrderID = o.OrderID
    );
GO


/*=============================================================================
24. INVALID SHIPPED ORDERS
=============================================================================*/

SELECT
    COUNT(*) AS IneligibleOrdersWithShipment
FROM dbo.Orders AS o
WHERE
    (
        o.ChannelID <> 2
        OR o.OrderStatus <> 'Completed'
    )
    AND EXISTS
    (
        SELECT 1
        FROM dbo.Shipments AS s
        WHERE s.OrderID = o.OrderID
    );
GO


/*=============================================================================
25. SHIPMENT DATES
=============================================================================*/

SELECT
    SUM(
        CASE
            WHEN s.ShippedDateTime < o.OrderDateTime
            THEN 1
            ELSE 0
        END
    ) AS ShipmentsBeforeOrder,

    SUM(
        CASE
            WHEN s.DeliveredDateTime <= s.ShippedDateTime
            THEN 1
            ELSE 0
        END
    ) AS DeliveryBeforeOrAtShipment

FROM dbo.Shipments AS s

INNER JOIN dbo.Orders AS o
    ON s.OrderID = o.OrderID;
GO


/*=============================================================================
26. SHIPMENT STATUS
=============================================================================*/

SELECT
    COUNT(*) AS ShipmentStatusMismatch
FROM dbo.Shipments
WHERE
    (
        CAST(
            DeliveredDateTime
            AS DATE
        ) > PromisedDeliveryDate

        AND ShipmentStatus <> 'Delayed'
    )
    OR
    (
        CAST(
            DeliveredDateTime
            AS DATE
        ) <= PromisedDeliveryDate

        AND ShipmentStatus <> 'Delivered'
    );
GO


/*=============================================================================
27. INVENTORY LOCATION
=============================================================================*/

SELECT
    COUNT(*) AS InvalidInventoryLocations
FROM dbo.InventorySnapshots
WHERE NOT
(
    (
        StoreID IS NOT NULL
        AND WarehouseID IS NULL
    )
    OR
    (
        StoreID IS NULL
        AND WarehouseID IS NOT NULL
    )
);
GO


/*=============================================================================
28. INVENTORY QUANTITY
=============================================================================*/

SELECT
    COUNT(*) AS InvalidInventoryQuantities
FROM dbo.InventorySnapshots
WHERE
       OnHandQuantity < 0
    OR ReservedQuantity < 0
    OR AvailableQuantity < 0
    OR ReorderPoint < 0
    OR SafetyStock < 0
    OR AvailableQuantity
       <> OnHandQuantity - ReservedQuantity;
GO


/*=============================================================================
29. INVENTORY DUPLICATE GRAIN
=============================================================================*/

SELECT
    COUNT(*) AS DuplicateInventoryGrains
FROM
(
    SELECT
        SnapshotDate,
        ProductID,
        StoreID,
        WarehouseID
    FROM dbo.InventorySnapshots
    GROUP BY
        SnapshotDate,
        ProductID,
        StoreID,
        WarehouseID
    HAVING
        COUNT(*) > 1
) AS x;
GO


/*=============================================================================
30. INVENTORY SUMMARY
=============================================================================*/

SELECT
    COUNT(*) AS InventoryRows,

    SUM(
        CASE
            WHEN AvailableQuantity = 0
            THEN 1
            ELSE 0
        END
    ) AS StockoutRows,

    SUM(
        CASE
            WHEN AvailableQuantity > 0
             AND AvailableQuantity <= ReorderPoint
            THEN 1
            ELSE 0
        END
    ) AS LowStockRows,

    CAST(
        SUM(
            OnHandQuantity * UnitCost
        )
        AS DECIMAL(18,2)
    ) AS InventoryValue

FROM dbo.InventorySnapshots;
GO


/*=============================================================================
31. PROCUREMENT AMOUNT
=============================================================================*/

SELECT
    COUNT(*) AS PurchaseOrderAmountErrors
FROM dbo.PurchaseOrderItems
WHERE
    ABS(
        OrderedAmount
        -
        ROUND(
            OrderedQuantity
            * UnitPurchaseCost,
            2
        )
    ) > 0.01;
GO


/*=============================================================================
32. PROCUREMENT RECEIPT QUANTITY
=============================================================================*/

WITH ReceiptTotals AS
(
    SELECT
        PurchaseOrderItemID,

        SUM(
            ReceivedQuantity
        ) AS ReceivedQuantity

    FROM dbo.GoodsReceipts

    GROUP BY
        PurchaseOrderItemID
)
SELECT
    COUNT(*) AS ReceiptQuantityMismatches
FROM dbo.PurchaseOrderItems AS poi
LEFT JOIN ReceiptTotals AS rt
    ON poi.PurchaseOrderItemID
     = rt.PurchaseOrderItemID
WHERE
    poi.OrderedQuantity
    <>
    COALESCE(
        rt.ReceivedQuantity,
        0
    );
GO


/*=============================================================================
33. PROCUREMENT DATES
=============================================================================*/

SELECT
    COUNT(*) AS ReceiptsBeforePurchaseOrder
FROM dbo.GoodsReceipts AS gr
INNER JOIN dbo.PurchaseOrderItems AS poi
    ON gr.PurchaseOrderItemID
     = poi.PurchaseOrderItemID
INNER JOIN dbo.PurchaseOrders AS po
    ON poi.PurchaseOrderID
     = po.PurchaseOrderID
WHERE
    gr.ReceiptDate < po.OrderDate;
GO


/*=============================================================================
34. PROCUREMENT REJECTIONS
=============================================================================*/

SELECT
    COUNT(*) AS InvalidRejectedQuantities
FROM dbo.GoodsReceipts
WHERE
       RejectedQuantity < 0
    OR RejectedQuantity > ReceivedQuantity;
GO


/*=============================================================================
35. A/B EXPERIMENT RESULTS
=============================================================================*/

PRINT '';
PRINT 'A/B EXPERIMENT RESULTS';
PRINT '------------------------------------------------------------';

SELECT
    ExperimentGroup,

    COUNT(*) AS Customers,

    SUM(
        CASE
            WHEN Converted = 1
            THEN 1
            ELSE 0
        END
    ) AS Conversions,

    CAST(
        100.0
        *
        SUM(
            CASE
                WHEN Converted = 1
                THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(
            COUNT(*),
            0
        )
        AS DECIMAL(8,4)
    ) AS ConversionRatePct

FROM dbo.CampaignCustomers

WHERE
    CampaignID = 12

GROUP BY
    ExperimentGroup

ORDER BY
    ExperimentGroup;
GO


/*=============================================================================
36. A/B DUPLICATES
=============================================================================*/

SELECT
    COUNT(*) AS DuplicateExperimentAssignments
FROM
(
    SELECT
        CampaignID,
        CustomerID
    FROM dbo.CampaignCustomers
    WHERE
        CampaignID = 12
    GROUP BY
        CampaignID,
        CustomerID
    HAVING
        COUNT(*) > 1
) AS x;
GO


/*=============================================================================
37. A/B OUTCOME INTEGRITY
=============================================================================*/

SELECT
    COUNT(*) AS InvalidExperimentOutcomes
FROM dbo.CampaignCustomers AS cc
INNER JOIN dbo.MarketingCampaigns AS mc
    ON cc.CampaignID = mc.CampaignID
WHERE
    cc.CampaignID = 12
    AND
    (
        (
            cc.Converted = 1
            AND cc.ConversionDate IS NULL
        )
        OR
        (
            cc.Converted = 0
            AND cc.ConversionDate IS NOT NULL
        )
        OR
        (
            cc.ConversionDate < cc.AssignedDate
        )
        OR
        (
            cc.ConversionDate > mc.EndDate
        )
    );
GO


/*=============================================================================
38. CALENDAR
=============================================================================*/

SELECT
    MIN([Date]) AS FirstDate,

    MAX([Date]) AS LastDate,

    COUNT(*) AS CalendarRows,

    DATEDIFF(
        DAY,
        MIN([Date]),
        MAX([Date])
    )
    + 1
    - COUNT(*) AS MissingCalendarDays

FROM dbo.Calendar;
GO


/*=============================================================================
39. FINAL CRITICAL QUALITY SUMMARY
=============================================================================*/

PRINT '';
PRINT '============================================================';
PRINT 'CRITICAL DATA QUALITY SUMMARY';
PRINT 'ALL FailedRows MUST BE 0';
PRINT '============================================================';


WITH
ReturnTotals AS
(
    SELECT
        r.OrderItemID,

        SUM(
            r.ReturnQuantity
        ) AS ReturnedQuantity,

        MAX(
            oi.Quantity
        ) AS SoldQuantity

    FROM dbo.Returns AS r

    INNER JOIN dbo.OrderItems AS oi
        ON r.OrderItemID = oi.OrderItemID

    GROUP BY
        r.OrderItemID
),

ReceiptTotals AS
(
    SELECT
        PurchaseOrderItemID,

        SUM(
            ReceivedQuantity
        ) AS ReceivedQuantity

    FROM dbo.GoodsReceipts

    GROUP BY
        PurchaseOrderItemID
),

OrderValues AS
(
    SELECT
        OrderID,

        SUM(
            NetSalesAmount
        ) AS OrderValue

    FROM dbo.OrderItems

    GROUP BY
        OrderID
),

PaymentValues AS
(
    SELECT
        OrderID,

        SUM(
            CASE
                WHEN PaymentStatus = 'Successful'
                THEN Amount
                ELSE 0
            END
        ) AS PaymentValue

    FROM dbo.Payments

    GROUP BY
        OrderID
),

QualityChecks AS
(
    /* DQ-001 */
    SELECT
        'DQ-001' AS CheckID,
        'Order financial formulas'
            AS CheckName,
        COUNT(*) AS FailedRows
    FROM dbo.OrderItems
    WHERE
           ABS(
                GrossSalesAmount
                - ROUND(
                    Quantity
                    * UnitListPrice,
                    2
                )
           ) > 0.01

        OR ABS(
                DiscountAmount
                - ROUND(
                    GrossSalesAmount
                    * DiscountRate,
                    2
                )
           ) > 0.01

        OR ABS(
                NetSalesAmount
                - (
                    GrossSalesAmount
                    - DiscountAmount
                )
           ) > 0.01

        OR ABS(
                COGSAmount
                - ROUND(
                    Quantity
                    * UnitCost,
                    2
                )
           ) > 0.01

        OR ABS(
                GrossProfitAmount
                - (
                    NetSalesAmount
                    - COGSAmount
                )
           ) > 0.01

    UNION ALL

    /* DQ-002 */
    SELECT
        'DQ-002',
        'Completed orders without items',
        COUNT(*)
    FROM dbo.Orders AS o
    WHERE
        o.OrderStatus = 'Completed'
        AND NOT EXISTS
        (
            SELECT 1
            FROM dbo.OrderItems AS oi
            WHERE
                oi.OrderID = o.OrderID
        )

    UNION ALL

    /* DQ-003 */
    SELECT
        'DQ-003',
        'Orders before customer join',
        COUNT(*)
    FROM dbo.Orders AS o
    INNER JOIN dbo.Customers AS c
        ON o.CustomerID = c.CustomerID
    WHERE
        CAST(
            o.OrderDateTime
            AS DATE
        ) < c.JoinDate

    UNION ALL

    /* DQ-004 */
    SELECT
        'DQ-004',
        'Returns exceeding sold quantity',
        COUNT(*)
    FROM ReturnTotals
    WHERE
        ReturnedQuantity > SoldQuantity

    UNION ALL

    /* DQ-005 */
    SELECT
        'DQ-005',
        'Returns before original order',
        COUNT(*)
    FROM dbo.Returns AS r
    INNER JOIN dbo.OrderItems AS oi
        ON r.OrderItemID = oi.OrderItemID
    INNER JOIN dbo.Orders AS o
        ON oi.OrderID = o.OrderID
    WHERE
        r.ReturnDate
        <
        CAST(
            o.OrderDateTime
            AS DATE
        )

    UNION ALL

    /* DQ-006 */
    SELECT
        'DQ-006',
        'Completed orders without successful payment',
        COUNT(*)
    FROM dbo.Orders AS o
    WHERE
        o.OrderStatus = 'Completed'
        AND NOT EXISTS
        (
            SELECT 1
            FROM dbo.Payments AS p
            WHERE
                p.OrderID = o.OrderID
                AND p.PaymentStatus = 'Successful'
        )

    UNION ALL

    /* DQ-007 */
    SELECT
        'DQ-007',
        'E-commerce orders without shipment',
        COUNT(*)
    FROM dbo.Orders AS o
    WHERE
        o.ChannelID = 2
        AND o.OrderStatus = 'Completed'
        AND NOT EXISTS
        (
            SELECT 1
            FROM dbo.Shipments AS s
            WHERE
                s.OrderID = o.OrderID
        )

    UNION ALL

    /* DQ-008 */
    SELECT
        'DQ-008',
        'Invalid inventory locations',
        COUNT(*)
    FROM dbo.InventorySnapshots
    WHERE NOT
    (
        (
            StoreID IS NOT NULL
            AND WarehouseID IS NULL
        )
        OR
        (
            StoreID IS NULL
            AND WarehouseID IS NOT NULL
        )
    )

    UNION ALL

    /* DQ-009 */
    SELECT
        'DQ-009',
        'Invalid inventory quantity reconciliation',
        COUNT(*)
    FROM dbo.InventorySnapshots
    WHERE
        AvailableQuantity
        <>
        OnHandQuantity
        - ReservedQuantity

    UNION ALL

    /* DQ-010 */
    SELECT
        'DQ-010',
        'Procurement receipt quantity mismatch',
        COUNT(*)
    FROM dbo.PurchaseOrderItems AS poi
    LEFT JOIN ReceiptTotals AS rt
        ON poi.PurchaseOrderItemID
         = rt.PurchaseOrderItemID
    WHERE
        poi.OrderedQuantity
        <>
        COALESCE(
            rt.ReceivedQuantity,
            0
        )

    UNION ALL

    /* DQ-011 */
    SELECT
        'DQ-011',
        'Invalid A/B experiment outcome dates',
        COUNT(*)
    FROM dbo.CampaignCustomers AS cc
    INNER JOIN dbo.MarketingCampaigns AS mc
        ON cc.CampaignID = mc.CampaignID
    WHERE
        cc.CampaignID = 12
        AND
        (
            (
                cc.Converted = 1
                AND cc.ConversionDate IS NULL
            )
            OR
            (
                cc.Converted = 0
                AND cc.ConversionDate IS NOT NULL
            )
            OR
            (
                cc.ConversionDate
                < cc.AssignedDate
            )
            OR
            (
                cc.ConversionDate
                > mc.EndDate
            )
        )

    UNION ALL

    /* DQ-012 */
    SELECT
        'DQ-012',
        'Payment value mismatch',
        COUNT(*)
    FROM dbo.Orders AS o
    INNER JOIN OrderValues AS ov
        ON o.OrderID = ov.OrderID
    LEFT JOIN PaymentValues AS pv
        ON o.OrderID = pv.OrderID
    WHERE
        o.OrderStatus = 'Completed'
        AND ABS(
            ov.OrderValue
            -
            COALESCE(
                pv.PaymentValue,
                0
            )
        ) > 0.01

    UNION ALL

    /* DQ-013 */
    SELECT
        'DQ-013',
        'Shipment temporal errors',
        COUNT(*)
    FROM dbo.Shipments AS s
    INNER JOIN dbo.Orders AS o
        ON s.OrderID = o.OrderID
    WHERE
        s.ShippedDateTime
        < o.OrderDateTime
        OR
        s.DeliveredDateTime
        <= s.ShippedDateTime

    UNION ALL

    /* DQ-014 */
    SELECT
        'DQ-014',
        'Inventory duplicate grain',
        COUNT(*)
    FROM
    (
        SELECT
            SnapshotDate,
            ProductID,
            StoreID,
            WarehouseID
        FROM dbo.InventorySnapshots
        GROUP BY
            SnapshotDate,
            ProductID,
            StoreID,
            WarehouseID
        HAVING
            COUNT(*) > 1
    ) AS d

    UNION ALL

    /* DQ-015 */
    SELECT
        'DQ-015',
        'Return refund value mismatch',
        COUNT(*)
    FROM dbo.Returns AS r
    INNER JOIN dbo.OrderItems AS oi
        ON r.OrderItemID = oi.OrderItemID
    WHERE
        ABS(
            r.RefundAmount
            -
            ROUND(
                r.ReturnQuantity
                * oi.UnitSellingPrice,
                2
            )
        ) > 0.01

    UNION ALL

    /* DQ-016 */
    SELECT
        'DQ-016',
        'Procurement amount mismatch',
        COUNT(*)
    FROM dbo.PurchaseOrderItems
    WHERE
        ABS(
            OrderedAmount
            -
            ROUND(
                OrderedQuantity
                * UnitPurchaseCost,
                2
            )
        ) > 0.01

    UNION ALL

    /* DQ-017 */
    SELECT
        'DQ-017',
        'Shipment status mismatch',
        COUNT(*)
    FROM dbo.Shipments
    WHERE
        (
            CAST(
                DeliveredDateTime
                AS DATE
            )
            > PromisedDeliveryDate
            AND ShipmentStatus <> 'Delayed'
        )
        OR
        (
            CAST(
                DeliveredDateTime
                AS DATE
            )
            <= PromisedDeliveryDate
            AND ShipmentStatus <> 'Delivered'
        )

    UNION ALL

    /* DQ-018 */
    SELECT
        'DQ-018',
        'Calendar missing days',
        DATEDIFF(
            DAY,
            MIN([Date]),
            MAX([Date])
        )
        + 1
        - COUNT(*)
    FROM dbo.Calendar
)

SELECT
    CheckID,
    CheckName,
    FailedRows,

    CASE
        WHEN FailedRows = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS Status

FROM QualityChecks

ORDER BY
    CheckID;
GO


PRINT '';
PRINT '============================================================';
PRINT 'END OF ERG DATA QUALITY VALIDATION';
PRINT 'DQ-001 through DQ-018 should all be PASS.';
PRINT '============================================================';
GO