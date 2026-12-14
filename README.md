# StockSmart - Small Business Inventory Management

## Project Overview

StockSmart is a Python desktop application designed to help small business owners manage inventory, identify product shortages, and estimate restocking expenses.

The application reduces the need to manually review inventory spreadsheets and calculate purchasing costs. It provides an interactive dashboard that helps business owners make informed inventory decisions.

## Features

- Add, edit, and delete products.
- Record incoming and outgoing inventory.
- Automatically identify low-stock and out-of-stock products.
- Calculate total inventory value.
- Calculate recommended purchasing quantities.
- Estimate individual and total restocking costs.
- Search and filter inventory.
- Sort inventory by clicking column headings.
- View detailed product information.
- Create restocking plans based on an available budget.
- View inventory transaction history.
- Export restocking reports as CSV files.
- Automatically save inventory changes using SQLite.
- Run 18 automated tests to verify application functionality.

## Requirements

- Python 3.12 recommended.
- Tkinter graphical interface.
- SQLite database.

The application uses Python standard library modules.
No additional Python packages are required.

## How to Run

1. Download this GitHub repository.
2. Extract the ZIP file if necessary.
3. Open the project folder in Visual Studio Code
   or another Python development environment.
4. Open a terminal in the project folder.
5. Run the following command:

   python main.py

The application will automatically create a SQLite
database and load the sample inventory on its first launch.

## How to Use

### Inventory Dashboard

The dashboard displays the total number of products,
healthy-stock products, low-stock products, out-of-stock
products, total inventory value, and estimated
restocking costs.

Click a dashboard category to display the corresponding
products.

### Product Management

Use Add Product to create a new inventory item.

Select an existing product to edit its information,
delete it, receive additional inventory, or record a sale.

Double-click a product to view its details.

### Sorting and Searching

Click any inventory column heading to sort the products.
Click the same heading again to reverse the sorting order.

Use the search bar to find products by name, category,
or product ID.

### Restocking Calculations

Each product has a customizable low-stock threshold
and desired stock level.

When inventory reaches or falls below the threshold,
the application recommends purchasing enough units
to reach the desired stock level.

Recommended Buy = Desired Stock Level - Current Quantity

Restocking Cost = Recommended Buy x Unit Cost

Products with healthy inventory do not receive
restocking recommendations.

### Budget Planner

Enter an available restocking budget to generate
a recommended purchasing plan.

The application prioritizes out-of-stock products,
followed by products with the greatest proportional
inventory shortages.

The budget planner does not automatically purchase
products or change inventory quantities.

### Saving and Exporting

Inventory changes are automatically saved to stocksmart.db.

The Export Restock Report feature creates a CSV file
containing products that need restocking.

## Testing

To run the automated tests, enter:

    python test_inventory.py

The project includes 18 automated tests covering:

- Sample data loading
- Inventory status detection
- Restocking calculations
- Dashboard calculations
- Receiving and selling inventory
- Insufficient inventory
- Invalid product IDs
- Budget planning
- Invalid budgets
- Transaction history
- Data persistence
- CSV exporting
- Product filtering and searching

All 18 automated tests passed during development.

The graphical interface was also manually tested.

Automated tests use temporary databases and do not
modify the user's saved inventory.

## Project Files

- main.py: Graphical user interface.
- database.py: Database creation and permanent storage.
- inventory.py: Business rules and inventory calculations.
- test_inventory.py: Automated tests.
- sample_inventory.csv: Simulated coffee shop inventory.
- development_log.txt: Development and AI assistance notes.
- README.md: Project description and running instructions.

## Sample Data

The application includes simulated inventory data
for a fictional coffee shop. The application can also
be used for other types of small businesses.

## Limitations

- Inventory quantities must be updated manually.
- Restocking recommendations depend on user-defined
  thresholds and desired stock levels.
- Restocking costs do not include shipping or taxes.
- The application does not automatically contact suppliers.
- The application is designed for local, single-user use.
- Automatic database backups are not included.

## Development

StockSmart was developed as a college capstone project
with assistance from ChatGPT as a coding agent.

The application was developed through iterative testing,
troubleshooting, and improvements based on user needs.
