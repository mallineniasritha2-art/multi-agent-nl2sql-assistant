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

for _ in range(15000):

    order_id = random.randint(1,5000)
    product_id = random.randint(1,500)

    quantity = random.randint(1,5)

    price = random.uniform(100,5000)

    subtotal = round(price * quantity,2)

    cur.execute("""
        INSERT INTO OrderItems
        (order_id, product_id, quantity, subtotal)
        VALUES (%s,%s,%s,%s)
    """,(
        order_id,
        product_id,
        quantity,
        subtotal
    ))

conn.commit()
cur.close()
conn.close()

print("✅ 15000 Order Items Inserted!")