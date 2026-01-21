
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Silicon Commodity Risk Dashboard", layout="wide")

@st.cache_data
def generate_data():
    np.random.seed(42)
    dates = pd.date_range("2016-01-01", "2026-01-01", freq="D")
    price = 2000.0
    prices = []
    for _ in range(len(dates)):
        price *= (1 + np.random.normal(0.0002, 0.01))
        prices.append(price)

    df = pd.DataFrame(index=dates)
    df["Close"] = prices
    df["Open"] = df["Close"].shift(1).fillna(df["Close"])
    df["High"] = df[["Open","Close"]].max(axis=1) * (1 + np.random.rand(len(df))*0.01)
    df["Low"]  = df[["Open","Close"]].min(axis=1) * (1 - np.random.rand(len(df))*0.01)

    # Macro features
    df["VIX_US"] = 15 + np.random.randn(len(df))*3
    df["DXY"] = 100 + np.random.randn(len(df))*2
    df["Gold"] = 1800 + np.random.randn(len(df))*15
    df["Silver"] = 22 + np.random.randn(len(df))*0.4
    df["Copper"] = 4 + np.random.randn(len(df))*0.05

    # Technical indicators
    df["SMA_20"] = df["Close"].rolling(20).mean()
    df["SMA_50"] = df["Close"].rolling(50).mean()
    df["Volatility_30"] = df["Close"].pct_change().rolling(30).std()

    return df

df = generate_data()

st.title("Silicon Commodity – Risk & Predictive Analytics Platform")

tab1, tab2, tab3, tab4 = st.tabs([
    "Overview",
    "Interactive Candlestick",
    "Macro & Correlation",
    "Prediction & Insights"
])

# ---------------- TAB 1 ----------------
with tab1:
    st.subheader("Executive Snapshot")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest Price", f"{df['Close'].iloc[-1]:.2f}")
    c2.metric("US VIX", f"{df['VIX_US'].iloc[-1]:.2f}")
    c3.metric("DXY", f"{df['DXY'].iloc[-1]:.2f}")
    c4.metric("Copper Price", f"{df['Copper'].iloc[-1]:.2f}")
    st.info("All data shown is synthetic for demonstration. Structure is production-ready.")

# ---------------- TAB 2 ----------------
with tab2:
    st.subheader("10-Year Daily Candlestick (Zoom & Hover Enabled)")

    fig = go.Figure(data=[
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Silicon Price"
        )
    ])

    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_20"], name="SMA 20"))
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_50"], name="SMA 50"))

    fig.update_layout(
        xaxis_rangeslider_visible=True,
        height=550,
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption("You can zoom, pan, and hover on each candle to study OHLC values.")

# ---------------- TAB 3 ----------------
with tab3:
    st.subheader("Rolling Correlation (90 Days)")
    option = st.selectbox("Compare Silicon with:", ["Copper", "Gold", "Silver", "DXY"])
    corr = df["Close"].rolling(90).corr(df[option])
    st.line_chart(corr)
    st.caption("Positive correlation → demand-driven, Negative → macro/FX stress")

# ---------------- TAB 4 ----------------
with tab4:
    st.subheader("Simple Predictive Trend (30-Day Horizon)")
    df["ret_30"] = df["Close"].pct_change(30)
    trend = "UPTREND 📈" if df["ret_30"].iloc[-1] > 0 else "DOWNTREND 📉"
    st.success(f"Predicted Trend: {trend}")

    st.write("### Volatility Indicator")
    st.line_chart(df["Volatility_30"])

    st.write("### Interpretation")
    st.markdown("""
    - Rising volatility + uptrend → **Lock prices early**
    - Rising volatility + downtrend → **Delay & hedge**
    - Low volatility → **Stable procurement window**
    """)
