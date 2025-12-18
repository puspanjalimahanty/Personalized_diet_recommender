from flask import Flask, render_template, request,redirect, url_for, session, flash
from models import db, Meal,User
from werkzeug.security import generate_password_hash, check_password_hash
import pickle
import numpy as np
import pandas as pd   # ✅ Added to handle feature names properly

# ------------------- Flask Setup -------------------
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///meals.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.secret_key = 'supersecretkey'  # Needed for sessions


# ------------------- Load Trained Model -------------------
model = pickle.load(open('diet_model.pkl', 'rb'))

with app.app_context():
    db.create_all()

# ------------------- Home Route -------------------
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))

        new_user = User(name=name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials, please try again.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')



@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ------------------- Recommend Route -------------------
@app.route('/recommend', methods=['POST'])

def recommend():
    
    age = int(request.form['age'])
    gender = request.form['gender']
    weight = float(request.form['weight'])
    height = float(request.form['height'])
    activity = float(request.form['activity'])
    goal = request.form['goal']
    food_type = request.form['food_type']
    

    # --- Step 1: Calculate Calories ---
    if gender == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    tdee = bmr * activity
    calories = tdee - 500 if goal == 'lose' else tdee + 300 if goal == 'gain' else tdee

    # --- Step 2: Query Meals from DB ---
    meals = Meal.query.filter_by(meal_type=food_type, goal_type=goal).all()
    if not meals:
        meals = Meal.query.all()  # fallback if no match

    # --- Step 3: Rank Meals using ML Model ---
    ranked = []
    for m in meals:
        # Convert input to a DataFrame to match training format
        features = pd.DataFrame(
            [[m.calories, m.protein, m.carbs, m.fat]],
            columns=['calories', 'protein', 'carbs', 'fat']
        )

        # Handle goal mapping dynamically
        goal_map = {'lose': 0, 'maintain': 1, 'gain': 2}
        goal_index = goal_map.get(goal, 1)

        # Ensure this goal exists in model.classes_
        if hasattr(model, 'classes_'):
            if goal_index not in model.classes_:
                goal_index = model.classes_[0]
            try:
                class_pos = list(model.classes_).index(goal_index)
            except ValueError:
                class_pos = 0
        else:
            class_pos = 0

        # Get probability for this goal
        prob = model.predict_proba(features)[0][class_pos]
        ranked.append((m, round(prob * 100, 2)))

    ranked.sort(key=lambda x: x[1], reverse=True)

    # --- Step 4: Split into Breakfast, Lunch, Dinner ---
    breakfast = ranked[:5]
    lunch = ranked[5:10]
    dinner = ranked[10:15]

    # --- Step 5: Summary Totals ---
    total_protein = sum(m.protein for m, _ in ranked[:15])
    total_carbs = sum(m.carbs for m, _ in ranked[:15])
    total_fat = sum(m.fat for m, _ in ranked[:15])

    # --- Step 6: Render Result Template ---
    return render_template(
        'result.html',
        calories=round(calories),
        breakfast=breakfast,
        lunch=lunch,
        dinner=dinner,
        total_protein=round(total_protein),
        total_carbs=round(total_carbs),
        total_fat=round(total_fat)
    )

# ------------------- Run App -------------------
if __name__ == '__main__':
    app.run(debug=True)
