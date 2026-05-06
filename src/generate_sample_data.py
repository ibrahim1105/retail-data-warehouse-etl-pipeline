import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"


NUM_CUSTOMERS = 1500
NUM_PRODUCTS = 200
NUM_STORES = 50
NUM_ORDERS = 50000
NUM_ORDER_ITEMS = 80000


random.seed(42)


FIRST_NAMES = [
    "Ibrahim", "Saniya", "Ahmed", "Fatima", "Hassan", "Ayesha", "Omar", "Maryam",
    "Ali", "Zara", "Yusuf", "Noor", "Hamza", "Hiba", "Imran", "Sara",
    "Khalid", "Layla", "Bilal", "Mariam", "Adnan", "Nadia", "Sameer", "Farah"
]

LAST_NAMES = [
    "Farooqui", "Khan", "Ali", "Shaikh", "Mirza", "Begum", "Siddiqui", "Noor",
    "Ansari", "Qureshi", "Hussain", "Malik", "Syed", "Pathan", "Ahmed", "Rahman"
]

UAE_CITIES = [
    "Dubai", "Abu Dhabi", "Sharjah", "Ajman", "Ras Al Khaimah",
    "Fujairah", "Umm Al Quwain", "Al Ain"
]

PRODUCT_CATEGORIES = [
    "Electronics", "Accessories", "Furniture", "Home Appliances", "Office Supplies",
    "Gaming", "Mobile", "Audio", "Fitness", "Kitchen"
]

PRODUCT_NAMES = {
    "Electronics": ["Laptop", "Monitor", "Tablet", "Smart TV", "Camera", "Printer"],
    "Accessories": ["Mouse", "Keyboard", "USB Cable", "Laptop Bag", "Charger", "HDMI Cable"],
    "Furniture": ["Office Chair", "Desk", "Bookshelf", "Sofa", "Cabinet", "Table"],
    "Home Appliances": ["Microwave", "Vacuum Cleaner", "Air Purifier", "Kettle", "Fan", "Iron"],
    "Office Supplies": ["Notebook", "Pen Set", "Stapler", "Paper Ream", "File Folder", "Desk Lamp"],
    "Gaming": ["Gaming Mouse", "Gaming Keyboard", "Console", "Controller", "Gaming Chair", "Headset"],
    "Mobile": ["Smartphone", "Phone Case", "Power Bank", "Screen Protector", "Wireless Charger", "Earbuds"],
    "Audio": ["Headphones", "Bluetooth Speaker", "Soundbar", "Microphone", "Earphones", "Amplifier"],
    "Fitness": ["Treadmill", "Dumbbells", "Yoga Mat", "Exercise Bike", "Resistance Bands", "Smart Watch"],
    "Kitchen": ["Blender", "Toaster", "Coffee Maker", "Rice Cooker", "Cookware Set", "Mixer"]
}

PAYMENT_METHODS = ["Credit Card", "Debit Card", "Cash", "Apple Pay", "Bank Transfer"]


def random_date(start_date, end_date):
    """
    Return a random date between start_date and end_date.
    """
    delta_days = (end_date - start_date).days
    random_days = random.randint(0, delta_days)
    return start_date + timedelta(days=random_days)


def generate_customers():
    """
    Generate synthetic customer master data.
    """

    customers = []

    for i in range(1, NUM_CUSTOMERS + 1):
        customer_id = f"C{i:05d}"

        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        customer_name = f"{first_name} {last_name}"

        email = f"{first_name.lower()}.{last_name.lower()}{i}@email.com"
        city = random.choice(UAE_CITIES)
        country = "UAE"

        signup_date = random_date(
            datetime(2023, 1, 1),
            datetime(2026, 3, 31)
        ).date()

        customers.append(
            {
                "customer_id": customer_id,
                "customer_name": customer_name,
                "email": email,
                "city": city,
                "country": country,
                "signup_date": signup_date,
            }
        )

    customers_df = pd.DataFrame(customers)

    # Intentional data quality issue: duplicate customer_id
    duplicate_row = customers_df.iloc[0].copy()
    customers_df = pd.concat(
        [customers_df, pd.DataFrame([duplicate_row])],
        ignore_index=True
    )

    # Intentional data quality issue: invalid email
    customers_df.loc[10, "email"] = "invalid-email-format"

    return customers_df


