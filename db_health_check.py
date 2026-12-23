import database

conn = database.connect_db()

if not conn:
    print("DATABASE CONNECTION FAILED")
    raise SystemExit(1)

cursor = conn.cursor()

cursor.execute("SELECT DATABASE()")
db_name = cursor.fetchone()[0]

print("\nDATABASE:", db_name)
print("\nTABLES AND RECORD COUNTS")
print("-" * 45)

cursor.execute("SHOW TABLES")
tables = cursor.fetchall()

for row in tables:
    table = row[0]
    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} records")

print("-" * 45)
print("READ TEST COMPLETED SUCCESSFULLY")

cursor.close()
conn.close()
