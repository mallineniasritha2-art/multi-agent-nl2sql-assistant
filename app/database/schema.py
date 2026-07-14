DATABASE_SCHEMA = {
    "Categories": """
        Table: Categories
        Columns:
          - category_id: SERIAL PRIMARY KEY
          - category_name: VARCHAR(255) NOT NULL (e.g. 'Electronics', 'Clothing', 'Books')
    """,

    "Products": """
        Table: Products
        Columns:
          - product_id: SERIAL PRIMARY KEY
          - product_name: VARCHAR(255) NOT NULL (e.g. 'Laptop 123', 'Smart Watch 456')
          - category_id: INT REFERENCES Categories(category_id)
          - price: DECIMAL(10, 2) NOT NULL
          - stock: INT NOT NULL
    """,

    "Customers": """
        Table: Customers
        Columns:
          - customer_id: SERIAL PRIMARY KEY
          - first_name: VARCHAR(255) NOT NULL
          - last_name: VARCHAR(255) NOT NULL
          - email: VARCHAR(255) UNIQUE NOT NULL
          - city: VARCHAR(255) NOT NULL
          - state: VARCHAR(255) NOT NULL
          - signup_date: DATE NOT NULL
    """,

    "Orders": """
        Table: Orders
        Columns:
          - order_id: SERIAL PRIMARY KEY
          - customer_id: INT REFERENCES Customers(customer_id)
          - order_date: DATE NOT NULL
          - total_amount: DECIMAL(10, 2) NOT NULL
    """,

    "OrderItems": """
        Table: OrderItems
        Columns:
          - order_item_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - product_id: INT REFERENCES Products(product_id)
          - quantity: INT NOT NULL
          - subtotal: DECIMAL(10, 2) NOT NULL
    """,

    "Payments": """
        Table: Payments
        Columns:
          - payment_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - payment_method: VARCHAR(100) NOT NULL (e.g. 'Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'Cash on Delivery')
          - payment_status: VARCHAR(50) NOT NULL (e.g. 'Completed', 'Pending', 'Failed')
          - payment_date: DATE NOT NULL
    """,

    "Shipping": """
        Table: Shipping
        Columns:
          - shipping_id: SERIAL PRIMARY KEY
          - order_id: INT REFERENCES Orders(order_id)
          - shipping_address: VARCHAR(255) NOT NULL
          - shipping_status: VARCHAR(50) NOT NULL (e.g. 'Delivered', 'Shipped', 'Out for Delivery', 'Cancelled')
          - delivery_date: DATE NOT NULL
    """,

    "Reviews": """
        Table: Reviews
        Columns:
          - review_id: SERIAL PRIMARY KEY
          - customer_id: INT REFERENCES Customers(customer_id)
          - product_id: INT REFERENCES Products(product_id)
          - rating: INT NOT NULL (1 to 5)
          - review_text: TEXT
          - review_date: DATE NOT NULL
    """
}