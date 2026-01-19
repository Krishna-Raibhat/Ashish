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

    genders = ['Male', 'Female', 'Other']  # ✅ pass this to template

    if request.method == 'POST':
        try:
            weight = request.POST.get('weight')
            height = request.POST.get('height')
            gender = request.POST.get('gender', 'Other')

            if not weight or not height:
                raise ValueError("Height and Weight are required")

            weight = float(weight)
            height = float(height)
            if height <= 0 or weight <= 0:
                raise ValueError("Height and Weight must be greater than 0")

            height_m = height / 100
            bmi = round(weight / (height_m ** 2), 1)

            if bmi < 18.5:
                category = "Underweight"
            elif 18.5 <= bmi < 25:
                category = "Normal weight"
            elif 25 <= bmi < 30:
                category = "Overweight"
            else:
                category = "Obese"

        except Exception:
            bmi = None
            category = None
            error = "Please enter valid height and weight."

    return render(request, 'nutrition/bmi_calculator.html', {
        'bmi': bmi,
        'category': category,
        'gender': gender,
        'error': error,
        'genders': genders  # ✅ pass list to template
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
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Post, Comment
from .forms import PostForm, CommentForm
from django.core.paginator import Paginator
from django.db.models import Q

# List all posts with pagination and filtering
def post_list(request):
    posts = Post.objects.all().order_by('-created_at')  # newest first

    # Optional filtering by user or topic
    user_filter = request.GET.get('user')
    topic_filter = request.GET.get('topic')
    if user_filter:
        posts = posts.filter(author__username=user_filter)
    if topic_filter:
        posts = posts.filter(topic__icontains=topic_filter)  # assuming 'topic' field exists

    paginator = Paginator(posts, 6)  # 6 posts per page (2 per row if using Bootstrap grid)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'engagement/post_list.html', {'page_obj': page_obj})

# Create post (login required)

@login_required
@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user  # always track the real owner

            if 'anonymous' in request.POST:
                post.author = None  # hide name
            else:
                post.author = request.user

            post.save()
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'engagement/post_create.html', {'form': form})

# Update post (login required, only owner)
@login_required
@login_required
def update_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.owner != request.user:  # check ownership via owner
        return redirect('post_list')

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_list')
    else:
        form = PostForm(instance=post)
    return render(request, 'engagement/post_update.html', {'form': form, 'post': post})

# Delete post (login required, only owner)
@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    post.delete()
    return redirect('post_list')

# Add comment (login required)
@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
    return redirect('post_list')

# Like / unlike a post (login required)
@login_required
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    user = request.user
    if user in post.likes.all():
        post.likes.remove(user)
    else:
        post.likes.add(user)
    return redirect('post_list')



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Event, EventRegistration

from django.utils import timezone
from django.core.paginator import Paginator

def event_list(request):
    # Only future events
    events = Event.objects.filter(event_time__gte=timezone.now()).order_by('event_time')

    # Pagination (e.g., 6 per page)
    paginator = Paginator(events, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'events/event_list.html', {'page_obj': page_obj})


def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    registered = False
    if request.user.is_authenticated:
        registered = EventRegistration.objects.filter(event=event, user=request.user).exists()

    return render(request, 'events/event_detail.html', {'event': event, 'registered': registered})


from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib.auth.decorators import login_required
from .models import Event, EventRegistration

@login_required
def register_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Check if user already registered
    if EventRegistration.objects.filter(event=event, user=request.user).exists():
        messages.warning(request, "You've already registered for this event.")
        return redirect('event_list')

    if request.method == 'POST':
        # Create registration
        EventRegistration.objects.create(event=event, user=request.user)
        messages.success(request, f"Successfully registered for '{event.title}'!")
        return redirect('event_list')  # redirect back to event list

    # GET request: show registration page
    return render(request, 'events/event_register.html', {'event': event})
