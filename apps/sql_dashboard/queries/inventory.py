"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/inventory.py
Purpose     : Current inventory, stock health and inventory value analytics
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Shared Current Inventory Filter
# =============================================================================

INVENTORY_FILTER = """
    (
        :store_id IS NULL
        OR inventory.StoreID = :store_id
    )

    AND (
        :department_id IS NULL
        OR department.DepartmentID = :department_id
    )

    AND (
        :category_id IS NULL
        OR category.CategoryID = :category_id
    )

    AND (
        :brand_id IS NULL
        OR brand.BrandID = :brand_id
    )
"""


def _params(
    store_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):
    return {
        "store_id": store_id,
        "department_id": department_id,
        "category_id": category_id,
        "brand_id": brand_id,
    }


# =============================================================================
# 1. Current Inventory KPIs
# =============================================================================

def get_inventory_kpis(
    start_date=None,
    end_date=None,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        SELECT
            COUNT(DISTINCT inventory.ProductID)
                AS InventoryProducts,

            COUNT(DISTINCT inventory.LocationName)
                AS InventoryLocations,

            COALESCE(
                SUM(inventory.OnHandQuantity),
                0
            ) AS OnHandQuantity,

            COALESCE(
                SUM(inventory.ReservedQuantity),
                0
            ) AS ReservedQuantity,

            COALESCE(
                SUM(inventory.AvailableQuantity),
                0
            ) AS AvailableQuantity,

            COALESCE(
                SUM(inventory.OnHandInventoryValue),
                0
            ) AS OnHandInventoryValue,

            COALESCE(
                SUM(inventory.AvailableInventoryValue),
                0
            ) AS AvailableInventoryValue,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Out of Stock'
                        THEN 1
                    ELSE 0
                END
            ) AS OutOfStockPositions,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Below Safety Stock'
                        THEN 1
                    ELSE 0
                END
            ) AS BelowSafetyStockPositions,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Reorder Required'
                        THEN 1
                    ELSE 0
                END
            ) AS ReorderPositions,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Healthy'
                        THEN 1
                    ELSE 0
                END
            ) AS HealthyPositions,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN inventory.InventoryStatus = 'Out of Stock'
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(COUNT(*), 0)
                AS DECIMAL(10,2)
            ) AS OutOfStockPositionRatePct

        FROM dbo.vw_CurrentInventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE {INVENTORY_FILTER};
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 2. Inventory Status Distribution
# =============================================================================

def get_inventory_status(
    start_date=None,
    end_date=None,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        SELECT
            inventory.InventoryStatus,

            COUNT(*)
                AS InventoryPositions,

            COUNT(DISTINCT inventory.ProductID)
                AS DistinctProducts,

            SUM(inventory.OnHandQuantity)
                AS OnHandQuantity,

            SUM(inventory.AvailableQuantity)
                AS AvailableQuantity,

            SUM(inventory.OnHandInventoryValue)
                AS OnHandInventoryValue

        FROM dbo.vw_CurrentInventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE {INVENTORY_FILTER}

        GROUP BY inventory.InventoryStatus

        ORDER BY InventoryPositions DESC;
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 3. Location Performance
# =============================================================================

def get_inventory_by_location(
    start_date=None,
    end_date=None,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        SELECT
            inventory.LocationType,
            inventory.LocationName,

            COUNT(DISTINCT inventory.ProductID)
                AS DistinctProducts,

            SUM(inventory.OnHandQuantity)
                AS OnHandQuantity,

            SUM(inventory.ReservedQuantity)
                AS ReservedQuantity,

            SUM(inventory.AvailableQuantity)
                AS AvailableQuantity,

            SUM(inventory.OnHandInventoryValue)
                AS OnHandInventoryValue,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Out of Stock'
                        THEN 1
                    ELSE 0
                END
            ) AS OutOfStockPositions,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus IN
                    (
                        'Out of Stock',
                        'Below Safety Stock',
                        'Reorder Required'
                    )
                        THEN 1
                    ELSE 0
                END
            ) AS AttentionPositions

        FROM dbo.vw_CurrentInventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE {INVENTORY_FILTER}

        GROUP BY
            inventory.LocationType,
            inventory.LocationName

        ORDER BY
            OnHandInventoryValue DESC;
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 4. Category Inventory
# =============================================================================

