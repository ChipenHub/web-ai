/*
 Navicat Premium Data Transfer

 Source Server         : 123456
 Source Server Type    : MySQL
 Source Server Version : 80300
 Source Host           : localhost:3306
 Source Schema         : system

 Target Server Type    : MySQL
 Target Server Version : 80300
 File Encoding         : 65001

 Date: 16/09/2025 23:57:27
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for algorithm_tags
-- ----------------------------
DROP TABLE IF EXISTS `algorithm_tags`;
CREATE TABLE `algorithm_tags`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `algorithm_id` int NOT NULL,
  `tag_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `algorithm_id`(`algorithm_id` ASC, `tag_id` ASC) USING BTREE,
  INDEX `tag_id`(`tag_id` ASC) USING BTREE,
  CONSTRAINT `algorithm_tags_ibfk_1` FOREIGN KEY (`algorithm_id`) REFERENCES `algorithms` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `algorithm_tags_ibfk_2` FOREIGN KEY (`tag_id`) REFERENCES `tags` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 22 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of algorithm_tags
-- ----------------------------
INSERT INTO `algorithm_tags` VALUES (13, 1, 3);
INSERT INTO `algorithm_tags` VALUES (15, 10, 2);
INSERT INTO `algorithm_tags` VALUES (18, 13, 8);
INSERT INTO `algorithm_tags` VALUES (20, 14, 4);
INSERT INTO `algorithm_tags` VALUES (19, 14, 6);
INSERT INTO `algorithm_tags` VALUES (21, 14, 8);

-- ----------------------------
-- Table structure for algorithm_version_tags
-- ----------------------------
DROP TABLE IF EXISTS `algorithm_version_tags`;
CREATE TABLE `algorithm_version_tags`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `algorithm_version_id` int NOT NULL,
  `tag_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `algorithm_version_id`(`algorithm_version_id` ASC, `tag_id` ASC) USING BTREE,
  INDEX `tag_id`(`tag_id` ASC) USING BTREE,
  CONSTRAINT `algorithm_version_tags_ibfk_1` FOREIGN KEY (`algorithm_version_id`) REFERENCES `algorithms_version` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `algorithm_version_tags_ibfk_2` FOREIGN KEY (`tag_id`) REFERENCES `tags` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 35 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of algorithm_version_tags
-- ----------------------------
INSERT INTO `algorithm_version_tags` VALUES (3, 4, 3);
INSERT INTO `algorithm_version_tags` VALUES (15, 17, 2);
INSERT INTO `algorithm_version_tags` VALUES (26, 27, 8);
INSERT INTO `algorithm_version_tags` VALUES (27, 28, 8);
INSERT INTO `algorithm_version_tags` VALUES (29, 29, 4);
INSERT INTO `algorithm_version_tags` VALUES (30, 29, 5);
INSERT INTO `algorithm_version_tags` VALUES (31, 29, 7);
INSERT INTO `algorithm_version_tags` VALUES (28, 29, 8);
INSERT INTO `algorithm_version_tags` VALUES (33, 30, 4);
INSERT INTO `algorithm_version_tags` VALUES (32, 30, 6);
INSERT INTO `algorithm_version_tags` VALUES (34, 30, 8);

-- ----------------------------
-- Table structure for algorithms
-- ----------------------------
DROP TABLE IF EXISTS `algorithms`;
CREATE TABLE `algorithms`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识算法记录',
  `a_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '算法名称',
  `a_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '算法描述',
  `owner_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 15 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储算法基本信息的表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of algorithms
-- ----------------------------
INSERT INTO `algorithms` VALUES (1, 'k-mean', '均值', 'admin', 1, 'admin', 1, '2025-09-10 18:29:22', '王五', 1, '2025-09-13 01:12:52');
INSERT INTO `algorithms` VALUES (10, '随机森林', '1', 'personal', 1, '当前用户', 1, '2025-09-13 02:06:53', NULL, NULL, NULL);
INSERT INTO `algorithms` VALUES (13, 'CNN', 'CNN', 'personal', 1, '当前用户', 1, '2025-09-13 15:57:15', '当前用户', 1, '2025-09-13 16:00:30');
INSERT INTO `algorithms` VALUES (14, 'test', 'test', 'team', 1, '当前用户', 1, '2025-09-13 16:51:56', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for algorithms_version
-- ----------------------------
DROP TABLE IF EXISTS `algorithms_version`;
CREATE TABLE `algorithms_version`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识算法版本记录',
  `a_id` int NOT NULL COMMENT '关联算法表的ID',
  `version_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '算法版本号',
  `version_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '算法版本名称',
  `version_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '算法版本描述',
  `version_status` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '未发布' COMMENT '算法版本状态：已发布、未发布',
  `inherited_from` int NULL DEFAULT NULL COMMENT '继承自',
  `version_script` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '算法文件',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `script_text` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '算法脚本代码',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `fk_algorithms_version_algorithms`(`a_id` ASC) USING BTREE,
  CONSTRAINT `fk_algorithms_version_algorithms` FOREIGN KEY (`a_id`) REFERENCES `algorithms` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB AUTO_INCREMENT = 31 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储算法版本信息的表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of algorithms_version
-- ----------------------------
INSERT INTO `algorithms_version` VALUES (4, 1, 'V1.0', 'v1.0', '初始版本：实现基础回归计算', '未发布', NULL, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\1\\version_v1.1_20250913010348.py', '张三', 1, '2025-09-13 01:03:48', NULL, NULL, NULL, NULL);
INSERT INTO `algorithms_version` VALUES (17, 10, 'V1.0', '随机森林初始版本', '1', '未发布', NULL, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\10\\alg_10_v1.0_20250913020653.py', '当前用户', 1, '2025-09-13 02:06:53', '当前用户', 1, '2025-09-13 02:13:55', NULL);
INSERT INTO `algorithms_version` VALUES (27, 13, 'V1.0', 'CNN初始版本', 'CNN', '未发布', NULL, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\13\\alg_13_v1.0_20250913155715.py', '当前用户', 1, '2025-09-13 15:57:15', NULL, NULL, NULL, 'import os\r\n\r\nclass Config:\r\n    # 算法脚本存储目录\r\n    ALGORITHM_SCRIPT_DIR = os.path.join(os.path.dirname(__file__), \'algorithm_scripts\')\r\n    \r\n    # 确保目录存在\r\n    @staticmethod\r\n    def ensure_directories():\r\n        os.makedirs(Config.ALGORITHM_SCRIPT_DIR, exist_ok=True)');
INSERT INTO `algorithms_version` VALUES (28, 13, 'V2.0', 'V2', 'CNN---', '已发布', 27, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\13\\version_temp_20250913155747.py', '当前用户', 1, '2025-09-13 15:57:47', '当前用户', 1, '2025-09-13 15:57:52', 'import os\r\n\r\nclass Config:\r\n    # 算法脚本存储目录\r\n    ALGORITHM_SCRIPT_DIR = os.path.join(os.path.dirname(__file__), \'algorithm_scripts\')\r\n    \r\n    # 确保目录存在\r\n    @staticmethod\r\n    def ensure_directories():\r\n        os.makedirs(Config.ALGORITHM_SCRIPT_DIR, exist_ok=True)');
INSERT INTO `algorithms_version` VALUES (29, 13, 'V3.0', 'v3', '123456', '未发布', NULL, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\13\\version_temp_20250913160030.py', '当前用户', 1, '2025-09-13 16:00:30', NULL, NULL, NULL, 'import os\n\nclass Config:\n    # 算法脚本存储目录\n    ALGORITHM_SCRIPT_DIR = os.path.join(os.path.dirname(__file__), \'algorithm_scripts\')\n    \n    # 确保目录存在\n    @staticmethod\n    def ensure_directories():\n        os.makedirs(Config.ALGORITHM_SCRIPT_DIR, exist_ok=True)');
INSERT INTO `algorithms_version` VALUES (30, 14, 'V1.0', 'test初始版本', 'test', '未发布', NULL, 'F:\\change_daima\\pythonProject\\p06\\system-temp\\algorithm_scripts\\14\\alg_14_v1.0_20250913165156.py', '当前用户', 1, '2025-09-13 16:51:56', NULL, NULL, NULL, 'import os\r\n\r\nclass Config:\r\n    # 算法脚本存储目录\r\n    ALGORITHM_SCRIPT_DIR = os.path.join(os.path.dirname(__file__), \'algorithm_scripts\')\r\n    \r\n    # 确保目录存在\r\n    @staticmethod\r\n    def ensure_directories():\r\n        os.makedirs(Config.ALGORITHM_SCRIPT_DIR, exist_ok=True)');

-- ----------------------------
-- Table structure for model
-- ----------------------------
DROP TABLE IF EXISTS `model`;
CREATE TABLE `model`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识模型记录',
  `m_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模型名称',
  `m_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '模型描述',
  `owner_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 9 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储模型基本信息的表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of model
-- ----------------------------
INSERT INTO `model` VALUES (1, 'predict', '预测', '个人', 1, 'abc', 1, '2025-09-10 16:18:44', NULL, NULL, '2025-09-10 16:19:08');
INSERT INTO `model` VALUES (7, '4564', '465464', 'personal', 1, 'admin', 1, '2025-09-13 18:14:33', NULL, NULL, '2025-09-13 18:14:33');
INSERT INTO `model` VALUES (8, '123123', '123131', 'team', 1, 'admin', 1, '2025-09-13 18:20:29', NULL, NULL, '2025-09-13 18:20:29');

-- ----------------------------
-- Table structure for models_version
-- ----------------------------
DROP TABLE IF EXISTS `models_version`;
CREATE TABLE `models_version`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识模型版本记录',
  `m_id` int NOT NULL COMMENT '关联模型表的ID',
  `version_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模型版本号',
  `version_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模型版本名称',
  `version_description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '模型版本描述',
  `version_status` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT '未发布' COMMENT '算法版本状态：已发布、未发布',
  `version_file_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模型文件路径',
  `metrics` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模型的指标',
  `create_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int NULL DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `fk_models_version_models`(`m_id` ASC) USING BTREE,
  CONSTRAINT `fk_models_version_models` FOREIGN KEY (`m_id`) REFERENCES `model` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '存储模型版本信息的表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of models_version
-- ----------------------------
INSERT INTO `models_version` VALUES (6, 7, 'V1.0', '4564初始版本', '465464', '未发布', 'F:\\change_daima\\pythonProject\\p06\\system-temp\\app\\routes\\..\\uploads\\models\\model.pkl', '{}', 'admin', 1, '2025-09-13 18:14:33', NULL, NULL, '2025-09-13 18:38:30');
INSERT INTO `models_version` VALUES (7, 8, 'V1.0', '123123初始版本', '123131', '未发布', 'F:\\change_daima\\pythonProject\\p06\\system-temp\\app\\routes\\..\\uploads\\models\\model.pkl', '{}', 'admin', 1, '2025-09-13 18:20:29', NULL, NULL, NULL);

-- ----------------------------
-- Table structure for tags
-- ----------------------------
DROP TABLE IF EXISTS `tags`;
CREATE TABLE `tags`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '标签名称，如 机器学习、推荐系统',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `name`(`name` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tags
-- ----------------------------
INSERT INTO `tags` VALUES (8, 'CNN');
INSERT INTO `tags` VALUES (9, 'KNN');
INSERT INTO `tags` VALUES (4, 'k均值聚类');
INSERT INTO `tags` VALUES (6, 'test');
INSERT INTO `tags` VALUES (5, '决策树');
INSERT INTO `tags` VALUES (7, '测试标签');
INSERT INTO `tags` VALUES (3, '线性回归');
INSERT INTO `tags` VALUES (2, '随机森林');

-- ----------------------------
-- Triggers structure for table algorithms_version
-- ----------------------------
DROP TRIGGER IF EXISTS `trg_algorithms_version_number`;
delimiter ;;
CREATE TRIGGER `trg_algorithms_version_number` BEFORE INSERT ON `algorithms_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    -- 1. 查询当前最大版本号（提取数字部分）
    -- 先去掉 'V' 前缀，再提取数字部分
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(SUBSTRING(version_number, 2), '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM algorithms_version
    WHERE a_id = NEW.a_id;
    -- 2. 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.version_number = CONCAT('V', max_ver + 1, '.0');
END
;;
delimiter ;

-- ----------------------------
-- Triggers structure for table models_version
-- ----------------------------
DROP TRIGGER IF EXISTS `trg_model_version_number`;
delimiter ;;
CREATE TRIGGER `trg_model_version_number` BEFORE INSERT ON `models_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    -- 1. 查询当前最大版本号（提取数字部分）
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(SUBSTRING(version_number, 2), '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM models_version
    WHERE m_id = NEW.m_id;
    -- 2. 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.version_number = CONCAT('V', max_ver + 1, '.0');
END
;;
delimiter ;

SET FOREIGN_KEY_CHECKS = 1;
