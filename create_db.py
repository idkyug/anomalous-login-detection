import sqlite3
import pandas as pd

# Load the new CSV
df = pd.read_csv("logins_for_db_large.csv")
df.reset_index(inplace=True)
df.rename(columns={"index": "id"}, inplace=True)

# Connect to SQLite (creates logins.db if not exists)
conn = sqlite3.connect("logins.db")

# Write DataFrame to SQL table
df.to_sql("logins", conn, if_exists="replace", index=False)

conn.close()
print("✅ Database created as logins.db with 200 users and 2000 logins")


