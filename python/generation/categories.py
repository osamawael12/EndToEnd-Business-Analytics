"""
ERG Product Hierarchy Generator

Generates:
- Departments
- Categories
- Subcategories
"""

import pandas as pd


PRODUCT_HIERARCHY = {
    "Electronics": {
        "Mobile & Tablets": [
            "Smartphones",
            "Tablets",
            "Mobile Accessories",
            "Smart Watches",
        ],
        "Computers": [
            "Laptops",
            "Desktop Computers",
            "Monitors",
            "Computer Accessories",
        ],
        "TV & Entertainment": [
            "Televisions",
            "Audio",
            "Gaming Consoles",
            "Gaming Accessories",
        ],
        "Cameras": [
            "Digital Cameras",
            "Camera Lenses",
            "Camera Accessories",
        ],
    },

    "Fashion": {
        "Men": [
            "Men Tops",
            "Men Bottoms",
            "Men Footwear",
            "Men Accessories",
        ],
        "Women": [
            "Women Tops",
            "Women Bottoms",
            "Women Dresses",
            "Women Footwear",
            "Women Accessories",
        ],
        "Bags & Luggage": [
            "Handbags",
            "Backpacks",
            "Travel Luggage",
        ],
    },

    "Beauty & Personal Care": {
        "Beauty": [
            "Makeup",
            "Fragrances",
            "Skincare",
        ],
        "Personal Care": [
            "Hair Care",
            "Oral Care",
            "Grooming",
            "Bath & Body",
        ],
    },

    "Home & Kitchen": {
        "Kitchen": [
            "Cookware",
            "Kitchen Appliances",
            "Dining",
            "Kitchen Storage",
        ],
        "Home": [
            "Furniture",
            "Home Decor",
            "Bedding",
            "Lighting",
        ],
        "Cleaning": [
            "Cleaning Supplies",
            "Cleaning Appliances",
        ],
    },

    "Sports & Fitness": {
        "Fitness": [
            "Fitness Equipment",
            "Weights",
            "Yoga",
            "Fitness Accessories",
        ],
        "Sports": [
            "Football",
            "Racket Sports",
            "Swimming",
            "Outdoor Sports",
        ],
        "Sportswear": [
            "Sports Clothing",
            "Sports Shoes",
        ],
    },

    "Toys & Kids": {
        "Toys": [
            "Educational Toys",
            "Action Figures",
            "Dolls",
            "Building Toys",
            "Board Games",
        ],
        "Baby": [
            "Baby Gear",
            "Baby Care",
            "Baby Feeding",
        ],
        "Kids": [
            "Kids Clothing",
            "Kids Footwear",
        ],
    },

    "Grocery & Essentials": {
        "Food": [
            "Snacks",
            "Breakfast",
            "Canned Food",
            "Cooking Essentials",
        ],
        "Beverages": [
            "Water",
            "Juices",
            "Soft Drinks",
            "Coffee & Tea",
        ],
        "Household Essentials": [
            "Laundry",
            "Paper Products",
            "Household Cleaning",
        ],
    },
}


def generate_product_hierarchy():

    department_rows = []
    category_rows = []
    subcategory_rows = []

    department_id = 1
    category_id = 1
    subcategory_id = 1

    for department_name, categories in PRODUCT_HIERARCHY.items():

        department_rows.append({
            "DepartmentID": department_id,
            "DepartmentName": department_name,
            "IsActive": True,
        })

        for category_name, subcategories in categories.items():

            category_rows.append({
                "CategoryID": category_id,
                "DepartmentID": department_id,
                "CategoryName": category_name,
                "IsActive": True,
            })

            for subcategory_name in subcategories:

                subcategory_rows.append({
                    "SubcategoryID": subcategory_id,
                    "CategoryID": category_id,
                    "SubcategoryName": subcategory_name,
                    "IsActive": True,
                })

                subcategory_id += 1

            category_id += 1

        department_id += 1

    departments = pd.DataFrame(department_rows)
    categories = pd.DataFrame(category_rows)
    subcategories = pd.DataFrame(subcategory_rows)

    return departments, categories, subcategories


def generate_departments():
    departments, _, _ = generate_product_hierarchy()
    return departments


def generate_categories():
    _, categories, _ = generate_product_hierarchy()
    return categories


def generate_subcategories():
    _, _, subcategories = generate_product_hierarchy()
    return subcategories