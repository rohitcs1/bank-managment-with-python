from __future__ import annotations

from typing import Dict, List

import mysql.connector
from mysql.connector import Error

from db_config import DB_CONFIG


class BankSystem:
    def __init__(self) -> None:
        self.db_name = DB_CONFIG["database"]
        self._ensure_database()
        self._ensure_tables()

    def _connect(self, use_database: bool = True):
        config = {
            "host": DB_CONFIG["host"],
            "user": DB_CONFIG["user"],
            "password": DB_CONFIG["password"],
        }
        if use_database:
            config["database"] = self.db_name
        return mysql.connector.connect(**config)

    def _ensure_database(self) -> None:
        connection = self._connect(use_database=False)
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_name}")
        cursor.close()
        connection.close()

    def _ensure_tables(self) -> None:
        connection = self._connect()
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                account_number INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                balance DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                account_number INT NOT NULL,
                tx_type VARCHAR(40) NOT NULL,
                amount DECIMAL(12, 2) NOT NULL,
                note VARCHAR(255) DEFAULT '',
                balance_after DECIMAL(12, 2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_number) REFERENCES accounts(account_number)
            )
            """
        )

        connection.commit()
        cursor.close()
        connection.close()

    def _parse_account_number(self, account_number: str) -> int:
        account_number = account_number.strip()
        if not account_number.isdigit():
            raise ValueError("Account number should be numeric")
        return int(account_number)

    def _fetch_account(self, account_number: int, cursor) -> Dict:
        cursor.execute(
            "SELECT account_number, name, phone, balance FROM accounts WHERE account_number = %s",
            (account_number,),
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError("Account not found")

        return {
            "account_number": str(row[0]),
            "name": row[1],
            "phone": row[2],
            "balance": float(row[3]),
        }

    def _record_transaction(
        self,
        cursor,
        account_number: int,
        tx_type: str,
        amount: float,
        balance_after: float,
        note: str = "",
    ) -> None:
        cursor.execute(
            """
            INSERT INTO transactions (account_number, tx_type, amount, note, balance_after)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (account_number, tx_type, round(amount, 2), note, round(balance_after, 2)),
        )

    def create_account(self, name: str, phone: str, opening_balance: float = 0.0) -> Dict:
        cleaned_name = name.strip()
        cleaned_phone = phone.strip()

        if not cleaned_name:
            raise ValueError("Name cannot be empty")
        if not cleaned_phone:
            raise ValueError("Phone cannot be empty")
        if opening_balance < 0:
            raise ValueError("Opening balance cannot be negative")

        connection = self._connect()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "INSERT INTO accounts (name, phone, balance) VALUES (%s, %s, %s)",
                (cleaned_name, cleaned_phone, round(opening_balance, 2)),
            )
            account_number = cursor.lastrowid

            if opening_balance > 0:
                self._record_transaction(
                    cursor,
                    account_number,
                    "OPENING_DEPOSIT",
                    opening_balance,
                    opening_balance,
                    "Initial amount",
                )

            connection.commit()
            return {
                "account_number": str(account_number),
                "name": cleaned_name,
                "phone": cleaned_phone,
                "balance": round(opening_balance, 2),
            }
        finally:
            cursor.close()
            connection.close()

    def deposit(self, account_number: str, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")

        account_no = self._parse_account_number(account_number)
        connection = self._connect()
        cursor = connection.cursor()

        try:
            account = self._fetch_account(account_no, cursor)
            new_balance = round(account["balance"] + amount, 2)

            cursor.execute(
                "UPDATE accounts SET balance = %s WHERE account_number = %s",
                (new_balance, account_no),
            )
            self._record_transaction(cursor, account_no, "DEPOSIT", amount, new_balance)

            connection.commit()
            return new_balance
        finally:
            cursor.close()
            connection.close()

    def withdraw(self, account_number: str, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdraw amount must be greater than 0")

        account_no = self._parse_account_number(account_number)
        connection = self._connect()
        cursor = connection.cursor()

        try:
            account = self._fetch_account(account_no, cursor)
            if account["balance"] < amount:
                raise ValueError("Insufficient balance")

            new_balance = round(account["balance"] - amount, 2)

            cursor.execute(
                "UPDATE accounts SET balance = %s WHERE account_number = %s",
                (new_balance, account_no),
            )
            self._record_transaction(cursor, account_no, "WITHDRAW", amount, new_balance)

            connection.commit()
            return new_balance
        finally:
            cursor.close()
            connection.close()

    def transfer(self, from_account_number: str, to_account_number: str, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Transfer amount must be greater than 0")

        from_account_no = self._parse_account_number(from_account_number)
        to_account_no = self._parse_account_number(to_account_number)

        if from_account_no == to_account_no:
            raise ValueError("Cannot transfer to same account")

        connection = self._connect()
        cursor = connection.cursor()

        try:
            from_account = self._fetch_account(from_account_no, cursor)
            to_account = self._fetch_account(to_account_no, cursor)

            if from_account["balance"] < amount:
                raise ValueError("Insufficient balance")

            new_from_balance = round(from_account["balance"] - amount, 2)
            new_to_balance = round(to_account["balance"] + amount, 2)

            cursor.execute(
                "UPDATE accounts SET balance = %s WHERE account_number = %s",
                (new_from_balance, from_account_no),
            )
            cursor.execute(
                "UPDATE accounts SET balance = %s WHERE account_number = %s",
                (new_to_balance, to_account_no),
            )

            self._record_transaction(
                cursor,
                from_account_no,
                "TRANSFER_OUT",
                amount,
                new_from_balance,
                f"To {to_account_no}",
            )
            self._record_transaction(
                cursor,
                to_account_no,
                "TRANSFER_IN",
                amount,
                new_to_balance,
                f"From {from_account_no}",
            )

            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def account_summary(self, account_number: str) -> Dict:
        account_no = self._parse_account_number(account_number)
        connection = self._connect()
        cursor = connection.cursor()

        try:
            account = self._fetch_account(account_no, cursor)
            cursor.execute(
                "SELECT COUNT(*) FROM transactions WHERE account_number = %s",
                (account_no,),
            )
            transaction_count = int(cursor.fetchone()[0])

            return {
                "account_number": account["account_number"],
                "name": account["name"],
                "phone": account["phone"],
                "balance": round(account["balance"], 2),
                "transaction_count": transaction_count,
            }
        finally:
            cursor.close()
            connection.close()

    def transaction_history(self, account_number: str) -> List[Dict]:
        account_no = self._parse_account_number(account_number)
        connection = self._connect()
        cursor = connection.cursor()

        try:
            self._fetch_account(account_no, cursor)
            cursor.execute(
                """
                SELECT tx_type, amount, note, balance_after, created_at
                FROM transactions
                WHERE account_number = %s
                ORDER BY id DESC
                """,
                (account_no,),
            )
            rows = cursor.fetchall()

            result: List[Dict] = []
            for tx_type, amount, note, balance_after, created_at in rows:
                result.append(
                    {
                        "type": tx_type,
                        "amount": float(amount),
                        "note": note or "",
                        "balance_after": float(balance_after),
                        "time": created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                )
            return result
        finally:
            cursor.close()
            connection.close()

    def list_accounts(self) -> List[Dict]:
        connection = self._connect()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT account_number, name, phone, balance
                FROM accounts
                ORDER BY account_number ASC
                """
            )
            rows = cursor.fetchall()

            accounts: List[Dict] = []
            for account_number, name, phone, balance in rows:
                accounts.append(
                    {
                        "account_number": str(account_number),
                        "name": name,
                        "phone": phone,
                        "balance": float(balance),
                    }
                )
            return accounts
        finally:
            cursor.close()
            connection.close()

    def test_connection(self) -> None:
        try:
            connection = self._connect()
            connection.close()
        except Error as error:
            raise ConnectionError(f"MySQL connection failed: {error}")
