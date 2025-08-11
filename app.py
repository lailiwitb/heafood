from flask import Flask, render_template, request
from food_data import (
    Food, food_list, sayur_list, snack_list,
    calculate_bmr, calculate_tdee, get_macronutrient_ranges,calculate_imt,
    generate_daily_meal_plan
)

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        age = int(request.form["age"])
        gender = request.form["gender"]
        activity = request.form["activity"]
        season = request.form["season"]

        bmr = calculate_bmr(height, weight, age, gender)
        tdee = calculate_tdee(bmr, activity)
        bmi = calculate_imt (height, weight)
        macros = get_macronutrient_ranges(season, weight)

        result = generate_daily_meal_plan(food_list, sayur_list, snack_list, tdee, bmi, macros)

        return render_template("result.html", result=result)

    return render_template("index.html")

# ✅ Ini bagian penting agar bisa langsung `python app.py`
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