def get_inventory_by_category(
    start_date=None,
    end_date=None,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        SELECT
            department.DepartmentName,
            category.CategoryName,

            COUNT(DISTINCT inventory.ProductID)
                AS DistinctProducts,

            SUM(inventory.OnHandQuantity)
                AS OnHandQuantity,

            SUM(inventory.AvailableQuantity)
                AS AvailableQuantity,

            SUM(inventory.OnHandInventoryValue)
                AS OnHandInventoryValue,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus = 'Out of Stock'
                        THEN 1
                    ELSE 0
                END
            ) AS OutOfStockPositions,

            SUM(
                CASE
                    WHEN inventory.InventoryStatus IN
                    (
                        'Out of Stock',
                        'Below Safety Stock',
                        'Reorder Required'
                    )
                        THEN 1
                    ELSE 0
                END
            ) AS AttentionPositions

        FROM dbo.vw_CurrentInventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE {INVENTORY_FILTER}

        GROUP BY
            department.DepartmentName,
            category.CategoryName

        ORDER BY
            OnHandInventoryValue DESC;
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 5. Inventory Attention Watchlist
# =============================================================================

def get_inventory_watchlist(
    start_date=None,
    end_date=None,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        SELECT
            inventory.SnapshotDate,
            inventory.ProductID,
            inventory.SKU,
            inventory.ProductName,

            brand.BrandName,
            category.CategoryName,
            department.DepartmentName,

            inventory.LocationType,
            inventory.LocationName,

            inventory.OnHandQuantity,
            inventory.ReservedQuantity,
            inventory.AvailableQuantity,

            inventory.ReorderPoint,
            inventory.SafetyStock,
            inventory.UnitCost,

            inventory.OnHandInventoryValue,
            inventory.AvailableInventoryValue,

            inventory.InventoryStatus,

            CASE
                WHEN inventory.AvailableQuantity = 0
                    THEN 1

                WHEN inventory.AvailableQuantity <= inventory.SafetyStock
                    THEN 2

                WHEN inventory.AvailableQuantity <= inventory.ReorderPoint
                    THEN 3

                ELSE 4
            END AS AttentionPriority

        FROM dbo.vw_CurrentInventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE
            {INVENTORY_FILTER}

            AND inventory.InventoryStatus <> 'Healthy'

        ORDER BY
            AttentionPriority,
            inventory.AvailableQuantity,
            inventory.ProductName;
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 6. Snapshot Trend
# Historical trend uses latest dataset snapshots, not Global Sales Date Range.
# =============================================================================

def get_inventory_snapshot_trend(
    store_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        """
        SELECT
            inventory.SnapshotDate,

            SUM(inventory.OnHandQuantity)
                AS OnHandQuantity,

            SUM(inventory.ReservedQuantity)
                AS ReservedQuantity,

            SUM(inventory.AvailableQuantity)
                AS AvailableQuantity,

            SUM(inventory.OnHandInventoryValue)
                AS OnHandInventoryValue

        FROM dbo.vw_InventoryStatus AS inventory

        INNER JOIN dbo.Products AS product
            ON inventory.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE
            (
                :store_id IS NULL
                OR inventory.StoreID = :store_id
            )

            AND (
                :department_id IS NULL
                OR department.DepartmentID = :department_id
            )

            AND (
                :category_id IS NULL
                OR category.CategoryID = :category_id
            )

            AND (
                :brand_id IS NULL
                OR brand.BrandID = :brand_id
            )

        GROUP BY inventory.SnapshotDate

        ORDER BY inventory.SnapshotDate;
        """,
        _params(
            store_id,
            department_id,
            category_id,
            brand_id,
        ),
    )