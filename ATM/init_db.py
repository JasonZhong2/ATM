from models import DB

def init_database():
    db = DB()

    # 创建账户表（使用明文密码）
    db.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            card_number VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            pin VARCHAR(20) NOT NULL,  -- 存储明文密码
            balance DECIMAL(10, 2) DEFAULT 0.00
        )
    """)

    # 创建交易记录表（修复了重复创建accounts表的问题）
    db.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            account_id INT NOT NULL,
            type ENUM('deposit', 'withdraw', 'transfer_in', 'transfer_out') NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            target_account VARCHAR(20),  -- 用于存储转账目标/来源
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    """)

    # 创建初始测试账户 (明文密码)
    test_accounts = [
        ('1234567890', '张三', '1234', 5000.00),
        ('0987654321', '李四', '1234', 3000.00)
    ]

    for card, name, pin, balance in test_accounts:
        db.execute(
            "INSERT IGNORE INTO accounts (card_number, name, pin, balance) VALUES (%s, %s, %s, %s)",
            (card, name, pin, balance)
        )

    db.close()
    print("数据库初始化完成！")

if __name__ == '__main__':
    init_database()