import pymysql
from config import Config

class DB:
    def __init__(self):
        self.connection = pymysql.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB,
            cursorclass=pymysql.cursors.DictCursor
        )

    def execute(self, query, params=None):
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or ())
            self.connection.commit()
            return cursor

    def fetch_one(self, query, params=None):
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()

    def fetch_all(self, query, params=None):
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()

    def close(self):
        self.connection.close()

class Account:
    @staticmethod
    def get_by_card(card_number):
        """根据卡号获取账户信息"""
        db = DB()
        account = db.fetch_one("SELECT * FROM accounts WHERE card_number = %s", (card_number,))
        db.close()
        return account

    @staticmethod
    def update_balance(account_id, new_balance):
        """更新账户余额"""
        db = DB()
        db.execute("UPDATE accounts SET balance = %s WHERE id = %s", (new_balance, account_id))
        db.close()

    @staticmethod
    def get_balance(account_id):
        """获取账户余额"""
        db = DB()
        balance = db.fetch_one("SELECT balance FROM accounts WHERE id = %s", (account_id,))
        db.close()
        return float(balance['balance']) if balance and balance['balance'] is not None else 0.0

class Transaction:
    @staticmethod
    def create(account_id, transaction_type, amount, target_account=None):
        """创建交易记录"""
        db = DB()
        query = """
            INSERT INTO transactions 
            (account_id, type, amount, target_account, timestamp) 
            VALUES (%s, %s, %s, %s, NOW())
        """
        db.execute(query, (account_id, transaction_type, amount, target_account))
        db.close()

    @staticmethod
    def get_by_account(account_id):
        """获取账户的所有交易记录"""
        db = DB()
        transactions = db.fetch_all(
            "SELECT * FROM transactions WHERE account_id = %s ORDER BY timestamp DESC",
            (account_id,)
        )
        db.close()
        return transactions