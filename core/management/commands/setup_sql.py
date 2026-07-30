from django.core.management.base import BaseCommand
from django.db import connection

PROCEDURES = [
    "DROP PROCEDURE IF EXISTS sp_create_classroom",
    """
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
    END
    """,
    "DROP PROCEDURE IF EXISTS sp_update_classroom",
    """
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
    END
    """,
    "DROP PROCEDURE IF EXISTS sp_delete_classroom",
    """
    CREATE PROCEDURE sp_delete_classroom(
        IN p_id INT
    )
    BEGIN
        START TRANSACTION;
        DELETE FROM core_classroom WHERE id = p_id;
        COMMIT;
    END
    """,
]

VIEWS = [
    "DROP VIEW IF EXISTS vw_classrooms_active",
    """
    CREATE VIEW vw_classrooms_active AS
    SELECT c.id, c.room_number, c.capacity, c.status,
           b.id AS building_id, b.name AS building_name,
           d.id AS department_id, d.name AS department_name
    FROM core_classroom c
    JOIN core_building b ON c.building_id = b.id
    LEFT JOIN core_department d ON c.department_id = d.id
    WHERE c.status = 'active'
    """,
    "DROP VIEW IF EXISTS vw_classrooms_inactive",
    """
    CREATE VIEW vw_classrooms_inactive AS
    SELECT c.id, c.room_number, c.capacity, c.status,
           b.id AS building_id, b.name AS building_name,
           d.id AS department_id, d.name AS department_name
    FROM core_classroom c
    JOIN core_building b ON c.building_id = b.id
    LEFT JOIN core_department d ON c.department_id = d.id
    WHERE c.status = 'inactive'
    """,
]


class Command(BaseCommand):
    help = "Create the 3 required stored procedures and 2 required views for Classroom."

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            for statement in PROCEDURES + VIEWS:
                cursor.execute(statement)
        self.stdout.write(self.style.SUCCESS(
            "Created: sp_create_classroom, sp_update_classroom, sp_delete_classroom, "
            "vw_classrooms_active, vw_classrooms_inactive"
        ))
