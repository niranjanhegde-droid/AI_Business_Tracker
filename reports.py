import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def monthly_revenue_chart(df):
    if df.empty: return None
    df = df.copy()
    df['month'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m')
    monthly = df.groupby('month')['total'].sum().reset_index()
    return px.bar(monthly, x='month', y='total',
                  title='📅 Monthly Revenue', color='total',
                  color_continuous_scale='Teal')

def expense_by_category(df):
    if df.empty: return None
    cat = df.groupby('category')['amount'].sum().reset_index()
    return px.pie(cat, names='category', values='amount',
                  title='💸 Expenses by Category',
                  color_discrete_sequence=px.colors.sequential.RdBu)

def top_products(df):
    if df.empty: return None
    top = df.groupby('product')['total'].sum().nlargest(8).reset_index()
    return px.bar(top, x='total', y='product', orientation='h',
                  title='🏆 Top Products by Revenue',
                  color='total', color_continuous_scale='Blues')

def profit_by_category(df):
    if df.empty or 'profit' not in df.columns: return None
    grp = df.groupby('category')['profit'].sum().reset_index()
    return px.bar(grp, x='category', y='profit',
                  title='📊 Profit by Category',
                  color='profit', color_continuous_scale='RdYlGn')

def profit_loss_summary(sales_df, expense_df):
    revenue = sales_df['total'].sum() if not sales_df.empty else 0
    expenses = expense_df['amount'].sum() if not expense_df.empty else 0
    profit = revenue - expenses
    return round(revenue, 2), round(expenses, 2), round(profit, 2)