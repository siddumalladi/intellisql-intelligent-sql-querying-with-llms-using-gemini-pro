import sqlite3

def create_database():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()

    # Create table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS STUDENTS (
        NAME TEXT,
        CLASS TEXT,
        MARKS INTEGER,
        COMPANY TEXT
    )
    """)

    # Clear old data (optional)
    cursor.execute("DELETE FROM STUDENTS")

    # Insert sample data
    students = [
        ("Sijo", "BTech", 75, "TCS"),
        ("Arun", "MCom", 82, "Infosys"),
        ("Meena", "BTech", 91, "Wipro"),
        ("Ravi", "MBA", 67, "HCL"),
        ("Sneha", "MCom", 88, "Infosys"),
        ("Kiran", "BTech", 95, "Google"),
    ]

    cursor.executemany("INSERT INTO STUDENTS VALUES (?, ?, ?, ?)", students)

    # Fetch and print data
    data = cursor.execute("SELECT * FROM STUDENTS")
    print("Inserted Data:")
    for row in data:
        print(row)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_database()