def generate_products():
    """
    Generate synthetic product master data.
    """

    products = []

    for i in range(1, NUM_PRODUCTS + 1):
        product_id = f"P{i:05d}"

        category = random.choice(PRODUCT_CATEGORIES)
        base_name = random.choice(PRODUCT_NAMES[category])
        product_name = f"{base_name} Model {random.randint(100, 999)}"

        if category in ["Electronics", "Mobile", "Gaming"]:
            unit_price = round(random.uniform(500, 8000), 2)
        elif category in ["Furniture", "Home Appliances", "Fitness"]:
            unit_price = round(random.uniform(150, 4000), 2)
        else:
            unit_price = round(random.uniform(10, 800), 2)

        products.append(
            {
                "product_id": product_id,
                "product_name": product_name,
                "category": category,
                "unit_price": unit_price,
            }
        )

    products_df = pd.DataFrame(products)

    # Intentional data quality issue: one invalid price
    products_df.loc[5, "unit_price"] = -100

    return products_df


def generate_stores():
    """
    Generate synthetic store master data.
    """

    stores = []

    for i in range(1, NUM_STORES + 1):
        store_id = f"S{i:04d}"
        city = random.choice(UAE_CITIES)

        stores.append(
            {
                "store_id": store_id,
                "store_name": f"{city} Store {i}",
                "city": city,
                "country": "UAE",
            }
        )

    stores_df = pd.DataFrame(stores)

    return stores_df


def generate_orders(customers_df, stores_df):
    """
    Generate synthetic order header data.
    """

    valid_customer_ids = customers_df["customer_id"].drop_duplicates().tolist()
    valid_store_ids = stores_df["store_id"].tolist()

    orders = []

    for i in range(1, NUM_ORDERS + 1):
        order_id = f"O{i:07d}"

        customer_id = random.choice(valid_customer_ids)
        store_id = random.choice(valid_store_ids)

        order_date = random_date(
            datetime(2024, 1, 1),
            datetime(2026, 4, 30)
        ).date()

        payment_method = random.choice(PAYMENT_METHODS)

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "store_id": store_id,
                "order_date": order_date,
                "payment_method": payment_method,
            }
        )

    orders_df = pd.DataFrame(orders)

    # Intentional bad records for validation
    orders_df.loc[100, "customer_id"] = "C99999"
    orders_df.loc[200, "store_id"] = "S9999"
    orders_df.loc[300, "order_date"] = ""

    # Intentional duplicate order_id
    duplicate_row = orders_df.iloc[500].copy()
    orders_df = pd.concat(
        [orders_df, pd.DataFrame([duplicate_row])],
        ignore_index=True
    )

    return orders_df


def generate_order_items(orders_df, products_df):
    """
    Generate synthetic order item data.
    """

    valid_order_ids = orders_df["order_id"].drop_duplicates().tolist()
    valid_product_ids = products_df["product_id"].tolist()

    order_items = []

    for i in range(1, NUM_ORDER_ITEMS + 1):
        order_item_id = f"OI{i:08d}"

        order_id = random.choice(valid_order_ids)
        product_id = random.choice(valid_product_ids)
        quantity = random.randint(1, 5)

        order_items.append(
            {
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
            }
        )

    order_items_df = pd.DataFrame(order_items)

    # Intentional bad records for validation
    order_items_df.loc[100, "order_id"] = "O9999999"
    order_items_df.loc[200, "product_id"] = "P99999"
    order_items_df.loc[300, "quantity"] = -2
    order_items_df.loc[400, "quantity"] = 0
    order_items_df.loc[500, "quantity"] = "abc"

    # Intentional duplicate order_item_id
    duplicate_row = order_items_df.iloc[600].copy()
    order_items_df = pd.concat(
        [order_items_df, pd.DataFrame([duplicate_row])],
        ignore_index=True
    )

    return order_items_df


def save_csv(df, file_name):
    """
    Save DataFrame to data/raw folder.
    """

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DATA_DIR / file_name

    df.to_csv(file_path, index=False)

    print(f"Saved {file_name}: {len(df):,} rows")


def main():
    """
    Generate all synthetic retail CSV files.
    """

    print("Generating larger synthetic retail dataset...")

    customers_df = generate_customers()
    products_df = generate_products()
    stores_df = generate_stores()
    orders_df = generate_orders(customers_df, stores_df)
    order_items_df = generate_order_items(orders_df, products_df)

    save_csv(customers_df, "customers.csv")
    save_csv(products_df, "products.csv")
    save_csv(stores_df, "stores.csv")
    save_csv(orders_df, "orders.csv")
    save_csv(order_items_df, "order_items.csv")

    print("Synthetic data generation completed successfully.")


if __name__ == "__main__":
    main()