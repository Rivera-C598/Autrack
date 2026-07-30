-- 3 required transactions (stored procedures), excluding login/register.
-- Run against the autrack_v2 schema after migrations have created core_classroom.

DELIMITER $$

DROP PROCEDURE IF EXISTS sp_create_classroom $$
CREATE PROCEDURE sp_create_classroom(
    IN p_building_id INT,
    IN p_department_id INT,
    IN p_room_number VARCHAR(20),
    IN p_capacity INT,
    IN p_status VARCHAR(10)
)
BEGIN
    START TRANSACTION;
    INSERT INTO core_classroom (building_id, department_id, room_number, capacity, status)
    VALUES (p_building_id, p_department_id, p_room_number, p_capacity, p_status);
    COMMIT;
END $$

DROP PROCEDURE IF EXISTS sp_update_classroom $$
CREATE PROCEDURE sp_update_classroom(
    IN p_id INT,
    IN p_building_id INT,
    IN p_department_id INT,
    IN p_room_number VARCHAR(20),
    IN p_capacity INT,
    IN p_status VARCHAR(10)
)
BEGIN
    START TRANSACTION;
    UPDATE core_classroom
    SET building_id = p_building_id,
        department_id = p_department_id,
        room_number = p_room_number,
        capacity = p_capacity,
        status = p_status
    WHERE id = p_id;
    COMMIT;
END $$

DROP PROCEDURE IF EXISTS sp_delete_classroom $$
CREATE PROCEDURE sp_delete_classroom(
    IN p_id INT
)
BEGIN
    START TRANSACTION;
    DELETE FROM core_classroom WHERE id = p_id;
    COMMIT;
END $$

DELIMITER ;
