from app import app, db
from models import Meal
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle

with app.app_context():
    # Fetch data from database
    meals = Meal.query.all()
    data = [{
        'calories': m.calories,
        'protein': m.protein,
        'carbs': m.carbs,
        'fat': m.fat,
        'goal_type': m.goal_type
    } for m in meals]

    df = pd.DataFrame(data)
    print(f"✅ Loaded {len(df)} meals from database.")

    # Encode goal_type into numbers
    mapping = {'lose': 0, 'maintain': 1, 'gain': 2}
    df = df[df['goal_type'].isin(mapping.keys())]
    df['goal_type_encoded'] = df['goal_type'].map(mapping)

    # Prepare features and labels
    X = df[['calories', 'protein', 'carbs', 'fat']]
    y = df['goal_type_encoded']

    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate accuracy
    acc = model.score(X_test, y_test)
    print(f"✅ Model trained successfully! Accuracy: {acc*100:.2f}%")

    # Save model
    with open('diet_model.pkl', 'wb') as f:
        pickle.dump(model, f)

    print("💾 Model saved as diet_model.pkl")
