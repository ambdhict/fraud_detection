from sqlalchemy import create_engine
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import warnings
warnings.filterwarnings("ignore")

# Database connection
engine = create_engine(
    "mssql+pyodbc://@AMBDHICTPC\\SQLEXPRESS/BankDB?"
    "driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# Load transactions
df = pd.read_sql("SELECT * FROM Transactions", engine, parse_dates=['TransactionTime'])

# Encode categorical columns
for col in ['Channel', 'Location']:
    encoder = LabelEncoder()
    df[col] = encoder.fit_transform(df[col].astype(str))

# Features & label
features = ['AccountID', 'Amount', 'MerchantID', 'MCC', 'Channel', 'Location']
X = df[features]
y = df['IsFraud']

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
model.fit(X_train, y_train)

# Save trained model
MODEL_FILE = "fraud_model_v1.joblib"
joblib.dump(model, MODEL_FILE)
print(f"Model saved as {MODEL_FILE}")
