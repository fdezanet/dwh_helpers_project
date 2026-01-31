"""
Script to create a fake SQLite database with fictive customer records.
"""

import sqlite3
from pathlib import Path

# Define the database path
db_path = Path(__file__).parent.parent / "data" / "fakedata.db"

# Ensure the data directory exists
db_path.parent.mkdir(parents=True, exist_ok=True)

# Remove existing database if it exists
if db_path.exists():
    db_path.unlink()
    print(f"Removed existing database at {db_path}")

# Create connection and cursor
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create customers table
cursor.execute(
    """
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        country TEXT,
        registration_date DATE,
        total_purchases DECIMAL(10, 2)
    )
    """
)

# Fake data for customers
fake_customers = [
    {
        "first_name": "Jean",
        "last_name": "Dupont",
        "email": "jean.dupont@example.com",
        "phone": "+33612345678",
        "country": "France",
        "registration_date": "2023-01-15",
        "total_purchases": 1250.50,
    },
    {
        "first_name": "Marie",
        "last_name": "Martin",
        "email": "marie.martin@example.com",
        "phone": "+33623456789",
        "country": "France",
        "registration_date": "2023-03-20",
        "total_purchases": 2340.75,
    },
    {
        "first_name": "Pierre",
        "last_name": "Bernard",
        "email": "pierre.bernard@example.com",
        "phone": "+33634567890",
        "country": "France",
        "registration_date": "2023-05-10",
        "total_purchases": 890.25,
    },
    {
        "first_name": "Sophie",
        "last_name": "Thomas",
        "email": "sophie.thomas@example.com",
        "phone": "+33645678901",
        "country": "Belgium",
        "registration_date": "2023-07-22",
        "total_purchases": 1567.00,
    },
    {
        "first_name": "Luc",
        "last_name": "Robert",
        "email": "luc.robert@example.com",
        "phone": "+32478123456",
        "country": "Belgium",
        "registration_date": "2023-09-05",
        "total_purchases": 3210.90,
    },
    {
        "first_name": "Anne",
        "last_name": "Richard",
        "email": "anne.richard@example.com",
        "phone": "+32412345678",
        "country": "Belgium",
        "registration_date": "2023-11-12",
        "total_purchases": 675.50,
    },
    {
        "first_name": "Marc",
        "last_name": "Laurent",
        "email": "marc.laurent@example.com",
        "phone": "+41791234567",
        "country": "Switzerland",
        "registration_date": "2023-02-28",
        "total_purchases": 2150.00,
    },
    {
        "first_name": "Isabelle",
        "last_name": "Garcia",
        "email": "isabelle.garcia@example.com",
        "phone": "+41782345678",
        "country": "Switzerland",
        "registration_date": "2023-04-14",
        "total_purchases": 1890.75,
    },
    {
        "first_name": "Charles",
        "last_name": "Moreau",
        "email": "charles.moreau@example.com",
        "phone": "+43123456789",
        "country": "Austria",
        "registration_date": "2023-06-30",
        "total_purchases": 2560.25,
    },
    {
        "first_name": "Nathalie",
        "last_name": "Lefevre",
        "email": "nathalie.lefevre@example.com",
        "phone": "+43234567890",
        "country": "Austria",
        "registration_date": "2023-08-17",
        "total_purchases": 1345.60,
    },
]

# Insert data
for customer in fake_customers:
    cursor.execute(
        """
        INSERT INTO customers 
        (first_name, last_name, email, phone, country, registration_date, total_purchases)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            customer["first_name"],
            customer["last_name"],
            customer["email"],
            customer["phone"],
            customer["country"],
            customer["registration_date"],
            customer["total_purchases"],
        ),
    )

# Commit changes
conn.commit()

# Verify the data
cursor.execute("SELECT COUNT(*) FROM customers")
count = cursor.fetchone()[0]
print(f"\nDatabase created successfully at: {db_path}")
print(f"Total records inserted: {count}")

# Display all customers
print("\nCustomers in database:")
cursor.execute("SELECT * FROM customers")
for row in cursor.fetchall():
    print(
        f"  ID: {row[0]}, Name: {row[1]} {row[2]}, Email: {row[3]}, Country: {row[5]}"
    )

# Close connection
conn.close()
print("\nDatabase connection closed.")
