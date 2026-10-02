import os
import pandas as pd
import json
from help import calculate_Total , formating_currency
analyze_Data = pd.read_csv('data/sales.csv') 
print("data read sucessfull ")
print(analyze_Data)


# analyze_Data['total_amount'] = analyze_Data['quantity'] * analyze_Data['price']

analyze_Data['total_amount'] = calculate_Total(analyze_Data['price'],analyze_Data['quantity'])
analyze_Data['total_amount'] = analyze_Data['total_amount'].apply(formating_currency)
print(analyze_Data['total_amount'])

os.makedirs('data/output',exist_ok=True)

analyze_Data .to_json('data/output/sales_data.json',orient='records',indent=2)

analyze_Data.to_excel('data/output/sales_excel.xlsx',index=False)
analyze_Data.to_csv('data/output/sales_csv.csv',index=False)

