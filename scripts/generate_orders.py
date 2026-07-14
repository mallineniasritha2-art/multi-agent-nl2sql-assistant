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

for _ in range(5000):
    customer_id = random.randint(1,1000)
    order_date = fake.date_between(start_date="-2y", end_date="today")
    total = round(random.uniform(200,50000),2)

    cur.execute("""
        INSERT INTO Orders(customer_id, order_date, total_amount)
        VALUES (%s,%s,%s)
    """, (
        customer_id,
        order_date,
        total
    ))

conn.commit()
cur.close()
conn.close()

print("✅ 5000 Orders Inserted!")