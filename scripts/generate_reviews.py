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

for _ in range(3000):
    cur.execute("""
        INSERT INTO Reviews(customer_id, product_id, rating, review_text, review_date)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        random.randint(1, 1000),
        random.randint(1, 500),
        random.randint(1, 5),
        fake.sentence(),
        fake.date_between(start_date="-2y", end_date="today")
    ))

conn.commit()
cur.close()
conn.close()

print("✅ Reviews Inserted Successfully!")