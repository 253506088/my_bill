import pymysql
from config import Config

def get_db_connection():
    """获取数据库连接"""
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection

def insert_bill_records(records):
    """批量插入账单记录"""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO bill_records 
            (amount, time_range, category_major, category_minor, account, transaction_time, member, note)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.executemany(sql, records)
        connection.commit()
        return True
    except Exception as e:
        connection.rollback()
        raise e
    finally:
        connection.close()

def get_all_records():
    """获取所有账单记录"""
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            sql = "SELECT * FROM bill_records ORDER BY transaction_time DESC"
            cursor.execute(sql)
            result = cursor.fetchall()
        return result
    finally:
        connection.close()
