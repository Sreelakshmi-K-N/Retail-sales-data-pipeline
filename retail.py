import pandas as pd
from pymongo import MongoClient
import os
#ETL / ELT Pipeline for Employee Data
#Extract - csv to pandas DataFrame
retail_df = pd.read_csv(os.path.join(os.path.dirname(__file__), 'retail.csv'))

#Load - lake pandas DataFrame to MongoDB
client = MongoClient('mongodb+srv://sreelakshmikn33:sree123@cluster0.bcwlaqz.mongodb.net/')
db = client['lake_retail']
collection = db['retails']
collection.delete_many({})
collection.insert_many(retail_df.to_dict('records'))
print('Retail loaded to lake database')

#Transform - MongoDB to pandas DataFrame
# Transform - Clean and Aggregate Retail Sales Data

# Convert to correct datatypes
retail_df['quantity'] = pd.to_numeric(retail_df['quantity'], errors='coerce').fillna(0).astype(int)
retail_df['price'] = pd.to_numeric(retail_df['price'], errors='coerce').fillna(0.0)
retail_df['timestamp'] = pd.to_datetime(retail_df['timestamp'], errors='coerce')

# Remove rows with missing required fields
retail_df.dropna(subset=['product', 'timestamp', 'store'], inplace=True)

# Create new column 'total' = quantity * price
retail_df['total'] = retail_df['quantity'] * retail_df['price']

# Aggregate total sales per product
product_sales_df = retail_df.groupby('product')['total'].sum().reset_index()

# Aggregate total sales per store
store_sales_df = retail_df.groupby('store')['total'].sum().reset_index()

# Aggregate total sales per day
date_sales_df = retail_df.groupby(retail_df['timestamp'].dt.date)['total'].sum().reset_index()
date_sales_df.rename(columns={'timestamp': 'date'}, inplace=True)

#Load - warehouse pandas DataFrame to MongoDB
client = MongoClient('mongodb+srv://sreelakshmikn33:sree123@cluster0.bcwlaqz.mongodb.net/')
db = client['warehouse_retail']

# 1. Cleaned retail data
collection = db['retails']
collection.delete_many({})
collection.insert_many(retail_df.to_dict('records'))
print('Cleaned retail transactions loaded to warehouse_retail.retails')

# 2. Product-wise sales
collection = db['product_sales']
collection.delete_many({})
collection.insert_many(product_sales_df.to_dict('records'))
print('Product-wise total sales loaded to warehouse_retail.product_sales')

# 3. Store-wise sales
collection = db['store_sales']
collection.delete_many({})
collection.insert_many(store_sales_df.to_dict('records'))
print('Store-wise total sales loaded to warehouse_retail.store_sales')