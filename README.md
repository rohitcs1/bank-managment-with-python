# Bank Management Software (Tkinter + Python + MySQL)

Desktop bank management application with:

- Frontend: Tkinter
- Backend: Python
- Database: MySQL (localhost)

## Features

- Create account
- Deposit money
- Withdraw money
- Transfer between accounts
- Check account details
- View transaction history
- List all accounts

## Project Files

- `main.py` - Tkinter GUI application
- `bank_system.py` - Core backend and MySQL queries
- `db_config.py` - Localhost MySQL credentials
- `requirements.txt` - Python package dependency

## MySQL Credentials Used

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "bank",
    "password": "admin",
    "database": "bank_management",
}
```

## Setup

1. Start MySQL server on localhost.
2. Ensure MySQL user `bank` exists and has privileges.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run app:

```bash
python3 main.py
```

On first launch, database `bank_management` and required tables are created automatically.
