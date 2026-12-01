
import csv
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "products.csv"
INVENTORY_FILE = BASE_DIR / "inventory.json"
TRANSACTIONS_FILE = BASE_DIR / "transactions.json"


# Read products from CSV and convert rows into dictionaries
def load_products():
    products = []

    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            products.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "price": float(row["price"]),
                "stock": int(row["stock"])
            })

    return products


# Load saved JSON data
def load_json(filename, default):
    if not filename.exists():
        return default

    try:
        with open(filename, "r") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid JSON data.")

        return data

    except (ValueError, OSError) as error:
        print("Error loading file:", error)
        return default


# Save data into JSON
def save_json(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


# Find product using product ID
def find_product(products, product_id):
    for product in products:
        if product["product_id"].lower() == product_id.lower():
            return product

    return None


# Display all available products
def display_products(products):
    print("\n========== AVAILABLE PRODUCTS ==========")

    for product in products:
        print(
            product["product_id"],
            product["product_name"],
            "₱", product["price"],
            "Stock:", product["stock"]
        )


# Additional function: Calculate discount
def calculate_discount(total):
    if total >= 10000:
        return 0.15
    elif total >= 5000:
        return 0.10
    elif total >= 2000:
        return 0.05
    else:
        return 0


# Purchase multiple products
def purchase_products(products, transactions):
    cart = []

    print("\nEnter DONE when finished adding products.")

    while True:
        product_id = input("Enter Product ID: ")

        if product_id.lower() == "done":
            break

        try:
            product = find_product(products, product_id)

            if product is None:
                raise ValueError("Product does not exist.")

            quantity = int(input("Enter quantity: "))

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")

            already_added = sum(
                item["quantity"] for item in cart
                if item["product_id"] == product["product_id"]
            )

            if quantity + already_added > product["stock"]:
                raise ValueError("Not enough available stock.")

            cart.append({
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": product["price"] * quantity
            })

            print("Product added successfully!")

        except ValueError as error:
            print("Invalid transaction:", error)
            print("Please try again.")

    if not cart:
        print("No products purchased.")
        return

    total = sum(item["subtotal"] for item in cart)

    discount_rate = calculate_discount(total)
    discount_amount = total * discount_rate
    final_total = total - discount_amount

    # Generate receipt
    print("\n========== RECEIPT ==========")

    for item in cart:
        print(
            item["product_name"],
            "x", item["quantity"],
            "= ₱", item["subtotal"]
        )

    print("-----------------------------")
    print("Subtotal: ₱", total)
    print("Discount:", discount_rate * 100, "%")
    print("Discount Amount: ₱", discount_amount)
    print("Total Payment: ₱", final_total)

    confirm = input("Confirm purchase? (Y/N): ").lower()

    if confirm != "y":
        print("Purchase cancelled.")
        return

    # Update product stocks
    for item in cart:
        product = find_product(products, item["product_id"])
        product["stock"] -= item["quantity"]

    # Store transaction
    transaction = {
        "transaction_id": datetime.now().strftime(
            "TXN-%Y%m%d-%H%M%S-%f"
        ),
        "date": datetime.now().isoformat(),
        "items": cart,
        "subtotal": total,
        "discount": discount_amount,
        "total": final_total
    }

    transactions.append(transaction)

    save_json(TRANSACTIONS_FILE, transactions)
    save_json(INVENTORY_FILE, products)

    print("Purchase successful!")


# Restock existing products
def restock_product(products):
    display_products(products)

    product_id = input("\nEnter Product ID: ")

    try:
        product = find_product(products, product_id)

        if product is None:
            raise ValueError("Product does not exist.")

        quantity = int(input("Enter quantity to add: "))

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        product["stock"] += quantity

        save_json(INVENTORY_FILE, products)

        print("Stock updated successfully!")

    except ValueError as error:
        print("Invalid restock:", error)


# Additional function: Generate sales summary
def sales_summary(transactions):
    print("\n========== SALES SUMMARY ==========")

    if not transactions:
        print("No sales records found.")
        return

    total_sales = sum(
        transaction["total"] for transaction in transactions
    )

    total_transactions = len(transactions)

    total_items = sum(
        item["quantity"]
        for transaction in transactions
        for item in transaction["items"]
    )

    print("Total Transactions:", total_transactions)
    print("Total Items Sold:", total_items)
    print("Total Sales: ₱", total_sales)


# Main program
def main():

    # Use saved inventory if it exists.
    # CSV is only used for the initial inventory.
    if INVENTORY_FILE.exists():
        products = load_json(INVENTORY_FILE, [])
    else:
        try:
            products = load_products()
            save_json(INVENTORY_FILE, products)

        except (OSError, ValueError, KeyError) as error:
            print("Unable to load products:", error)
            return

    transactions = load_json(TRANSACTIONS_FILE, [])

    while True:

        print("\n===== COMPUTER ACCESSORIES STORE =====")
        print("1. Display Products")
        print("2. Purchase Products")
        print("3. Restock Product")
        print("4. Sales Summary")
        print("5. Exit")

        try:
            choice = int(input("Enter your choice: "))

            if choice == 1:
                display_products(products)

            elif choice == 2:
                purchase_products(products, transactions)

            elif choice == 3:
                restock_product(products)

            elif choice == 4:
                sales_summary(transactions)

            elif choice == 5:
                print("Thank you for using the system!")
                break

            else:
                raise ValueError("Choose only numbers 1 to 5.")

        except ValueError as error:
            print("Invalid input:", error)
            print("Please try again.")


if __name__ == "__main__":
    main()
