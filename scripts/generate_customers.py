from faker import Faker
import psycopg2

fake = Faker()

conn = psycopg2.connect(
    host="localhost",
    database="ecommerce_ai",
    user="postgres",
    password="ASRITHAACHI@1312"
)

cur = conn.cursor()

for _ in range(1000):
    cur.execute("""
        INSERT INTO Customers
        (first_name, last_name, email, city, state, signup_date)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        fake.first_name(),
        fake.last_name(),
        fake.unique.email(),
        fake.city(),
        fake.state(),
        fake.date_between(start_date="-3y", end_date="today")
    ))

conn.commit()
cur.close()
conn.close()

print("✅ 1000 Customers inserted successfully!")