-- 删除现有触发器
DROP TRIGGER IF EXISTS `trg_algorithms_version_number`;

-- 重新创建触发器，修复版本号提取逻辑
DELIMITER ;;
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
DELIMITER ;
