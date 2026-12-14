from database import get_connection, get_products, initialize_database
from decimal import Decimal, InvalidOperation
import csv


# Determine inventory status
def get_status(product):
    quantity = product["quantity"]
    threshold = product["low_stock_threshold"]

    if quantity == 0:
        return "Out of Stock"
    elif quantity <= threshold:
        return "Low Stock"
    else:
        return "Healthy"


# Calculate recommended restocking quantity
def get_restock_quantity(product):
    if get_status(product) == "Healthy":
        return 0

    return max(0, product["target_stock"] - product["quantity"])


# Calculate estimated restocking cost
def get_restock_cost(product):
    return round(
        get_restock_quantity(product) * product["unit_cost"], 2
    )


# Calculate current product value
def get_inventory_value(product):
    return round(product["quantity"] * product["unit_cost"], 2)


# Generate dashboard statistics
def get_dashboard():
    products = get_products()

    return {
        "total_products": len(products),
        "healthy_stock": sum(
            get_status(p) == "Healthy" for p in products
        ),
        "low_stock": sum(
            get_status(p) == "Low Stock" for p in products
        ),
        "out_of_stock": sum(
            get_status(p) == "Out of Stock" for p in products
        ),
        "inventory_value": round(
            sum(get_inventory_value(p) for p in products), 2
        ),
        "restock_cost": round(
            sum(get_restock_cost(p) for p in products), 2
        )
    }


# Search and filter inventory
def filter_products(status="All", search=""):
    products = get_products()

    return [
        p for p in products
        if (status == "All" or get_status(p) == status)
        and (
            search.lower() in p["name"].lower()
            or search.lower() in p["category"].lower()
            or search.lower() in p["product_id"].lower()
        )
    ]


# Add or remove inventory
def update_stock(product_id, quantity_change):
    if type(quantity_change) is not int:
        raise ValueError("Quantity must be a whole number.")

    if quantity_change == 0:
        raise ValueError("Quantity change cannot be zero.")

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        product = conn.execute(
            "SELECT * FROM products WHERE product_id = ?",
            (product_id,)
        ).fetchone()

        if product is None:
            raise ValueError("Product not found.")

        previous_quantity = product["quantity"]
        new_quantity = previous_quantity + quantity_change

        if new_quantity < 0:
            raise ValueError("Not enough inventory available.")

        conn.execute("""
            UPDATE products
            SET quantity = ?
            WHERE product_id = ?
        """, (new_quantity, product_id))

        transaction_type = (
            "Received" if quantity_change > 0 else "Sold"
        )

        conn.execute("""
            INSERT INTO transactions (
                product_id,
                product_name,
                transaction_type,
                quantity_change,
                previous_quantity,
                new_quantity
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            product_id,
            product["name"],
            transaction_type,
            quantity_change,
            previous_quantity,
            new_quantity
        ))

        return new_quantity


# Generate a restocking plan within a budget
def create_budget_plan(budget):
    try:
        budget = Decimal(str(budget))
    except InvalidOperation:
        raise ValueError("Enter a valid budget.")

    if not budget.is_finite() or budget < 0:
        raise ValueError("Budget must be a nonnegative number.")

    budget = budget.quantize(Decimal("0.01"))

    products = [
        p for p in get_products()
        if get_restock_quantity(p) > 0
    ]

    # Prioritize out-of-stock items, then greatest shortages
    products.sort(key=lambda p: (
        0 if p["quantity"] == 0 else 1,
        p["quantity"] / p["target_stock"],
        p["name"]
    ))

    plan = []
    remaining_budget = budget

    for product in products:
        needed = get_restock_quantity(product)
        unit_cost = Decimal(str(product["unit_cost"]))

        if unit_cost == 0:
            affordable = needed
        else:
            affordable = int(remaining_budget // unit_cost)

        purchase_quantity = min(needed, affordable)
        purchase_cost = purchase_quantity * unit_cost

        if purchase_quantity > 0:
            plan.append({
                "name": product["name"],
                "status": get_status(product),
                "needed": needed,
                "purchase_quantity": purchase_quantity,
                "cost": purchase_cost
            })

            remaining_budget -= purchase_cost

    return {
        "plan": plan,
        "budget": budget,
        "total_cost": budget - remaining_budget,
        "remaining_budget": remaining_budget
    }


# Export restocking recommendations to CSV
def export_restock_report(filename):
    products = get_products()

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Product ID",
            "Product Name",
            "Status",
            "Current Quantity",
            "Recommended Purchase",
            "Unit Cost",
            "Restocking Cost"
        ])

        for product in products:
            if get_restock_quantity(product) > 0:
                writer.writerow([
                    product["product_id"],
                    product["name"],
                    get_status(product),
                    product["quantity"],
                    get_restock_quantity(product),
                    f"{product['unit_cost']:.2f}",
                    f"{get_restock_cost(product):.2f}"
                ])


# Test inventory calculations
if __name__ == "__main__":
    initialize_database()
    dashboard = get_dashboard()

    print("=== STOCKSMART DASHBOARD ===")
    print(f"Total products: {dashboard['total_products']}")
    print(f"Healthy stock: {dashboard['healthy_stock']}")
    print(f"Low stock: {dashboard['low_stock']}")
    print(f"Out of stock: {dashboard['out_of_stock']}")
    print(f"Inventory value: ${dashboard['inventory_value']:.2f}")
    print(f"Restocking cost: ${dashboard['restock_cost']:.2f}")

    print("\n=== INVENTORY ALERTS ===")

    for product in get_products():
        if get_status(product) != "Healthy":
            print(
                f"{product['name']} | "
                f"{get_status(product)} | "
                f"Buy {get_restock_quantity(product)} units | "
                f"${get_restock_cost(product):.2f}"
            )
