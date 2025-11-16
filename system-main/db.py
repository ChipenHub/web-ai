from decouple import Config, RepositoryEnv  # 更换导入方式
import pymysql
import os

# 加载.env文件
env_path = os.path.join(os.path.dirname(__file__), '.env')  # 确保路径正确指向.env文件
config = Config(RepositoryEnv(env_path))


def get_db_connection():
    """
    从 .env文件读取数据库配置，并返回一个PyMySQL数据库连接对象
    """
    try:
        # 从 .env 文件读取配置
        db_host = config('DB_HOST')
        db_user = config('DB_USER')
        db_password = config('DB_PASSWORD')
        db_name = config('DB_NAME')
        db_port = int(config('DB_PORT'))

        # 连接数据库
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name,
            port=db_port,
            charset='utf8mb4'
        )
        return connection
    except pymysql.MySQLError as e:
        print("数据库连接失败:", e)
        return None  # 出错时返回None，调用方需判断

# def execute_modify(query, params=None):
#     """
#     执行 INSERT / UPDATE / DELETE 操作，返回受影响的行数
#     """
#     connection = get_db_connection()
#     if not connection:
#         return None
#
#     try:
#         with connection.cursor() as cursor:
#             affected = cursor.execute(query, params)
#         connection.commit()
#         return affected
#     except Exception as e:
#         print("数据库修改失败:", e)
#         connection.rollback()
#         return None
#     finally:
#         connection.close()
#
# def execute_query(query, params=None, fetchone=False):
#     """
#     执行 SELECT 查询，返回结果列表或单条结果（字典形式）
#     """
#     connection = get_db_connection()
#     if not connection:
#         return None
#
#     try:
#         with connection.cursor(pymysql.cursors.DictCursor) as cursor:
#             cursor.execute(query, params)
#             if fetchone:
#                 return cursor.fetchone()
#             return cursor.fetchall()
#     except Exception as e:
#         print("数据库查询失败:", e)
#         return None
#     finally:
#         connection.close()

def execute_modify(query, params=None, conn=None):
    """
    执行 INSERT / UPDATE / DELETE。
    如果调用者没有提供 conn，则自动创建并关闭；
    如果提供了 conn，则复用，不再关闭。
    """
    should_close = False
    if conn is None:
        conn = get_db_connection()
        if conn is None:
            return None
        should_close = True

    try:
        with conn.cursor() as cursor:
            affected = cursor.execute(query, params)
        conn.commit()
        return affected
    except Exception as e:
        print("数据库修改失败:", e)
        conn.rollback()
        return None
    finally:
        if should_close:
            conn.close()


def execute_query(query, params=None, fetchone=False, conn=None):
    """
    执行 SELECT。
    如果调用者没有提供 conn，则自动创建并关闭；
    如果提供了 conn，则复用，不再关闭。
    """
    should_close = False
    if conn is None:
        conn = get_db_connection()
        if conn is None:
            return None
        should_close = True

    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(query, params)
            if fetchone:
                return cursor.fetchone()
            return cursor.fetchall()
    except Exception as e:
        print("数据库查询失败:", e)
        return None
    finally:
        if should_close:
            conn.close()


def execute_insert(query, params=None, conn=None):
    """
    执行 INSERT 并返回自增的主键ID
    """
    should_close = False
    if conn is None:
        conn = get_db_connection()
        if conn is None:
            return None
        should_close = True

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            new_id = cursor.lastrowid  # 获取自增ID
        conn.commit()
        return new_id
    except Exception as e:
        print("数据库插入失败:", e)
        conn.rollback()
        return None
    finally:
        if should_close:
            conn.close()