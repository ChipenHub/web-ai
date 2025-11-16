-- auto-generated definition
DROP TABLE IF EXISTS experiments;
create table experiments
(
    id              int auto_increment comment '主键ID，唯一标识记录'
        primary key,
    experiment_name varchar(255)                           not null comment '实验名称',
    description     text                                   null comment '实验描述',
    type            varchar(100) default '默认类型'        not null comment '实验归属类型（如：计算机视觉、自然语言处理）',
    owner_type      varchar(50)                            not null comment '归属类型：个人/团队',
    owner_id        int                                    not null comment '归属ID（用户ID或团队ID）',
    create_name     varchar(100)                           not null comment '创建人姓名',
    create_by       int                                    not null comment '创建人ID，关联用户表',
    create_time     datetime     default CURRENT_TIMESTAMP not null comment '创建时间',
    update_name     varchar(100)                           null comment '更新人姓名',
    update_by       int                                    null comment '更新人ID，关联用户表',
    update_time     datetime     default CURRENT_TIMESTAMP not null on update CURRENT_TIMESTAMP comment '更新时间',
    status          tinyint      default 1                 not null comment '状态：1=正常，0=删除/禁用'
)
    comment '实验管理表' collate = utf8mb4_unicode_ci;


-- ==========================================
-- 实验版本表
-- ==========================================
DROP TABLE IF EXISTS experiment_versions;

CREATE TABLE experiment_versions
(
    id                INT AUTO_INCREMENT COMMENT '主键ID，唯一标识记录'
        PRIMARY KEY,
    experiment_id     INT NOT NULL COMMENT '所属实验ID，关联 experiments.id',
    version_number           VARCHAR(50) NOT NULL COMMENT '版本号，例如 v1.0.0',
    version_name      VARCHAR(255) NOT NULL COMMENT '版本名称',
    description       TEXT NULL COMMENT '版本描述',
    parent_version_id INT NULL COMMENT '父版本ID，关联本表 id',
    owner_type        VARCHAR(50) NOT NULL COMMENT '归属类型：个人/团队',
    owner_id          INT NOT NULL COMMENT '归属ID（用户ID或团队ID）',
    create_name       VARCHAR(100) NOT NULL COMMENT '创建人姓名',
    create_by         INT NOT NULL COMMENT '创建人ID，关联用户表',
    create_time       DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL COMMENT '创建时间',
    update_name       VARCHAR(100) NULL COMMENT '更新人姓名',
    update_by         INT NULL COMMENT '更新人ID，关联用户表',
    update_time       DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    status            TINYINT DEFAULT 1 NOT NULL COMMENT '状态：1=正常，0=删除/禁用',
    remark            VARCHAR(255) NULL COMMENT '备注信息',
    run_time          INT NULL COMMENT '运行实验耗时',
    dvc_hash          TEXT NULL COMMENT '提交配置文件的哈希',
    CONSTRAINT uq_experiment_version UNIQUE (experiment_id, version),
    CONSTRAINT fk_version_experiment FOREIGN KEY (experiment_id) REFERENCES experiments (id) ON DELETE CASCADE,
    CONSTRAINT fk_version_parent FOREIGN KEY (parent_version_id) REFERENCES experiment_versions (id) ON DELETE SET NULL
)
COMMENT '实验版本表' COLLATE = utf8mb4_unicode_ci;


-- ==========================================
-- 实验版本关联算法表
-- ==========================================
DROP TABLE IF EXISTS experiment_version_algorithms;

CREATE TABLE experiment_version_algorithms
(
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    experiment_version_id INT NOT NULL COMMENT '关联实验版本ID，外键 experiment_versions.id',
    algorithm_version_id  INT NOT NULL COMMENT '算法版本ID，外键 algorithms_version.id',
    CONSTRAINT fk_eva_experiment_version FOREIGN KEY (experiment_version_id) REFERENCES experiment_versions(id) ON DELETE CASCADE,
    CONSTRAINT fk_eva_algorithm_version FOREIGN KEY (algorithm_version_id) REFERENCES algorithms_version(id) ON DELETE CASCADE,
    CONSTRAINT uq_eva UNIQUE(experiment_version_id, algorithm_version_id)
)
COMMENT '实验版本关联算法版本表' COLLATE = utf8mb4_unicode_ci;


-- ==========================================
-- 实验版本关联数据集表
-- ==========================================
DROP TABLE IF EXISTS experiment_version_datasets;

CREATE TABLE experiment_version_datasets
(
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    experiment_version_id INT NOT NULL COMMENT '关联实验版本ID，外键 experiment_versions.id',
    dataset_version_id    INT NOT NULL COMMENT '数据集版本ID，外键 dataset_version.id',
    CONSTRAINT fk_evd_experiment_version FOREIGN KEY (experiment_version_id) REFERENCES experiment_versions(id) ON DELETE CASCADE,
    CONSTRAINT fk_evd_dataset_version FOREIGN KEY (dataset_version_id) REFERENCES dataset_version(id) ON DELETE CASCADE,
    CONSTRAINT uq_evd UNIQUE(experiment_version_id, dataset_version_id)
)
COMMENT '实验版本关联数据集版本表' COLLATE = utf8mb4_unicode_ci;


-- ==========================================
-- 实验版本关联模型表
-- ==========================================
DROP TABLE IF EXISTS experiment_version_models;

CREATE TABLE experiment_version_models
(
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    experiment_version_id INT NOT NULL COMMENT '关联实验版本ID，外键 experiment_versions.id',
    model_version_id      INT NOT NULL COMMENT '模型版本ID，外键 models_version.id',
    CONSTRAINT fk_evm_experiment_version FOREIGN KEY (experiment_version_id) REFERENCES experiment_versions(id) ON DELETE CASCADE,
    CONSTRAINT fk_evm_model_version FOREIGN KEY (model_version_id) REFERENCES models_version(id) ON DELETE CASCADE,
    CONSTRAINT uq_evm UNIQUE(experiment_version_id, model_version_id)
)
COMMENT '实验版本关联模型表' COLLATE = utf8mb4_unicode_ci;



DELIMITER //
CREATE TRIGGER trg_experiment_version_number
BEFORE INSERT ON experiment_versions
FOR EACH ROW
BEGIN
    DECLARE max_ver INT;

    -- 查询当前 experiment_id 下的最大主版本号（去掉 'V' 前缀）
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(SUBSTRING(version, 2), '.', 1) AS UNSIGNED)), 0)
    INTO max_ver
    FROM experiment_versions
    WHERE experiment_id = NEW.experiment_id;

    -- 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.version = CONCAT('V', max_ver + 1, '.0');
END //
DELIMITER ;

