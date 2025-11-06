import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from joblib import dump

data = pd.read_csv('../data/sample_agri_data.csv')
X = data[['N','P','K','Soil_pH','Rainfall','Temperature','Humidity']]
y = data['Yield']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor().fit(X_train, y_train)
dump(model, '../ml/yield_model.joblib')

print("✅ Model trained and saved as yield_model.joblib")
