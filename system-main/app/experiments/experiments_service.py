from db import execute_modify, execute_query

class ExperimentService:

    @staticmethod
    def create_experiment(experiment_name, description, owner_type,
                          owner_id, create_name, create_by):
        """
        新建实验
        """
        sql = """
        INSERT INTO experiments 
        (experiment_name, description, owner_type, owner_id, 
         create_name, create_by, update_name, update_by)
        VALUES ( %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            experiment_name, description, owner_type, owner_id,
            create_name, create_by, create_name, create_by
        )
        return execute_modify(sql, params)  # 返回受影响的行数（如果需要返回ID，可以再扩展）

    @staticmethod
    def get_experiment_list(page=1, page_size=10, name=""):
        """
        返回实验列表
        """
        offset = (page - 1) * page_size

        # 基础 SQL
        base_sql = """
        FROM experiments
        WHERE status = 1
        """

        # 模糊查询
        params = {}
        if name:
            base_sql += " AND experiment_name LIKE %(name)s"
            params["name"] = f"%{name}%"

        # 查询总数
        count_sql = f"SELECT COUNT(*) as total {base_sql}"
        total_result = execute_query(count_sql, params)
        total = total_result[0]["total"] if total_result else 0

        # 查询分页数据
        data_sql = f"""
        SELECT id, experiment_name, description, type, owner_type, owner_id,
               create_name, create_by, create_time,
               update_name, update_by, update_time,
               status
        {base_sql}
        ORDER BY create_time DESC
        LIMIT %(limit)s OFFSET %(offset)s
        """
        params.update({"limit": page_size, "offset": offset})
        experiments = execute_query(data_sql, params)

        return experiments, total

    @staticmethod
    def update_experiment_updater(experiment_id, update_name, update_by):
        """
        更新实验的更新人和更新时间
        """
        sql = """
        UPDATE experiments
        SET update_name = %s,
            update_by = %s,
            update_time = NOW()
        WHERE id = %s
        """
        params = (update_name, update_by, experiment_id)
        return execute_modify(sql, params)  # 返回受影响的行数

    @staticmethod
    def get_experiment_by_id(experiment_id):
        """
        根据实验ID获取实验信息
        """
        sql = """
        SELECT id, experiment_name, description, type, owner_type, owner_id,
               create_name, create_by, create_time,
               update_name, update_by, update_time,
               status
        FROM experiments
        WHERE id = %s AND status = 1
        """
        params = (experiment_id,)
        results = execute_query(sql, params)
        return results[0] if results else None