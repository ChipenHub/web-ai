/*
SQLyog Ultimate v12.08 (64 bit)
MySQL - 8.0.28 : Database - system
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`system` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `system`;

/*Table structure for table `algorithm_tags` */

DROP TABLE IF EXISTS `algorithm_tags`;

CREATE TABLE `algorithm_tags` (
  `id` int NOT NULL AUTO_INCREMENT,
  `algorithm_id` int NOT NULL,
  `tag_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `algorithm_id` (`algorithm_id`,`tag_id`),
  KEY `tag_id` (`tag_id`),
  CONSTRAINT `algorithm_tags_ibfk_1` FOREIGN KEY (`algorithm_id`) REFERENCES `algorithms` (`id`),
  CONSTRAINT `algorithm_tags_ibfk_2` FOREIGN KEY (`tag_id`) REFERENCES `tags` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `algorithm_tags` */

/*Table structure for table `algorithm_version_tags` */

DROP TABLE IF EXISTS `algorithm_version_tags`;

CREATE TABLE `algorithm_version_tags` (
  `id` int NOT NULL AUTO_INCREMENT,
  `algorithm_version_id` int NOT NULL,
  `tag_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `algorithm_version_id` (`algorithm_version_id`,`tag_id`),
  KEY `tag_id` (`tag_id`),
  CONSTRAINT `algorithm_version_tags_ibfk_1` FOREIGN KEY (`algorithm_version_id`) REFERENCES `algorithms_version` (`id`),
  CONSTRAINT `algorithm_version_tags_ibfk_2` FOREIGN KEY (`tag_id`) REFERENCES `tags` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `algorithm_version_tags` */

/*Table structure for table `algorithms` */

DROP TABLE IF EXISTS `algorithms`;

CREATE TABLE `algorithms` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识算法记录',
  `a_name` varchar(255) NOT NULL COMMENT '算法名称',
  `a_description` varchar(255) DEFAULT NULL COMMENT '算法描述',
  `owner_type` varchar(50) NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `create_name` varchar(100) NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='存储算法基本信息的表';

/*Data for the table `algorithms` */

insert  into `algorithms`(`id`,`a_name`,`a_description`,`owner_type`,`owner_id`,`create_name`,`create_by`,`create_time`,`update_name`,`update_by`,`update_time`) values (1,'k-mean','均值','admin',1,'admin',1,'2025-09-10 18:29:22',NULL,1,NULL);

/*Table structure for table `algorithms_version` */

DROP TABLE IF EXISTS `algorithms_version`;

CREATE TABLE `algorithms_version` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识算法版本记录',
  `a_id` int NOT NULL COMMENT '关联算法表的ID',
  `version_number` varchar(50) NOT NULL COMMENT '算法版本号',
  `version_name` varchar(255) NOT NULL COMMENT '算法版本名称',
  `version_description` varchar(255) DEFAULT NULL COMMENT '算法版本描述',
  `version_status` varchar(50) NOT NULL DEFAULT '未发布' COMMENT '算法版本状态：已发布、未发布',
  `inherited_from` int DEFAULT NULL COMMENT '继承自',
  `version_script` varchar(255) NOT NULL COMMENT '算法文件',
  `create_name` varchar(100) NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `fk_algorithms_version_algorithms` (`a_id`),
  CONSTRAINT `fk_algorithms_version_algorithms` FOREIGN KEY (`a_id`) REFERENCES `algorithms` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='存储算法版本信息的表';

/*Data for the table `algorithms_version` */

/*Table structure for table `model` */

DROP TABLE IF EXISTS `model`;

CREATE TABLE `model` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识模型记录',
  `m_name` varchar(255) NOT NULL COMMENT '模型名称',
  `m_description` varchar(255) DEFAULT NULL COMMENT '模型描述',
  `owner_type` varchar(50) NOT NULL COMMENT '归属类型，团队or个人',
  `owner_id` int NOT NULL COMMENT '归属ID',
  `create_name` varchar(100) NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='存储模型基本信息的表';

/*Data for the table `model` */

insert  into `model`(`id`,`m_name`,`m_description`,`owner_type`,`owner_id`,`create_name`,`create_by`,`create_time`,`update_name`,`update_by`,`update_time`) values (1,'predict','预测','个人',1,'abc',1,'2025-09-10 16:18:44',NULL,NULL,'2025-09-10 16:19:08');

/*Table structure for table `models_version` */

DROP TABLE IF EXISTS `models_version`;

CREATE TABLE `models_version` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID，唯一标识模型版本记录',
  `m_id` int NOT NULL COMMENT '关联模型表的ID',
  `version_number` varchar(50) NOT NULL COMMENT '模型版本号',
  `version_name` varchar(255) NOT NULL COMMENT '模型版本名称',
  `version_description` varchar(255) DEFAULT NULL COMMENT '模型版本描述',
  `version_status` varchar(50) NOT NULL DEFAULT '未发布' COMMENT '算法版本状态：已发布、未发布',
  `version_file_path` varchar(255) NOT NULL COMMENT '模型文件路径',
  `metrics` varchar(255) NOT NULL COMMENT '模型的指标',
  `create_name` varchar(100) NOT NULL COMMENT '创建人姓名',
  `create_by` int NOT NULL COMMENT '创建人ID',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_name` varchar(100) DEFAULT NULL COMMENT '更新人姓名',
  `update_by` int DEFAULT NULL COMMENT '更新人ID',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `fk_models_version_models` (`m_id`),
  CONSTRAINT `fk_models_version_models` FOREIGN KEY (`m_id`) REFERENCES `model` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='存储模型版本信息的表';

/*Data for the table `models_version` */

/*Table structure for table `tags` */

DROP TABLE IF EXISTS `tags`;

CREATE TABLE `tags` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL COMMENT '标签名称，如 机器学习、推荐系统',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/*Data for the table `tags` */

/* Trigger structure for table `algorithms_version` */

DELIMITER $$

/*!50003 DROP TRIGGER*//*!50032 IF EXISTS */ /*!50003 `trg_algorithms_version_number` */$$

/*!50003 CREATE */ /*!50017 DEFINER = 'root'@'localhost' */ /*!50003 TRIGGER `trg_algorithms_version_number` BEFORE INSERT ON `algorithms_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    -- 1. 查询当前最大版本号（提取数字部分）
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(version_number, '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM algorithms_version
    WHERE a_id = NEW.a_id;  -- 关联外键改为 algorithms_id
    -- 2. 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.version_number = CONCAT('V', max_ver + 1, '.0');
END */$$


DELIMITER ;

/* Trigger structure for table `models_version` */

DELIMITER $$

/*!50003 DROP TRIGGER*//*!50032 IF EXISTS */ /*!50003 `trg_model_version_number` */$$

/*!50003 CREATE */ /*!50017 DEFINER = 'root'@'localhost' */ /*!50003 TRIGGER `trg_model_version_number` BEFORE INSERT ON `models_version` FOR EACH ROW BEGIN
    DECLARE max_ver INT;
    -- 1. 查询当前最大版本号（提取数字部分）
    SELECT IFNULL(MAX(CAST(SUBSTRING_INDEX(version_number, '.', 1) AS UNSIGNED)), 0) INTO max_ver
    FROM models_version
    WHERE m_id = NEW.m_id;  -- 关联外键改为 model_id
    -- 2. 生成新的版本号（格式：V1.0, V2.0...）
    SET NEW.version_number = CONCAT('V', max_ver + 1, '.0');
END */$$


DELIMITER ;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
