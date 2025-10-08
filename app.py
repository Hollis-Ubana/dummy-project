from flask import Flask, render_template_string
import random

app = Flask(__name__)

activites = {
    1: "Write what your Anti-Vision for your life",
    2: "Hug a family member or loved one",
    3: "Sit with your thoughts for 5 minutes",
    4: "Call someone you've been meaning to",
    5: "Write down 3 things you are grateful for",
    6: "Translate a sentence you like to another language",
    7: "Watch a 3 minute animation on how something works or happens",
    8: "Create a playlist of your current mood",
    9: "Write a very short story",
    10: "Write 3 tasks for the day and complete 1",
    11: "Compliment a stranger",
    12: "Read the Wikipedia article of the day",
    13: "Rearrange a corner of your space",
    14: "Update your wallpaper",
    15: "Watch the clouds or the sunset",
    16: "Watch a tutorial and practice cooking a meal you haven't prepapred before",
    17: "Look up the story of an artist you like",
    18: "Set your phone DND for 30 minutes",
    19: "Close your eyes and remember your happiest memory",
    20: "Take an online personality or creativity quiz",
    }

# ✅ HTML design for the page (simple & clean)
template = """
<!DOCTYPE html>
<html>
<head>
    <title>Scroll Breaker</title>
    <style>
        body { 
            font-family: Poppins, sans-serif; 
            text-align: center; 
            margin-top: 50px; 
            background-color: #f7fafc; 
        }
        .card { 
            background: white; 
            padding: 30px; 
            border-radius: 12px; 
            width: 60%; 
            margin: auto; 
            box-shadow: 0 4px 10px rgba(0,0,0,0.1); 
        }
        button { 
            background: #4a90e2; 
            color: white; 
            border: none; 
            padding: 10px 20px; 
            border-radius: 8px; 
            cursor: pointer; 
        }
        button:hover { background: #357abd; }
    </style>
</head>
<body>
    <div class="card">
        <h2>💡 Scroll Breaker 💡</h2>
        <p>{{ activity }}</p>
        <form method="post">
            <button type="submit">Get Another Activity</button>
        </form>
    </div>
</body>
</html>
"""

# ✅ Flask route
@app.route("/", methods=["GET", "POST"])
def home():
    # Pick a random activity
    activity = random.choice(list(activites.values()))
    # Render the page with the chosen activity
    return render_template_string(template, activity=activity)

# ✅ Run app
if __name__ == "__main__":
    app.run(debug=True)
