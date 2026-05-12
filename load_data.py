import pandas as pd
import sqlite3
from database import init_db, clear_all

DB = "business.db"

def load_superstore(filepath="data/superstore.csv"):
    init_db()
    clear_all()

    df = pd.read_csv(filepath, encoding='latin-1')
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['date'] = df['Order Date'].dt.strftime('%Y-%m-%d')

    conn = sqlite3.connect(DB)

    # --- SALES TABLE ---
    sales_df = pd.DataFrame({
        'date':       df['date'],
        'product':    df['Sub-Category'],
        'category':   df['Category'],
        'quantity':   df['Quantity'],
        'unit_price': (df['Sales'] / df['Quantity']).round(2),
        'total':      df['Sales'].round(2),
        'profit':     df['Profit'].round(2)
    })
    sales_df.to_sql('sales', conn, if_exists='append', index=False)

    # --- EXPENSES TABLE (discount costs + shipping) ---
    expense_df = pd.DataFrame({
        'date':        df['date'],
        'category':    df['Category'],
        'description': df['Sub-Category'] + ' - ' + df['Region'],
        'amount':      (df['Sales'] * df['Discount']).round(2)
    })
    expense_df = expense_df[expense_df['amount'] > 0]
    expense_df.to_sql('expenses', conn, if_exists='append', index=False)

    conn.commit()
    conn.close()

    print(f"✅ Loaded {len(sales_df)} sales records")
    print(f"✅ Loaded {len(expense_df)} expense records")
    print("🚀 Run: streamlit run app.py")

if __name__ == "__main__":
    load_superstore()