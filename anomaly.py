import pandas as pd
from sklearn.ensemble import IsolationForest
import plotly.express as px

def detect_anomalies(df):
    if df.empty or len(df) < 10:
        return None, pd.DataFrame(), "Need at least 10 records."

    df = df.copy()
    model = IsolationForest(contamination=0.05, random_state=42)
    df['anomaly'] = model.fit_predict(df[['amount']])
    df['status'] = df['anomaly'].map({1: 'Normal', -1: '⚠️ Anomaly'})

    flagged = df[df['anomaly'] == -1][['date','category','description','amount']]

    fig = px.scatter(df, x='date', y='amount', color='status',
                     color_discrete_map={'Normal':'#4CAF50','⚠️ Anomaly':'#F44336'},
                     title='🚨 Expense Anomaly Detection',
                     hover_data=['category','description'])
    return fig, flagged, f"{len(flagged)} anomalies detected out of {len(df)} records"