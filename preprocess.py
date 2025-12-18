import pandas as pd

# Load dataset
df = pd.read_csv('dataset/All_Diets.csv')

# Drop unused columns
df = df[['Diet_type', 'Recipe_name', 'Cuisine_type', 'Protein(g)', 'Carbs(g)', 'Fat(g)']].copy()

# Rename columns for consistency
df.rename(columns={
    'Diet_type': 'goal_type',
    'Recipe_name': 'meal_name',
    'Cuisine_type': 'meal_type',
    'Protein(g)': 'protein',
    'Carbs(g)': 'carbs',
    'Fat(g)': 'fat'
}, inplace=True)

# Calculate total calories
df['calories'] = (df['protein'] * 4) + (df['carbs'] * 4) + (df['fat'] * 9)
df['calories'] = df['calories'].round(1)

# Clean text
df['meal_name'] = df['meal_name'].astype(str).str.strip()
df['goal_type'] = df['goal_type'].astype(str).str.lower()
df['meal_type'] = df['meal_type'].astype(str).str.lower()

# Standardize goal types (optional mapping)
df['goal_type'] = df['goal_type'].replace({
    'paleo': 'maintain',
    'keto': 'lose',
    'vegan': 'maintain',
    'vegetarian': 'maintain',
    'lowfat': 'lose',
    'highprotein': 'gain'
})

# Save cleaned file
df = df[['meal_name', 'meal_type', 'calories', 'protein', 'carbs', 'fat', 'goal_type']]
df.to_csv('dataset/meals_cleaned.csv', index=False)

print("✅ meals_cleaned.csv created successfully!")
print(df.head())
