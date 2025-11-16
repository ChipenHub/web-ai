-- 修复模型版本触发器
DROP TRIGGER IF EXISTS `trg_model_version_number`;

DELIMITER ;;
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
DELIMITER ;
