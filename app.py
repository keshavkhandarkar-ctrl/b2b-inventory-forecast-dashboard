import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(page_title="Inventory Dashboard", layout="wide")

# -------------------------------
# Load Data
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_excel("inventory_data.xlsx")
    df.columns = df.columns.str.strip()  # remove extra spaces
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    return df

df = load_data()

st.title("📊 AI-Driven Inventory & Sales Dashboard")

# -------------------------------
# Sidebar Filters
# -------------------------------
st.sidebar.header("🔍 Filters")

category = st.sidebar.selectbox("Select Category", ["All"] + list(df['Category'].dropna().unique()))
region = st.sidebar.selectbox("Select Region", ["All"] + list(df['Region'].dropna().unique()))

filtered_df = df.copy()

if category != "All":
    filtered_df = filtered_df[filtered_df['Category'] == category]

if region != "All":
    filtered_df = filtered_df[filtered_df['Region'] == region]

# -------------------------------
# KPIs
# -------------------------------
st.subheader("📌 Key Performance Indicators")

total_sales = int(filtered_df['Sales'].sum())
current_stock = int(filtered_df['Stock_Level'].sum())
low_stock_df = filtered_df[filtered_df['Stock_Level'] < filtered_df['Reorder_Level']]
low_stock_count = len(low_stock_df)

col1, col2, col3 = st.columns(3)

col1.metric("Total Sales", total_sales)
col2.metric("Current Stock", current_stock)
col3.metric("Low Stock Items", low_stock_count)

# -------------------------------
# Forecast (Moving Average)
# -------------------------------
st.subheader("📈 Sales Forecast")

filtered_df = filtered_df.sort_values('Date')

if len(filtered_df) >= 3:
    filtered_df['Forecast'] = filtered_df['Sales'].rolling(window=3).mean()
    st.line_chart(filtered_df.set_index('Date')[['Sales', 'Forecast']])
else:
    st.warning("Not enough data for forecasting")

# -------------------------------
# Sales Trend
# -------------------------------
st.subheader("📊 Sales Trend Over Time")

sales_trend = filtered_df.groupby('Date')['Sales'].sum()

plt.figure()
sales_trend.plot()
plt.xlabel("Date")
plt.ylabel("Sales")
plt.title("Sales Trend")
st.pyplot(plt)

# -------------------------------
# Stock by Category
# -------------------------------
st.subheader("📦 Stock Levels by Category")

category_stock = filtered_df.groupby('Category')['Stock_Level'].sum()

plt.figure()
category_stock.plot(kind='bar')
plt.xlabel("Category")
plt.ylabel("Stock Level")
plt.title("Stock by Category")
st.pyplot(plt)

# -------------------------------
# Region-wise Sales
# -------------------------------
st.subheader("🌍 Region-wise Sales")

region_sales = filtered_df.groupby('Region')['Sales'].sum()

plt.figure()
region_sales.plot(kind='bar')
plt.xlabel("Region")
plt.ylabel("Sales")
plt.title("Sales by Region")
st.pyplot(plt)

# -------------------------------
# Low Stock Table
# -------------------------------
st.subheader("⚠️ Low Stock Products")

if not low_stock_df.empty:
    st.dataframe(low_stock_df)
else:
    st.success("No low stock items")

# -------------------------------
# Insights Section
# -------------------------------
st.subheader("💡 Business Insights")

if not low_stock_df.empty:
    st.write("• Some products frequently go out of stock.")
else:
    st.write("• Inventory levels are currently stable.")

if not filtered_df.empty:
    top_region = filtered_df.groupby('Region')['Sales'].sum().idxmax()
    st.write(f"• Region with highest sales: {top_region}")

st.write("• Inventory should be aligned with demand to avoid stockouts or overstocking.")
