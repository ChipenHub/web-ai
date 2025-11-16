import pymysql
from dotenv import load_dotenv
import os

load_dotenv()


def check_db_connection_with_query():
    db_config = {
        "host": os.getenv("DB_HOST"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_NAME"),
        "port": int(os.getenv("DB_PORT")),
        "charset": "utf8mb4"
    }

    try:
        conn = pymysql.connect(**db_config)
        with conn.cursor() as cursor:
            # 执行查询 MySQL 版本的 SQL
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]  # 获取查询结果
            print(f"✅ 数据库连接成功！MySQL 版本：{version}")

            # 可选：查询测试数据是否存在
            cursor.execute("SELECT COUNT(*) FROM datasets")
            count = cursor.fetchone()[0]
            print(f"✅ datasets 表中已有 {count} 条数据")

        conn.close()
        return True

    except pymysql.Error as e:
        print(f"❌ 连接或查询失败：{e}")
        return False


if __name__ == "__main__":
    check_db_connection_with_query()