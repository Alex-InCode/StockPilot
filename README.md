STOCKPILOT - OFFLINE INVENTORY APP
==================================

Included:
- Original dark CustomTkinter desktop style, navigation and page layout
- SQLite database created automatically
- Add, edit, search and delete products
- Sales with stock deduction and transaction-safe insufficient-stock checks
- Restocking
- Dashboard statistics and low-stock alerts
- Sales history and stock movement records

INSTALLATION (Windows)
1. Install Python 3.10 or newer.
2. Extract this folder.
3. Open Command Prompt in the StockPilot_Rebuild folder.
4. Run:
      python -m pip install -r requirements.txt
5. Run:
      python main.py

DATABASE
The database is created at database/stockpilot.db on first launch.
Keep this file safe. It contains your business data.
Make regular copies of database/stockpilot.db as backups.

IMPORTANT
This is a functional local prototype, not yet a production-certified business system.
Before using it for real business records, test thoroughly and make backups.
Deleting products with sales history is blocked to preserve records.
Prices are stored as whole TZS amounts.
