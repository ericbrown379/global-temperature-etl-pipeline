import pandas as pd

# Read full file in one go so pandas can correctly infer dtypes across the whole file
csv_path = '/Users/ericbrown/dev/global-temperature-etl-pipeline/data/raw/city_temperature.csv'
df = pd.read_csv(csv_path, low_memory=False)

print("Loaded CSV:", csv_path)
print("Columns:", df.columns.tolist())
print('\nData types:')
print(df.dtypes)

# print('\nData sample:')
# print(df.head().to_string(index=False))

# # Inspect the column flagged in the original warning (Columns (2) -> index 2, third column)
# try:
# 	col_index = 2
# 	col_name = df.columns[col_index]
# 	print(f"\nInspecting column {col_index} -> '{col_name}':")
# 	# show types present in the column
# 	type_counts = df[col_name].apply(lambda x: type(x)).value_counts()
# 	print('\nValue types (sample):')
# 	print(type_counts)
# 	# show some string values if strings are present
# 	mask_str = df[col_name].apply(lambda x: isinstance(x, str))
# 	if mask_str.any():
# 		print('\nFirst 20 string values in the column:')
# 		print(df.loc[mask_str, col_name].head(20).tolist())
# except Exception as e:
# 	print('Could not inspect column index 2:', e)

# # If the column is 'State' we can coerce it to pandas string dtype to avoid mixed-type issues
# if 'State' in df.columns:
# 	print("\nCoercing 'State' column to pandas string dtype to normalize missing values and types...")
# 	df['State'] = df['State'].astype('string')
# 	print("\nData types after coercion:")
# 	print(df.dtypes)

# df.info()
# df.describe(include='all')  
# df[df["AvgTemperature"] == -99].head(20)
# df["AvgTemperature"].describe()
# # invalid month/day ranges
# df[(df["Month"] < 1) | (df["Month"] > 12)].head()
# df[(df["Day"] < 1) | (df["Day"] > 31)].head()

# # 1) Standardize column names
# df.columns = (
#     df.columns.str.strip().str.lower()
#     .str.replace(" ", "_").str.replace("-", "_")
# )

# # 2) Fix types
# for c in ["month", "day", "year"]:
#     df[c] = pd.to_numeric(df[c], errors="coerce")

# df["avgtemperature"] = pd.to_numeric(df["avgtemperature"], errors="coerce")

# # 3) Handle sentinel missing temps (-99 is common)
# df.loc[df["avgtemperature"] == -99, "avgtemperature"] = pd.NA

# # 4) Build a real date column (critical for partitioning in BigQuery)
# df["date"] = pd.to_datetime(
#     dict(year=df["year"], month=df["month"], day=df["day"]),
#     errors="coerce"
# )

# # 5) Drop rows with impossible/unknown dates
# df = df.dropna(subset=["date"])

# # 6) Optional: drop rows where temperature is missing
# df = df.dropna(subset=["avgtemperature"])

# # 7) Optional: remove duplicates
# df = df.drop_duplicates()

# df.head(), df.info()
