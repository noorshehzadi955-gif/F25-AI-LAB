# Flask app that predicts Titanic survival using the saved model
import math

import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

# Load the saved pipeline once, when the app starts
model = joblib.load("model.pkl")

PAGE = """
<h1>Titanic Survival Predictor</h1>
<form method="post">
  {% for name, options in choices.items() %}
    <p>{{ name }}:
      <select name="{{ name }}">
        {% for option in options %}
          <option {% if values.get(name) == option %}selected{% endif %}>{{ option }}</option>
        {% endfor %}
      </select></p>
  {% endfor %}
  {% for name in numbers %}
    <p>{{ name }}: <input name="{{ name }}" value="{{ values.get(name, '') }}"></p>
  {% endfor %}
  <button>Predict</button>
</form>

{% if error %}<p style="color: red;">{{ error }}</p>{% endif %}

{% if result %}
  <h2>Prediction: {{ result }}</h2>
  <p>This is a model estimate, not a certain outcome.</p>
{% endif %}
"""

# Dropdown boxes and number boxes
CHOICES = {"Pclass": ["1", "2", "3"], "Sex": ["male", "female"], "Embarked": ["S", "C", "Q"]}
NUMBERS = ["Age", "SibSp", "Parch", "Fare"]


@app.route("/", methods=["GET", "POST"])
def home():
    values, result, error = {}, None, None

    if request.method == "POST":
        values = request.form  # keep what the user typed

        try:
            row = {"Pclass": int(values["Pclass"]),
                   "Sex": values["Sex"],
                   "Embarked": values["Embarked"]}

            for name in NUMBERS:
                number = float(values[name])  # fails for empty or text
                if not math.isfinite(number) or number < 0:
                    raise ValueError
                # These two must be whole numbers
                if name in ("SibSp", "Parch") and not number.is_integer():
                    raise ValueError
                row[name] = number

            # Same column names and order as in training
            data = pd.DataFrame([row], columns=["Pclass", "Sex", "Age", "SibSp",
                                                "Parch", "Fare", "Embarked"])
            answer = model.predict(data)[0]
            result = "Survived" if answer == 1 else "Did not survive"

        except ValueError:
            error = ("Fill every box with a number (0 or more). "
                     "SibSp and Parch must be whole numbers.")

    return render_template_string(PAGE, choices=CHOICES, numbers=NUMBERS,
                                  values=values, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)