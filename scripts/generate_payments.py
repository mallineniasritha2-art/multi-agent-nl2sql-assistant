from faker import Faker
import psycopg2
import random

fake = Faker()

conn = psycopg2.connect(
    host="localhost",
    database="ecommerce_ai",
    user="postgres",
    password="ASRITHAACHI@1312"
)

cur = conn.cursor()

methods = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery"]
statuses = ["Completed", "Pending", "Failed"]

for order_id in range(1, 5001):
    cur.execute("""
        INSERT INTO Payments(order_id, payment_method, payment_status, payment_date)
        VALUES (%s, %s, %s, %s)
    """, (
        order_id,
        random.choice(methods),
        random.choice(statuses),
        fake.date_between(start_date="-2y", end_date="today")
    ))

conn.commit()
cur.close()
conn.close()

print("✅ Payments Inserted Successfully!")