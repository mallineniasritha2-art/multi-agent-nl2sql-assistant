import pytest
from app.agents.validator import validate_sql
from app.agents.schema_selector import select_schema
from app.agents.executor import execute_sql

def test_sql_validator_prohibits_modifications():
    # Test that Validator catches unsafe commands
    schema = {"Customers": "customer_id\nemail\n"}
    
    # 1. DROP table
    is_valid, err = validate_sql("DROP TABLE Customers;", schema)
    assert not is_valid
    assert "Security violation" in err or "forbidden" in err
    
    # 2. DELETE rows
    is_valid, err = validate_sql("DELETE FROM Customers WHERE customer_id = 1;", schema)
    assert not is_valid
    assert "Security violation" in err or "forbidden" in err
    
    # 3. UPDATE rows
    is_valid, err = validate_sql("UPDATE Customers SET email='test@example.com' WHERE customer_id=1;", schema)
    assert not is_valid
    
    # 4. INSERT row
    is_valid, err = validate_sql("INSERT INTO Customers (email) VALUES ('test@example.com');", schema)
    assert not is_valid

def test_sql_validator_requires_select():
    # Test that validator rejects queries that don't start with SELECT or WITH
    schema = {"Customers": "customer_id\nemail\n"}
    is_valid, err = validate_sql("SHOW TABLES;", schema)
    assert not is_valid
    assert "must start with a SELECT or WITH" in err

def test_schema_selector_fallback():
    # Test the fallback keyword mapping when JSON select fails
    # Let's check that if the question mentions 'customer', Customers schema is chosen
    selected = select_schema("Show all customer details", "Find customers from Texas")
    assert "Customers" in selected

def test_executor_catches_invalid_connection():
    # Since Postgres connection on an invalid query or host will fail, executor should catch it gracefully
    # and return (False, [], error_message)
    success, results, error_msg = execute_sql("SELECT * FROM NonExistentTable;")
    assert not success
    assert len(results) == 0
    assert len(error_msg) > 0
