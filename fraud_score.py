from sqlalchemy import create_engine, text
import pandas as pd
import joblib
from datetime import datetime

# -----------------------------
# 1️⃣ Connect to MSSQL
# -----------------------------
engine = create_engine(
    "mssql+pyodbc://@AMBDHICTPC\\SQLEXPRESS/BankDB?"
    "driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# -----------------------------
# 2️⃣ Load trained model
# -----------------------------
MODEL_FILE = "fraud_model_v1.joblib"
model = joblib.load(MODEL_FILE)

# -----------------------------
# 3️⃣ Load unscored transactions
# -----------------------------
query = """
SELECT t.TransactionID, t.AccountID, t.Amount, t.MerchantID, t.MCC, t.Channel, t.Location
FROM Transactions t
LEFT JOIN FraudFlags f ON t.TransactionID = f.TransactionID
WHERE f.TransactionID IS NULL
"""
df = pd.read_sql(query, engine)

if df.empty:
    print("No new transactions to score.")
    exit()

# -----------------------------
# 4️⃣ Encode categorical features
# -----------------------------
# Make sure these match your training encoding
channel_map = {'POS': 0, 'Online': 1, 'ATM': 2}
location_map = {'Manila': 0, 'Cebu': 1, 'Davao': 2}

df['Channel'] = df['Channel'].map(channel_map)
df['Location'] = df['Location'].map(location_map)

# -----------------------------
# 5️⃣ Predict fraud
# -----------------------------
features = ['AccountID', 'Amount', 'MerchantID', 'MCC', 'Channel', 'Location']
df['IsFraud'] = model.predict(df[features])
df['Score'] = model.predict_proba(df[features])[:, 1]

# -----------------------------
# 6️⃣ Insert flagged transactions into FraudFlags
# -----------------------------
flagged = df[df['IsFraud'] == 1]

if not flagged.empty:
    with engine.begin() as conn:  # auto-commit
        for _, row in flagged.iterrows():
            conn.execute(
                text("""
                INSERT INTO FraudFlags (TransactionID, AccountID, Score, IsFraud, CreatedAt, Notes)
                VALUES (:TransactionID, :AccountID, :Score, :IsFraud, :CreatedAt, :Notes)
                """),
                {
                    "TransactionID": row.TransactionID,
                    "AccountID": row.AccountID,
                    "Score": float(row.Score),
                    "IsFraud": int(row.IsFraud),
                    "CreatedAt": datetime.now(),
                    "Notes": "Flagged by AI model"
                }
            )
    print(f"{len(flagged)} transactions flagged and inserted into FraudFlags.")
else:
    print("No transactions flagged as fraud.")
