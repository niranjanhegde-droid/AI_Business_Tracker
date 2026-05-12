import anthropic
import pandas as pd

def get_insights(sales_df, expense_df):
    revenue = sales_df['total'].sum() if not sales_df.empty else 0
    expenses = expense_df['amount'].sum() if not expense_df.empty else 0
    profit = revenue - expenses

    top_products = ""
    if not sales_df.empty:
        tp = sales_df.groupby('product')['total'].sum().nlargest(3)
        top_products = ", ".join([f"{k}: ${v:,.0f}" for k,v in tp.items()])

    top_categories = ""
    if not expense_df.empty:
        tc = expense_df.groupby('category')['amount'].sum().nlargest(3)
        top_categories = ", ".join([f"{k}: ${v:,.0f}" for k,v in tc.items()])

    prompt = f"""You are a senior business analyst.
Analyze this retail business data and give 5 sharp, actionable insights:

Revenue: ${revenue:,.2f}
Expenses: ${expenses:,.2f}
Net Profit: ${profit:,.2f}
Top Products: {top_products}
Top Expense Categories: {top_categories}

Focus on: cost reduction, revenue growth, risks, and opportunities.
Use bullet points. Be specific with numbers. Keep it under 300 words."""

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

def chat_with_data(messages, sales_df, expense_df):
    system = f"""You are a helpful business data assistant.
Answer questions using ONLY this data:
Sales records: {sales_df.to_string() if not sales_df.empty else 'None'}
Expense records: {expense_df.to_string() if not expense_df.empty else 'None'}
Total Revenue: ${sales_df['total'].sum() if not sales_df.empty else 0:,.2f}
Total Expenses: ${expense_df['amount'].sum() if not expense_df.empty else 0:,.2f}
Keep answers concise and data-driven."""

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        system=system,
        messages=messages
    )
    return response.content[0].text