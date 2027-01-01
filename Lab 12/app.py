# Flask web app that predicts Sales from advertising budgets
import math

import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

# Load the saved model once, when the app starts
model = joblib.load("model.pkl")

# Input names, in the same order used during training
FEATURES = ["TV", "Radio", "Newspaper"]

# The web page
PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Sales Prediction</title>
</head>
<body>
    <h1>Sales Prediction</h1>

    <form method="post">
        {% for name in features %}
            <p>
                <label>{{ name }}:</label>
                <input type="text" name="{{ name }}" value="{{ values.get(name, '') }}">
            </p>
        {% endfor %}
        <button type="submit">Predict</button>
    </form>

    {% if error %}
        <p style="color: red;">{{ error }}</p>
    {% endif %}

    {% if prediction is not none %}
        <h2>Predicted Sales: {{ prediction }}</h2>
        <p>This is a model estimate, not an exact value.</p>
    {% endif %}
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    values = {}
    prediction = None
    error = None

    if request.method == "POST":
        # Keep what the user typed
        values = request.form

        try:
            numbers = []
            for name in FEATURES:
                number = float(values.get(name, ""))  # fails for empty or text
                # Reject NaN, infinity and negative numbers
                if not math.isfinite(number) or number < 0:
                    raise ValueError
                numbers.append(number)

            # Give the model a DataFrame with the same column names
            data = pd.DataFrame([numbers], columns=FEATURES)
            prediction = round(float(model.predict(data)[0]), 2)

        except ValueError:
            error = "Please enter a number (0 or more) in every field."

    return render_template_string(
        PAGE,
        features=FEATURES,
        values=values,
        prediction=prediction,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)