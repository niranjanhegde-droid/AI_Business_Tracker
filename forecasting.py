import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import plotly.graph_objects as go

def forecast_sales(df, days=30):
    if df.empty or len(df) < 10:
        return None, "Need at least 10 sales records to forecast."

    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    daily = df.groupby('date')['total'].sum().reset_index()
    daily['day_num'] = (daily['date'] - daily['date'].min()).dt.days

    X = daily[['day_num']]
    y = daily['total']
    model = LinearRegression()
    model.fit(X, y)

    last_day = daily['day_num'].max()
    future_days = np.arange(last_day+1, last_day+days+1).reshape(-1,1)
    future_dates = pd.date_range(daily['date'].max() + pd.Timedelta(days=1), periods=days)
    preds = np.maximum(model.predict(future_days), 0)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily['date'], y=daily['total'],
                             name='Actual', line=dict(color='#2196F3')))
    fig.add_trace(go.Scatter(x=future_dates, y=preds,
                             name='Forecast',
                             line=dict(color='#FF9800', dash='dash')))
    fig.update_layout(title=f'🔮 {days}-Day Sales Forecast',
                      xaxis_title='Date', yaxis_title='Revenue (₹)')

    r2 = model.score(X, y)
    msg = f"Model R² Score: {r2:.2f} | Predicted avg/day: ₹{preds.mean():,.2f}"
    return fig, msg