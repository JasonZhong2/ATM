import os


class Config:
    # 使用环境变量或设置强密钥
    SECRET_KEY = os.environ.get('SECRET_KEY') or '5d9b7c1a5e3d6f4b8e2c7a0d9f8e1b6c5a7d3e4f9a8b7c6d5e4f3a2b1'

    # MySQL数据库配置
    MYSQL_HOST = 'localhost'  # 数据库主机
    MYSQL_USER = 'root'  # 建议创建专用用户，而不是root
    MYSQL_PASSWORD = 'root'  # 强密码
    MYSQL_DB = 'bank_atm'  # 数据库名

    # 可选：连接池配置（提高性能）
    MYSQL_POOL_SIZE = 5
    MYSQL_POOL_RECYCLE = 3600
