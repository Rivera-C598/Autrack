-- 2 required views. Run after core_classroom/core_building/core_department exist.

DROP VIEW IF EXISTS vw_classrooms_active;
CREATE VIEW vw_classrooms_active AS
SELECT c.id, c.room_number, c.capacity, c.status,
       b.id AS building_id, b.name AS building_name,
       d.id AS department_id, d.name AS department_name
FROM core_classroom c
JOIN core_building b ON c.building_id = b.id
LEFT JOIN core_department d ON c.department_id = d.id
WHERE c.status = 'active';

DROP VIEW IF EXISTS vw_classrooms_inactive;
CREATE VIEW vw_classrooms_inactive AS
SELECT c.id, c.room_number, c.capacity, c.status,
       b.id AS building_id, b.name AS building_name,
       d.id AS department_id, d.name AS department_name
FROM core_classroom c
JOIN core_building b ON c.building_id = b.id
LEFT JOIN core_department d ON c.department_id = d.id
WHERE c.status = 'inactive';
