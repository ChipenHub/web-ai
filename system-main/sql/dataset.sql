/*
 Navicat Premium Data Transfer

 Source Server         : xiu
 Source Server Type    : MySQL
 Source Server Version : 80031
 Source Host           : localhost:3306
 Source Schema         : system

 Target Server Type    : MySQL
 Target Server Version : 80031
 File Encoding         : 65001

 Date: 22/09/2025 22:01:39
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for dataset
-- ----------------------------
DROP TABLE IF EXISTS `dataset`;
CREATE TABLE `dataset`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识数据集记录',
  `d_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '数据集名称',
  `d_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '数据集描述',
  `owner_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `d_status` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '未发布' COMMENT '数据集状态：已发布、未发布、已销毁；有一个版本发布则显示已发布',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储数据集基本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of dataset
-- ----------------------------
INSERT INTO `dataset` VALUES (1, 'bank', 'bank数据集', '个人', 1, '未发布', '颜暮凌', 1, '2025-09-20 14:48:32', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for dataset_version
-- ----------------------------
DROP TABLE IF EXISTS `dataset_version`;
CREATE TABLE `dataset_version`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识数据集版本记录',
  `dataset_id` int NOT NULL COMMENT '关联数据集表的ID',
  `dv_infos` json NOT NULL COMMENT '继承自哪些版本的数据集：可多个{\"dv_id\": \"2\",\"dv_name\": \"V1.1-清洗版\"}',
  `pv_id` int NOT NULL COMMENT '关联数据处理版本表的ID',
  `dv_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '数据集版本号',
  `dv_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '数据集版本名称',
  `dv_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '数据集版本描述',
  `dv_status` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '未发布' COMMENT '数据集版本状态：已发布、未发布、已销毁',
  `dv_file_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '数据集文件存储路径',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储数据集版本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of dataset_version
-- ----------------------------
INSERT INTO `dataset_version` VALUES (1, 1, '{}', 0, 'V1.0', 'bankfull', 'bank初始版本', '未发布', '..\\..\\dataset\\1\\bank\\bankfull.csv', '颜暮凌', 1, '2025-09-20 14:48:32', NULL, NULL, '2025-09-22 14:07:24');
INSERT INTO `dataset_version` VALUES (2, 1, '\"[{\\\"dv_id\\\": 1, \\\"dv_name\\\": \\\"bankfull\\\"}]\"', 1, 'V1.0', 'bank清洗版本', '异常值缺失值处理', '未发布', '../../dataset/1/bank/bank清洗版本.csv', '颜暮凌', 1, '2025-09-22 13:45:16', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for method
-- ----------------------------
DROP TABLE IF EXISTS `method`;
CREATE TABLE `method`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识处理方法记录',
  `m_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理方法名称',
  `m_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '处理方法描述',
  `owner_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储数据处理方法基本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of method
-- ----------------------------
INSERT INTO `method` VALUES (1, 'bank', 'bank数据集清洗', '个人', 1, 'admin', 1, '2025-09-20 16:50:31', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for method_version
-- ----------------------------
DROP TABLE IF EXISTS `method_version`;
CREATE TABLE `method_version`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识处理方法版本记录',
  `method_id` int NOT NULL COMMENT '关联处理方法表的ID',
  `mv_info` json NOT NULL COMMENT '继承自那个版本的脚本文件{\"mv_id\": \"2\",\"mv_name\": \"V1.1-清洗版\"}',
  `mv_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理方法版本号',
  `mv_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理方法版本名称',
  `mv_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '处理方法版本描述',
  `mv_status` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '未发布' COMMENT '处理方法版本状态：已发布、未发布',
  `mv_file_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理方法存储路径',
  `mv_params` json NULL COMMENT '脚本所需参数及其默认值{\"param\": \"2\",\"param\": \"1\"}',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储处理方法版本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of method_version
-- ----------------------------
INSERT INTO `method_version` VALUES (1, 1, '{}', 'V1.0', '缺失值处理', 'bank', '未发布', '..\\..\\method\\1\\bank\\缺失值处理.py', '{\"strategy\": \"mean\", \"fill-value\": \"\"}', '当前用户', 1, '2025-09-21 18:30:41', NULL, NULL, NULL);
INSERT INTO `method_version` VALUES (2, 1, '{\"mvId\": 1, \"mvName\": \"缺失值处理\"}', 'V1.0', '异常值处理', 'bank', '未发布', '..\\..\\method\\1\\bank\\异常值处理.py', '{\"columns\": \"\", \"std-threshold\": \"3\"}', '当前用户', 1, '2025-09-21 18:31:51', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for processed
-- ----------------------------
DROP TABLE IF EXISTS `processed`;
CREATE TABLE `processed`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识处理过程记录',
  `dv_infos` json NULL COMMENT '关联数据集版本记录的id、name，可多个{\"dv_id\": \"2\",\"dv_name\": \"V1.1-清洗版\"}',
  `p_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理过程名称',
  `p_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '处理过程描述',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储数据处理基本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of processed
-- ----------------------------
INSERT INTO `processed` VALUES (1, '[{\"dv_id\": 1, \"dv_name\": \"bankfull\"}]', 'bank处理', 'bank数据集处理', '颜暮凌', 1, '2025-09-21 18:34:08', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for processed_version
-- ----------------------------
DROP TABLE IF EXISTS `processed_version`;
CREATE TABLE `processed_version`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识处理过程版本记录',
  `processed_id` int NULL DEFAULT NULL COMMENT '关联数据处理表的ID',
  `d_ids` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '关联的数据集ID，可有多个，显示能否另存为',
  `mv_info` json NOT NULL COMMENT '关联处理方法版本表的ID、name；{\"mv_id\": \"2\",\"mv_name\": \"MNIST清洗v1.0\"}',
  `pv_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理过程版本号',
  `pv_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '处理过程版本名称',
  `pv_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '处理过程版本描述',
  `pv_yaml_file` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '处理过程配置文件内容',
  `pv_result` json NULL COMMENT '数据处理结果，JSON格式，示例：{\"raw_data\":{\"rows\":1000,\"columns\":20},\"cleaned_data\":{\"rows\":980,\"columns\":18},\"output_files\":3}',
  `pv_result_file` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '处理结果文件存储路径',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储数据处理版本信息的表' ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of processed_version
-- ----------------------------
INSERT INTO `processed_version` VALUES (1, 1, NULL, '[{\"mv_id\": 1, \"mv_name\": \"缺失值处理\", \"mv_file_path\": \"..\\\\..\\\\method\\\\1\\\\bank\\\\缺失值处理.py\"}, {\"mv_id\": 2, \"mv_name\": \"异常值处理\", \"mv_file_path\": \"..\\\\..\\\\method\\\\1\\\\bank\\\\异常值处理.py\"}]', 'V1.0', '1', '1', 'input:\n  file: bankfull.csv\npipeline:\n  - step: 1\n    script: 缺失值处理\n    params:\n      fill-value: \'\'\n      strategy: mean\n  - step: 2\n    script: 异常值处理\n    params:\n      columns: \'\'\n      std-threshold: \'3\'\noutput:\n  file: bankfull_result.csv\n', '{\"raw_data\": {\"stats\": {\"rows\": 4522, \"columns\": 17}, \"file_type\": \"structured\"}, \"cleaned_data\": {\"stats\": {\"rows\": 4522, \"columns\": 17}, \"file_type\": \"structured\"}, \"output_files\": 1}', '..\\..\\processed\\1\\bank处理\\1.csv', '管理员', 1, '2025-09-22 12:29:35', NULL, NULL, NULL);
INSERT INTO `processed_version` VALUES (2, 1, NULL, '[{\"mv_id\": 1, \"mv_name\": \"缺失值处理\", \"mv_file_path\": \"..\\\\..\\\\method\\\\1\\\\bank\\\\缺失值处理.py\"}]', 'V1.0', '2', '2', 'input:\n  file: bankfull.csv\npipeline:\n  - step: 1\n    script: 缺失值处理\n    params:\n      fill-value: \'\'\n      strategy: mean\noutput:\n  file: bankfull_result.csv\n', '{\"raw_data\": {\"stats\": {\"rows\": 4522, \"columns\": 17}, \"file_type\": \"structured\"}, \"cleaned_data\": {\"stats\": {\"rows\": 4522, \"columns\": 17}, \"file_type\": \"structured\"}, \"output_files\": 1}', '..\\..\\processed\\1\\bank处理\\2.csv', '管理员', 1, '2025-09-22 14:14:17', NULL, NULL, NULL);

-- ----------------------------
-- Triggers structure for table dataset_version
-- ----------------------------
DROP TRIGGER IF EXISTS `trg_dataset_version_number`;
delimiter ;;
CREATE TRIGGER `trg_dataset_version_number` BEFORE INSERT ON `dataset_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    
    -- 查询当前最大版本号（提取数字部分）
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(dv_number, '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM dataset_version
    WHERE dataset_id = NEW.dataset_id;
    
    -- 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.dv_number = CONCAT('V', max_ver + 1, '.0');
END
;;
delimiter ;

-- ----------------------------
-- Triggers structure for table method_version
-- ----------------------------
DROP TRIGGER IF EXISTS `trg_method_version_number`;
delimiter ;;
CREATE TRIGGER `trg_method_version_number` BEFORE INSERT ON `method_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(mv_number, '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM method_version
    WHERE method_id = NEW.method_id;
    
    SET NEW.mv_number = CONCAT('V', max_ver + 1, '.0');
END
;;
delimiter ;

-- ----------------------------
-- Triggers structure for table processed_version
-- ----------------------------
DROP TRIGGER IF EXISTS `trg_processed_version_number`;
delimiter ;;
CREATE TRIGGER `trg_processed_version_number` BEFORE INSERT ON `processed_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(pv_number, '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM processed_version
    WHERE processed_id = NEW.processed_id;
    
    SET NEW.pv_number = CONCAT('V', max_ver + 1, '.0');
END
;;
delimiter ;

SET FOREIGN_KEY_CHECKS = 1;
