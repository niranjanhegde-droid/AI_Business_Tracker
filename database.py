import sqlite3
import pandas as pd

DB = "business.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, product TEXT, category TEXT,
        quantity INTEGER, unit_price REAL, total REAL, profit REAL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT, category TEXT, description TEXT, amount REAL
    )''')
    conn.commit()
    conn.close()

def get_sales():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM sales ORDER BY date DESC", conn)
    conn.close()
    return df

def get_expenses():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM expenses ORDER BY date DESC", conn)
    conn.close()
    return df

def add_sale(date, product, category, quantity, unit_price, profit=0):
    total = quantity * unit_price
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO sales (date,product,category,quantity,unit_price,total,profit) VALUES (?,?,?,?,?,?,?)",
        (date, product, category, quantity, unit_price, total, profit)
    )
    conn.commit()
    conn.close()

def add_expense(date, category, description, amount):
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO expenses (date,category,description,amount) VALUES (?,?,?,?)",
        (date, category, description, amount)
    )
    conn.commit()
    conn.close()

def clear_all():
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM sales")
    conn.execute("DELETE FROM expenses")
    conn.commit()
    conn.close()