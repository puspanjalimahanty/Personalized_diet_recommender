from app import app, db
from models import Meal
import pandas as pd

# Load the cleaned dataset
df = pd.read_csv('dataset/meals_cleaned.csv')

with app.app_context():
    # Clear existing records (optional)
    db.session.query(Meal).delete()

    # Loop through dataset and insert into DB
    for _, row in df.iterrows():
        meal = Meal(
            meal_name = row['meal_name'],
            meal_type = row['meal_type'],
            calories = float(row['calories']),
            protein = float(row['protein']),
            carbs = float(row['carbs']),
            fat = float(row['fat']),
            goal_type = row['goal_type']
        )
        db.session.add(meal)
    
    db.session.commit()
    print("✅ All meals imported into the database successfully!")
