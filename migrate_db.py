import os
import sqlite3
import logging

logger = logging.getLogger(__name__)

TABLE_COLUMNS = {
    "users": {
        "id": "INTEGER",
        "username": "VARCHAR(64)",
        "password_hash": "VARCHAR(256)",
        "name": "VARCHAR(64)",
        "email": "VARCHAR(128)",
        "phone": "VARCHAR(20)",
        "role": "VARCHAR(20)",
        "is_active": "BOOLEAN",
        "created_at": "DATETIME",
    },
    "devices": {
        "id": "INTEGER",
        "sn_code": "VARCHAR(64)",
        "name": "VARCHAR(128)",
        "material_code": "VARCHAR(64)",
        "category": "VARCHAR(32)",
        "model": "VARCHAR(128)",
        "config_info": "TEXT",
        "status": "VARCHAR(20)",
        "qr_code_path": "VARCHAR(256)",
        "created_at": "DATETIME",
        "updated_at": "DATETIME",
    },
    "borrowing_projects": {
        "id": "INTEGER",
        "project_name": "VARCHAR(128)",
        "borrower_id": "INTEGER",
        "salesperson_name": "VARCHAR(64)",
        "purpose": "TEXT",
        "expected_return_date": "DATE",
        "status": "VARCHAR(20)",
        "created_at": "DATETIME",
        "updated_at": "DATETIME",
    },
    "borrowing_items": {
        "id": "INTEGER",
        "project_id": "INTEGER",
        "device_id": "INTEGER",
        "status": "VARCHAR(20)",
        "checkout_time": "DATETIME",
        "return_time": "DATETIME",
        "checkout_photos": "TEXT",
        "return_photos": "TEXT",
        "admin_id": "INTEGER",
    },
    "approval_records": {
        "id": "INTEGER",
        "project_id": "INTEGER",
        "approver_id": "INTEGER",
        "action": "VARCHAR(20)",
        "comment": "TEXT",
        "created_at": "DATETIME",
    },
    "alerts": {
        "id": "INTEGER",
        "user_id": "INTEGER",
        "type": "VARCHAR(20)",
        "message": "TEXT",
        "is_read": "BOOLEAN",
        "created_at": "DATETIME",
    },
}


def auto_migrate(db_path):
    if not os.path.exists(db_path):
        logger.info("Database not found, skip migration")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = {row[0] for row in cursor.fetchall()}

    added_count = 0

    for table_name, columns in TABLE_COLUMNS.items():
        if table_name not in existing_tables:
            continue

        cursor.execute(f"PRAGMA table_info({table_name})")
        existing_cols = {row[1] for row in cursor.fetchall()}

        for col_name, col_type in columns.items():
            if col_name not in existing_cols:
                try:
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}")
                    added_count += 1
                    logger.info(f"Added column {table_name}.{col_name} ({col_type})")
                except sqlite3.OperationalError as e:
                    logger.warning(f"Failed to add {table_name}.{col_name}: {e}")

    conn.commit()
    conn.close()

    if added_count > 0:
        logger.info(f"Migration complete: added {added_count} columns")
    else:
        logger.info("Database schema is up to date")


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    db_file = sys.argv[1] if len(sys.argv) > 1 else "data.db"
    auto_migrate(db_file)
