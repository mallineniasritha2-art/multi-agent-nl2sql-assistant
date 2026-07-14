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

categories = [
    "Electronics",
    "Clothing",
    "Books",
    "Home",
    "Beauty",
    "Sports",
    "Toys",
    "Groceries",
    "Furniture",
    "Jewelry",
    "Shoes",
    "Automotive",
    "Health",
    "Music",
    "Office",
    "Garden",
    "Pet Supplies",
    "Gaming",
    "Kitchen",
    "Baby"
]

for category in categories:
    cur.execute("""
        INSERT INTO Categories(category_name)
        VALUES (%s)
    """, (category,))

conn.commit()
cur.close()
conn.close()

print("✅ Categories Inserted!")