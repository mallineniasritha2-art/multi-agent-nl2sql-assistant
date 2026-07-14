import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

# Add current directory to path to allow importing app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

def safe_print(*args, **kwargs):
    sep = kwargs.get("sep", " ")
    end = kwargs.get("end", "\n")
    file = kwargs.get("file", sys.stdout)
    text = sep.join(map(str, args)) + end
    # Encode using cp1252 and replace unsupported characters, then decode to print safely on Windows
    safe_text = text.encode("cp1252", errors="replace").decode("cp1252")
    file.write(safe_text)
    file.flush()

def create_database():
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "ASRITHAACHI@1312")
    dbname = os.getenv("DB_NAME", "ecommerce_ai")

    safe_print("Checking database existence...")
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{dbname}';")
        exists = cur.fetchone()
        if not exists:
            safe_print(f"Creating database '{dbname}'...")
            cur.execute(f"CREATE DATABASE {dbname};")
            safe_print(f"Database '{dbname}' created successfully!")
        else:
            safe_print(f"Database '{dbname}' already exists.")
            
        cur.close()
        conn.close()
    except Exception as e:
        safe_print(f"[ERROR] Error creating database: {e}")
        sys.exit(1)

def create_tables():
    from app.database.db import get_connection
    safe_print("Dropping existing tables to ensure a clean slate...")
    
    drop_queries = [
        "DROP TABLE IF EXISTS Reviews CASCADE;",
        "DROP TABLE IF EXISTS Shipping CASCADE;",
        "DROP TABLE IF EXISTS Payments CASCADE;",
        "DROP TABLE IF EXISTS OrderItems CASCADE;",
        "DROP TABLE IF EXISTS Orders CASCADE;",
        "DROP TABLE IF EXISTS Customers CASCADE;",
        "DROP TABLE IF EXISTS Products CASCADE;",
        "DROP TABLE IF EXISTS Categories CASCADE;"
    ]
    
    create_queries = [
        """
        CREATE TABLE Categories (
            category_id SERIAL PRIMARY KEY,
            category_name VARCHAR(255) NOT NULL
        );
        """,
        """
        CREATE TABLE Products (
            product_id SERIAL PRIMARY KEY,
            product_name VARCHAR(255) NOT NULL,
            category_id INT REFERENCES Categories(category_id) ON DELETE SET NULL,
            price DECIMAL(10, 2) NOT NULL,
            stock INT NOT NULL
        );
        """,
        """
        CREATE TABLE Customers (
            customer_id SERIAL PRIMARY KEY,
            first_name VARCHAR(255) NOT NULL,
            last_name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            city VARCHAR(255) NOT NULL,
            state VARCHAR(255) NOT NULL,
            signup_date DATE NOT NULL
        );
        """,
        """
        CREATE TABLE Orders (
            order_id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES Customers(customer_id) ON DELETE CASCADE,
            order_date DATE NOT NULL,
            total_amount DECIMAL(10, 2) NOT NULL
        );
        """,
        """
        CREATE TABLE OrderItems (
            order_item_id SERIAL PRIMARY KEY,
            order_id INT REFERENCES Orders(order_id) ON DELETE CASCADE,
            product_id INT REFERENCES Products(product_id) ON DELETE CASCADE,
            quantity INT NOT NULL,
            subtotal DECIMAL(10, 2) NOT NULL
        );
        """,
        """
        CREATE TABLE Payments (
            payment_id SERIAL PRIMARY KEY,
            order_id INT REFERENCES Orders(order_id) ON DELETE CASCADE,
            payment_method VARCHAR(100) NOT NULL,
            payment_status VARCHAR(50) NOT NULL,
            payment_date DATE NOT NULL
        );
        """,
        """
        CREATE TABLE Shipping (
            shipping_id SERIAL PRIMARY KEY,
            order_id INT REFERENCES Orders(order_id) ON DELETE CASCADE,
            shipping_address VARCHAR(255) NOT NULL,
            shipping_status VARCHAR(50) NOT NULL,
            delivery_date DATE NOT NULL
        );
        """,
        """
        CREATE TABLE Reviews (
            review_id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES Customers(customer_id) ON DELETE CASCADE,
            product_id INT REFERENCES Products(product_id) ON DELETE CASCADE,
            rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
            review_text TEXT,
            review_date DATE NOT NULL
        );
        """
    ]
    
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Drop all tables first
        for drop_q in drop_queries:
            cur.execute(drop_q)
            
        # Create all tables
        for create_q in create_queries:
            cur.execute(create_q)
            
        conn.commit()
        cur.close()
        conn.close()
        safe_print("[SUCCESS] All tables created successfully!")
    except Exception as e:
        safe_print(f"[ERROR] Error creating tables: {e}")
        sys.exit(1)

def run_seeders():
    safe_print("Seeding database with mock data...")
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    
    seed_files = [
        "generate_categories.py",
        "generate_products.py",
        "generate_customers.py",
        "generate_orders.py",
        "generate_orderitems.py",
        "generate_payments.py",
        "generate_shipping.py",
        "generate_reviews.py"
    ]
    
    for seed_file in seed_files:
        filepath = os.path.join(scripts_dir, seed_file)
        safe_print(f"Running {seed_file}...")
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                code = f.read()
            
            from app.database.db import get_connection
            import psycopg2
            
            original_connect = psycopg2.connect
            
            def mock_connect(*args, **kwargs):
                psycopg2.connect = original_connect
                try:
                    conn = get_connection()
                finally:
                    psycopg2.connect = mock_connect
                return conn
            
            psycopg2.connect = mock_connect
            
            exec_globals = {
                "__name__": "__main__",
                "psycopg2": psycopg2,
                "print": safe_print
            }
            
            exec(code, exec_globals)
            
            psycopg2.connect = original_connect
        except Exception as e:
            safe_print(f"[ERROR] Error running {seed_file}: {e}")
            sys.exit(1)
    
    safe_print("[SUCCESS] Database seeding complete!")

if __name__ == "__main__":
    create_database()
    create_tables()
    run_seeders()
