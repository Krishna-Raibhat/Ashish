from django.shortcuts import render




from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import CustomUserCreationForm

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def home(request):
    return render(request, 'home.html')

from django.shortcuts import render

def bmi_calculator_view(request):
    bmi = None
    category = None
    gender = None
    error = None

    if request.method == 'POST':
        try:
            weight = request.POST.get('weight')
            height = request.POST.get('height')
            gender = request.POST.get('gender', 'Other')

            # ✅ Validation
            if not weight or not height:
                raise ValueError("Height and Weight are required")

            weight = float(weight)   # kg
            height = float(height)   # cm

            if height <= 0 or weight <= 0:
                raise ValueError("Height and Weight must be greater than 0")

            height_m = height / 100
            bmi = round(weight / (height_m ** 2), 1)

            # ✅ WHO BMI Categories
            if bmi < 18.5:
                category = "Underweight"
            elif 18.5 <= bmi < 25:
                category = "Normal weight"
            elif 25 <= bmi < 30:
                category = "Overweight"
            else:
                category = "Obese"

        except Exception as e:
            bmi = None
            category = None
            error = "Please enter valid height and weight."

    return render(request, 'nutrition/bmi_calculator.html', {
        'bmi': bmi,
        'category': category,
        'gender': gender,
        'error': error
    })


import os
import joblib
import pandas as pd
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings

# Load model and scaler from project root
MODEL_PATH = os.path.join(settings.BASE_DIR, 'ml_models', 'logistic_model.pkl')
SCALER_PATH = os.path.join(settings.BASE_DIR, 'ml_models', 'scaler.pkl')

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

# Load food dataset
FOOD_DATA_PATH = os.path.join(settings.BASE_DIR, 'data', 'food.xlsx')
food_df = pd.read_excel(FOOD_DATA_PATH)



# Rename columns for template-safe access
food_df.rename(columns={
    'Food Name': 'food_name',
    'Category': 'category',
    'Calories (kcal/100g)': 'calories',
    'Protein (g)': 'protein',
    'Carbs (g)': 'carbs',
    'Fat (g)': 'fat',
    'Iron (mg)': 'iron',
    'Calcium (mg)': 'calcium',
    'Vitamin C (mg)': 'vitamin_c'
}, inplace=True)

# Encode category for model
food_df['category_encoded'] = food_df['category'].astype('category').cat.codes



@login_required
def recommend_meals(request):
    recommendations = []

    user = request.user
    user_age = getattr(user, 'age', '')
    user_height = getattr(user, 'height_cm', '')
    user_weight = getattr(user, 'weight_kg', '')
    user_goal = getattr(user, 'health_goal', '')

    if request.method == 'POST':
        user_age = request.POST.get('age')
        user_height = request.POST.get('height_cm')
        user_weight = request.POST.get('weight_kg')
        user_goal = request.POST.get('health_goal')

        for _, food in food_df.iterrows():

            label = 0
            if user_goal == 'weight_loss' and food['calories'] < 200:
                label = 1
            elif user_goal == 'muscle_gain' and food['protein'] > 8:
                label = 1
            elif user_goal == 'iron_deficiency' and food['iron'] > 3:
                label = 1
            elif user_goal == 'maintain_weight' and 150 <= food['calories'] <= 300:
                label = 1


            X = pd.DataFrame([{
                'Category_encoded': food['category_encoded'],
                'Calories': food['calories'],
                'Protein': food['protein'],
                'Carbs': food['carbs'],
                'Fat': food['fat'],
                'Iron': food['iron'],
                'Calcium': food['calcium'],
                'Vitamin C': food['vitamin_c']
            }])


            X_scaled = scaler.transform(X)
            pred = model.predict(X_scaled)[0]

            if pred == 1:
                recommendations.append({
                    'food_name': food['food_name'],
                    'calories': round(food['calories'], 1),
                    'protein': round(food['protein'], 1),
                    'iron': round(food['iron'], 1)
                })

        # ✅ Smart sorting
        if user_goal == 'weight_loss':
            recommendations.sort(key=lambda x: x['calories'])
        elif user_goal == 'muscle_gain':
            recommendations.sort(key=lambda x: -x['protein'])
        elif user_goal == 'iron_deficiency':
            recommendations.sort(key=lambda x: -x['iron'])

        # ✅ Limit to Top 10
        recommendations = recommendations[:10]

    return render(request, 'nutrition/recommendation.html', {
        'recommendations': recommendations,
        'user_age': user_age,
        'user_height': user_height,
        'user_weight': user_weight,
        'user_goal': user_goal
    })

# def recommend_meals(request):
#     recommendations = []

#     user = request.user
#     user_age = getattr(user, 'age', '')
#     user_height = getattr(user, 'height_cm', '')
#     user_weight = getattr(user, 'weight_kg', '')
#     user_goal = getattr(user, 'health_goal', '')

#     if request.method == 'POST':
#         user_age = request.POST.get('age')
#         user_height = request.POST.get('height_cm')
#         user_weight = request.POST.get('weight_kg')
#         user_goal = request.POST.get('health_goal')

#         for _, food in food_df.iterrows():

#             label = 0
#             if user_goal == 'weight_loss' and food['calories'] < 200:
#                 label = 1
#             elif user_goal == 'muscle_gain' and food['protein'] > 8:
#                 label = 1
#             elif user_goal == 'iron_deficiency' and food['iron'] > 3:
#                 label = 1
#             elif user_goal == 'maintain_weight' and 150 <= food['calories'] <= 300:
#                 label = 1


#             X = pd.DataFrame([{
#                 'Category_encoded': food['category_encoded'],
#                 'Calories': food['calories'],
#                 'Protein': food['protein'],
#                 'Carbs': food['carbs'],
#                 'Fat': food['fat'],
#                 'Iron': food['iron'],
#                 'Calcium': food['calcium'],
#                 'Vitamin C': food['vitamin_c']
#             }])


#             X_scaled = scaler.transform(X)
#             pred = model.predict(X_scaled)[0]

#             if pred == 1:
#                 recommendations.append({
#                     'food_name': food['food_name'],
#                     'calories': round(food['calories'], 1),
#                     'protein': round(food['protein'], 1),
#                     'iron': round(food['iron'], 1)
#                 })

#         # ✅ Smart sorting
#         if user_goal == 'weight_loss':
#             recommendations.sort(key=lambda x: x['calories'])
#         elif user_goal == 'muscle_gain':
#             recommendations.sort(key=lambda x: -x['protein'])
#         elif user_goal == 'iron_deficiency':
#             recommendations.sort(key=lambda x: -x['iron'])

#         # ✅ Limit to Top 10
#         recommendations = recommendations[:10]

#     return render(request, 'nutrition/recommendation.html', {
#         'recommendations': recommendations,
#         'user_age': user_age,
#         'user_height': user_height,
#         'user_weight': user_weight,
#         'user_goal': user_goal
#     })
