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

products = [
    "Laptop","Smartphone","Tablet","Smart Watch","Headphones",
    "Bluetooth Speaker","Gaming Mouse","Keyboard","Monitor","Printer",
    "Office Chair","Study Table","Backpack","Shoes","T-Shirt",
    "Jeans","Jacket","Coffee Maker","Microwave","Mixer Grinder",
    "Vacuum Cleaner","Book","Notebook","Pen","Water Bottle",
    "Football","Cricket Bat","Yoga Mat","Toy Car","Doll"
]

for _ in range(500):
    cur.execute("""
        INSERT INTO Products(product_name, category_id, price, stock)
        VALUES (%s, %s, %s, %s)
    """, (
        random.choice(products) + " " + str(random.randint(100,999)),
        random.randint(1,20),
        round(random.uniform(100,50000),2),
        random.randint(5,500)
    ))

conn.commit()
cur.close()
conn.close()

print("✅ 500 Products Inserted Successfully!")