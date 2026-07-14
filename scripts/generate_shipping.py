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

statuses = ["Delivered", "Shipped", "Out for Delivery", "Cancelled"]

for order_id in range(1, 5001):
    cur.execute("""
        INSERT INTO Shipping(order_id, shipping_address, shipping_status, delivery_date)
        VALUES (%s, %s, %s, %s)
    """, (
        order_id,
        fake.address(),
        random.choice(statuses),
        fake.date_between(start_date="-2y", end_date="today")
    ))

conn.commit()
cur.close()
conn.close()

print("✅ Shipping Inserted Successfully!")