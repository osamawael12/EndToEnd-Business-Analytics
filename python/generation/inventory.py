"""
ERG Synthetic Inventory Snapshot Generator
"""

import random
from datetime import timedelta

import numpy as np
import pandas as pd


def generate_inventory_snapshots(
    products: pd.DataFrame,
    stores: pd.DataFrame,
    warehouses: pd.DataFrame,
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    # =========================================================
    # WEEKLY SNAPSHOT DATES
    # =========================================================

    snapshot_dates = pd.date_range(
        start="2022-01-02",
        end="2025-12-28",
        freq="W-SUN",
    )

    # =========================================================
    # DEMAND BY PRODUCT
    # =========================================================

    sales = (
        order_items[
            [
                "OrderID",
                "ProductID",
                "Quantity",
            ]
        ]
        .merge(
            orders[
                [
                    "OrderID",
                    "OrderDateTime",
                    "ChannelID",
                    "StoreID",
                ]
            ],
            on="OrderID",
            how="left",
            validate="many_to_one",
        )
    )

    sales[
        "OrderDate"
    ] = pd.to_datetime(
        sales["OrderDateTime"]
    ).dt.date

    product_demand = (
        sales
        .groupby(
            "ProductID"
        )["Quantity"]
        .sum()
    )

    years = 4

    weekly_velocity = (
        product_demand
        / (52 * years)
    ).to_dict()

    # =========================================================
    # PRODUCT LOCATIONS
    # =========================================================

    product_locations = {}

    warehouse_ids = (
        warehouses[
            "WarehouseID"
        ].tolist()
    )

    store_ids = (
        stores[
            "StoreID"
        ].tolist()
    )

    for product_id in (
        products[
            "ProductID"
        ]
    ):

        # Every product is stocked in at least
        # one warehouse.
        warehouse_count = rng.choices(
            [1, 2, 3],
            weights=[
                0.55,
                0.35,
                0.10,
            ],
            k=1,
        )[0]

        selected_warehouses = rng.sample(
            warehouse_ids,
            min(
                warehouse_count,
                len(warehouse_ids),
            ),
        )

        # Products are available in a subset of stores.
        store_count = rng.randint(
            5,
            min(
                25,
                len(store_ids),
            ),
        )

        selected_stores = rng.sample(
            store_ids,
            store_count,
        )

        locations = []

        for warehouse_id in selected_warehouses:

            locations.append(
                (
                    None,
                    warehouse_id,
                )
            )

        for store_id in selected_stores:

            locations.append(
                (
                    store_id,
                    None,
                )
            )

        product_locations[
            int(product_id)
        ] = locations

    # =========================================================
    # PRODUCT LOOKUP
    # =========================================================

    product_lookup = (
        products
        .set_index(
            "ProductID"
        )
    )

    # =========================================================
    # INVENTORY STATE
    # =========================================================

    inventory_state = {}

    for product_id, locations in (
        product_locations.items()
    ):

        velocity = max(
            float(
                weekly_velocity.get(
                    product_id,
                    0.5,
                )
            ),
            0.25,
        )

        for store_id, warehouse_id in locations:

            if warehouse_id is not None:

                multiplier = (
                    rng.uniform(
                        8,
                        20,
                    )
                )

            else:

                multiplier = (
                    rng.uniform(
                        2,
                        8,
                    )
                )

            initial_stock = max(
                1,
                int(
                    round(
                        velocity
                        * multiplier
                    )
                ),
            )

            inventory_state[
                (
                    product_id,
                    store_id,
                    warehouse_id,
                )
            ] = initial_stock

    # =========================================================
    # GENERATE SNAPSHOTS
    # =========================================================

    rows = []

    inventory_snapshot_id = 1

    for snapshot_date in snapshot_dates:

        snapshot_date_value = (
            snapshot_date.date()
        )

        # Approximate recent demand signal.
        for (
            product_id,
            store_id,
            warehouse_id,
        ), previous_stock in list(
            inventory_state.items()
        ):

            product = (
                product_lookup.loc[
                    product_id
                ]
            )

            velocity = max(
                float(
                    weekly_velocity.get(
                        product_id,
                        0.5,
                    )
                ),
                0.20,
            )

            # Warehouses carry larger demand buffers.
            if warehouse_id is not None:

                location_velocity = (
                    velocity
                    * rng.uniform(
                        0.25,
                        0.45,
                    )
                )

                reorder_weeks = rng.uniform(
                    4,
                    8,
                )

                safety_weeks = rng.uniform(
                    2,
                    4,
                )

            else:

                location_velocity = (
                    velocity
                    * rng.uniform(
                        0.015,
                        0.06,
                    )
                )

                reorder_weeks = rng.uniform(
                    2,
                    4,
                )

                safety_weeks = rng.uniform(
                    1,
                    2,
                )

            weekly_demand = int(
                np_rng.poisson(
                    max(
                        location_velocity,
                        0.05,
                    )
                )
            )

            current_stock = max(
                0,
                previous_stock
                - weekly_demand,
            )

            reorder_point = max(
                1,
                int(
                    round(
                        location_velocity
                        * reorder_weeks
                    )
                ),
            )

            safety_stock = max(
                0,
                int(
                    round(
                        location_velocity
                        * safety_weeks
                    )
                ),
            )

            # -------------------------------------------------
            # STOCKOUT / REPLENISHMENT
            # -------------------------------------------------

            if (
                current_stock
                <= reorder_point
            ):

                # Most reorder events succeed.
                # Some intentionally fail/delay,
                # allowing temporary stockouts.
                replenishment_success = (
                    rng.random()
                    < 0.86
                )

                if replenishment_success:

                    if warehouse_id is not None:

                        replenishment_multiplier = (
                            rng.uniform(
                                8,
                                16,
                            )
                        )

                    else:

                        replenishment_multiplier = (
                            rng.uniform(
                                4,
                                10,
                            )
                        )

                    replenishment = max(
                        1,
                        int(
                            round(
                                location_velocity
                                *
                                replenishment_multiplier
                            )
                        ),
                    )

                    current_stock += (
                        replenishment
                    )

            # -------------------------------------------------
            # RESERVED QUANTITY
            # -------------------------------------------------

            if warehouse_id is not None:

                reserved_quantity = min(
                    current_stock,
                    int(
                        np_rng.poisson(
                            max(
                                location_velocity
                                * 0.25,
                                0.05,
                            )
                        )
                    ),
                )

            else:

                reserved_quantity = 0

            on_hand_quantity = int(
                current_stock
            )

            available_quantity = (
                on_hand_quantity
                - reserved_quantity
            )

            # -------------------------------------------------
            # COST
            # -------------------------------------------------

            unit_cost = round(
                float(
                    product[
                        "StandardUnitCost"
                    ]
                ),
                2,
            )

            rows.append({
                "InventorySnapshotID":
                    inventory_snapshot_id,

                "SnapshotDate":
                    snapshot_date_value,

                "ProductID":
                    int(
                        product_id
                    ),

                "StoreID":
                    store_id,

                "WarehouseID":
                    warehouse_id,

                "OnHandQuantity":
                    on_hand_quantity,

                "ReservedQuantity":
                    reserved_quantity,

                "AvailableQuantity":
                    available_quantity,

                "UnitCost":
                    unit_cost,

                "ReorderPoint":
                    reorder_point,

                "SafetyStock":
                    safety_stock,
            })

            inventory_state[
                (
                    product_id,
                    store_id,
                    warehouse_id,
                )
            ] = current_stock

            inventory_snapshot_id += 1

    return pd.DataFrame(rows)