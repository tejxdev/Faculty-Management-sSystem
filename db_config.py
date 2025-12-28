import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="programmer@123",
        database="faculty_db"
    )


def init_db():
    """Create attendance table if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # attendance table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY,
            faculty_id INT NOT NULL,
            att_date DATE NOT NULL,
            status VARCHAR(16) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB;
        """
    )
    # salary table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS salary (
            id INT AUTO_INCREMENT PRIMARY KEY,
            faculty_id INT NOT NULL,
            amount DECIMAL(10,2) NOT NULL,
            month VARCHAR(7) NOT NULL,
            paid_date DATE,
            notes VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB;
        """
    )
    conn.commit()
    cursor.close()
    conn.close()
