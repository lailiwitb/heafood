import random

# Function to calculate BMR
def calculate_bmr(height_cm, weight_kg, age, gender):
    height_m = height_cm / 100  # Convert cm to meters
    if gender == 'male':
        return 662 - (9.53 * age) + (15.91 * weight_kg) + (539.6 * height_m)
    else:
        return 354 - (6.91 * age) + (9.36 * weight_kg) + (726 * height_m)
    
# Function to calculate IMT
def calculate_imt (height_cm, weight_kg):
    height_m = height_cm / 100
    hasil_bmi= weight_kg / (height_m ** 2)
    #membulatkan hasil bmi
    bmi_bulat= round (hasil_bmi,1)
    if bmi_bulat < 18.5:
       kategori= "Kurus/Underweight"
    elif 18.5 <= bmi_bulat <= 24.9:
        kategori= "Normal/Healthy weight"
    elif 25 <= bmi_bulat <= 29.9:
        kategori= "Gemuk/Overweight"
    elif hasil_bmi > 30:
        kategori= "Obesitas"

    return {bmi_bulat} | {kategori}
    
# Function to calculate TDEE
def calculate_tdee(bmr, activity_level):
    activity_factors = {
        'sedentary': 1,
        'moderate': 1.11,
        'active': 1.25,
        'very_active': 1.48
    }
    return bmr * activity_factors.get(activity_level, 1)

# Function to get macronutrient ranges based on season
def get_macronutrient_ranges(season, weight_kg):
    if season == 'maintain':
        return {
            'carbs': (3 * weight_kg, 7 * weight_kg),
            'protein': (1.2 * weight_kg, 2.5 * weight_kg),
            'fat': (0.9 * weight_kg, 1.3 * weight_kg)
        }
    elif season == 'surplus':
        return {
            'carbs': (5 * weight_kg, 12 * weight_kg),
            'protein': (1.4 * weight_kg, 2 * weight_kg),
            'fat': (1 * weight_kg, 1.5 * weight_kg)
        }
    elif season == 'defisit':
        return {
            'carbs': (3 * weight_kg, 4 * weight_kg),
            'protein': (1.5 * weight_kg, 2.3 * weight_kg),
            'fat': (1 * weight_kg, 1.2 * weight_kg)
        }
    else:
        # Default ranges if no season is selected
        return {
            'carbs': (3 * weight_kg, 7 * weight_kg),
            'protein': (1.2 * weight_kg, 2.5 * weight_kg),
            'fat': (0.9 * weight_kg, 1.3 * weight_kg)
        }

# Function to optimize a single meal
def optimize_meal(food_list, calories_bound, macronutrient_ranges, total_calories):
    class Node:
        def __init__(self, level, calories, carbs, protein, fat, selected_items):
            self.level = level
            self.calories = calories
            self.carbs = carbs
            self.protein = protein
            self.fat = fat
            self.selected_items = selected_items

    def is_within_macronutrient_ranges(calories, carbs, protein, fat):
        if calories == 0:
            return False

        # Calculate daily percentages based on total calories
        carb_pct = (carbs * 4 / total_calories) * 100
        protein_pct = (protein * 4 / total_calories) * 100
        fat_pct = (fat * 9 / total_calories) * 100

        # Get target ranges from macronutrient_ranges
        target_carbs = macronutrient_ranges['carbs']
        target_protein = macronutrient_ranges['protein']
        target_fat = macronutrient_ranges['fat']

        # Convert gram targets to percentage ranges
        min_carb_pct = (target_carbs[0] * 4 / total_calories) * 100
        max_carb_pct = (target_carbs[1] * 4 / total_calories) * 100
        min_protein_pct = (target_protein[0] * 4 / total_calories) * 100
        max_protein_pct = (target_protein[1] * 4 / total_calories) * 100
        min_fat_pct = (target_fat[0] * 9 / total_calories) * 100
        max_fat_pct = (target_fat[1] * 9 / total_calories) * 100

        return (min_carb_pct <= carb_pct <= max_carb_pct and
                min_protein_pct <= protein_pct <= max_protein_pct and
                min_fat_pct <= fat_pct <= max_fat_pct)

    n = len(food_list)
    candidates = []

    stack = [Node(-1, 0, 0, 0, 0, [])]

    while stack:
        current_node = stack.pop()

        total_calories_meal = current_node.calories
        total_carbs = current_node.carbs
        total_protein = current_node.protein
        total_fat = current_node.fat

        if is_within_macronutrient_ranges(total_calories_meal, total_carbs, total_protein, total_fat):
            candidates.append(current_node.selected_items)

        if current_node.level < n - 1:
            next_level = current_node.level + 1
            food = food_list[next_level]
            new_calories = current_node.calories + food.calories
            if new_calories <= calories_bound * 1.2:
                stack.append(Node(
                    next_level,
                    new_calories,
                    current_node.carbs + food.carbs,
                    current_node.protein + food.protein,
                    current_node.fat + food.fat,
                    current_node.selected_items + [next_level]
                ))

    if candidates:
        return random.choice(candidates)
    elif food_list:
        return [random.randint(0, len(food_list)-1)]
    return []

# Function to select snacks within calorie range
def select_snacks(snack_list, target_calories):
    selected_snacks = []
    remaining_calories = target_calories
    max_iterations = 4

    while remaining_calories > 0 and max_iterations > 0:
        eligible_snacks = [s for s in snack_list if s.calories <= remaining_calories * 1.2]
        if not eligible_snacks:
            break
        chosen_snack = random.choice(eligible_snacks)
        selected_snacks.append(chosen_snack)
        remaining_calories -= chosen_snack.calories
        max_iterations -= 1

    return selected_snacks

# Function to generate daily meal plan with strict calorie control
def generate_daily_meal_plan(food_list, sayur_list, snack_list, daily_calories, bmi, macronutrient_ranges):
    # nasi = next((f for f in food_list if f.nama_makanan == "Nasi putih"), None)
    nasi = next((f for f in food_list if f.nama_makanan.strip().lower() == "nasi putih"), None)
    if not nasi:
        return "Nasi putih tidak ditemukan dalam daftar makanan."

    # food_wo_nasi = [f for f in food_list if f.nama_makanan != "Nasi putih"]
    food_wo_nasi = [f for f in food_list if f.nama_makanan.strip().lower() != "nasi putih"]
    portion_nasi = 1

    # Calculate meal targets
    sarapan_target = daily_calories * 0.25
    siang_target = daily_calories * 0.35
    malam_target = daily_calories * 0.25
    snack_target = daily_calories * 0.15

    # Initialize variables
    total_calories_consumed = 0
    meal_plans = []
    tolerance = 0.20  # 20% tolerance

    # Generate meals for breakfast, lunch, and dinner
    for meal_name, target in [("Sarapan", sarapan_target),
                             ("Makan Siang", siang_target),
                             ("Makan Malam", malam_target)]:

        # Base calories from rice
        base_cal = nasi.calories * portion_nasi
        base_carb = nasi.carbs * portion_nasi
        base_prot = nasi.protein * portion_nasi
        base_fat = nasi.fat * portion_nasi

        # Optimize main dishes
        best_indices = optimize_meal(food_wo_nasi, (target - base_cal) * 1.2, macronutrient_ranges, daily_calories)
        selected_foods = [food_wo_nasi[j] for j in best_indices]

        # Add random vegetable
        random_sayur = random.choice(sayur_list)
        selected_foods.append(random_sayur)

        # Calculate totals
        total_cal = base_cal + sum(f.calories for f in selected_foods)
        total_carbs = base_carb + sum(f.carbs for f in selected_foods)
        total_protein = base_prot + sum(f.protein for f in selected_foods)
        total_fat = base_fat + sum(f.fat for f in selected_foods)

        # Store meal plan
        meal_plans.append({
            "name": meal_name,
            "items": [nasi] + selected_foods,
            "calories": total_cal,
            "carbs": total_carbs,
            "protein": total_protein,
            "fat": total_fat
        })
        total_calories_consumed += total_cal

    # Select snacks
    remaining_calories = daily_calories - total_calories_consumed
    snack_min = snack_target * (1 - tolerance)
    snack_max = snack_target * (1 + tolerance)

    # Adjust snack calories to fit remaining budget
    if remaining_calories < snack_min:
        # Need to reduce other meals
        reduction_needed = snack_min - remaining_calories
        # Simple approach: reduce largest meal
        largest_meal = max(meal_plans, key=lambda x: x["calories"])
        largest_meal["calories"] -= reduction_needed
        total_calories_consumed -= reduction_needed
        remaining_calories = daily_calories - total_calories_consumed

    selected_snacks = select_snacks(snack_list, min(remaining_calories, snack_max))
    total_snack_cal = sum(s.calories for s in selected_snacks)
    total_calories_consumed += total_snack_cal

    # Verify total calories are within 20% of target
    while abs(total_calories_consumed - daily_calories) > daily_calories * tolerance:
        if total_calories_consumed > daily_calories:
            # Reduce largest meal
            largest_meal = max(meal_plans, key=lambda x: x["calories"])
            reduction = min(largest_meal["calories"] * 0.1,
                          total_calories_consumed - daily_calories)
            largest_meal["calories"] -= reduction
            total_calories_consumed -= reduction
        else:
            # Increase largest meal
            largest_meal = max(meal_plans, key=lambda x: x["calories"])
            addition = min(largest_meal["calories"] * 0.1,
                          daily_calories - total_calories_consumed)
            largest_meal["calories"] += addition
            total_calories_consumed += addition

    # Calculate total macronutrients
    total_carbs = sum(meal['carbs'] for meal in meal_plans) + sum(snack.carbs for snack in selected_snacks)
    total_protein = sum(meal['protein'] for meal in meal_plans) + sum(snack.protein for snack in selected_snacks)
    total_fat = sum(meal['fat'] for meal in meal_plans) + sum(snack.fat for snack in selected_snacks)

    # Format output
   
    result = "\n============================================= \n"
    result += f" Hasil BMI:{bmi}   \n"
    result += "=============================================\n"
    result += f"\nRencana Makan Harian (Target: {daily_calories:.2f} kal | Aktual: {total_calories_consumed:.2f} kal)\n"
    result += f"- Sarapan (25%): {sarapan_target:.2f} kal\n"
    result += f"- Makan Siang (35%): {siang_target:.2f} kal\n"
    result += f"- Makan Malam (25%): {malam_target:.2f} kal\n"
    result += f"- Snack (15%): {snack_target:.2f} kal\n"
    result += "=============================================\n"
    # Add macronutrient targets
    target_carbs = macronutrient_ranges['carbs']
    target_protein = macronutrient_ranges['protein']
    target_fat = macronutrient_ranges['fat']

    result += f"\nTarget Makronutrien Harian (per serving):\n"
    result += f"- Karbohidrat: {target_carbs[0]:.1f}-{target_carbs[1]:.1f}g \n"
    result += f"- Protein: {target_protein[0]:.1f}-{target_protein[1]:.1f}g \n"
    result += f"- Lemak: {target_fat[0]:.1f}-{target_fat[1]:.1f}g \n"

    result += f"\nAktual Makronutrien Harian (per serving):\n"
    result += f"- Karbohidrat: {total_carbs:.1f}g ({(total_carbs*4/total_calories_consumed)*100:.1f}%)\n"
    result += f"- Protein: {total_protein:.1f}g ({(total_protein*4/total_calories_consumed)*100:.1f}%)\n"
    result += f"- Lemak: {total_fat:.1f}g ({(total_fat*9/total_calories_consumed)*100:.1f}%)\n"

    for meal in meal_plans:
        result += f"\n{meal['name']} (Target: {meal['name'] == 'Sarapan' and sarapan_target or meal['name'] == 'Makan Siang' and siang_target or malam_target:.2f} kal | Aktual: {meal['calories']:.2f} kal):\n"
        for item in meal["items"]:
            result += f"- {item.nama_makanan}, Kalori: {item.calories}, Karbo: {item.carbs}g, Protein: {item.protein}g, Lemak: {item.fat}g\n"
        result += f"  Total: {meal['calories']:.2f} kal | Karbo: {meal['carbs']}g ({(meal['carbs']*4/meal['calories'])*100:.2f}%)"
        result += f" | Protein: {meal['protein']}g ({(meal['protein']*4/meal['calories'])*100:.2f}%)"
        result += f" | Lemak: {meal['fat']}g ({(meal['fat']*9/meal['calories'])*100:.2f})%\n"
        result += f" Rekomendasi kantin: {item.kantin}\n"

    result += f"\nSnack (Target: {snack_target:.2f} kal | Aktual: {total_snack_cal:.2f} kal):\n"
    for snack in selected_snacks:
        result += f"- {snack.nama_makanan}, Kalori: {snack.calories}, Karbo: {snack.carbs}g, Protein: {snack.protein}g, Lemak: {snack.fat}g\n"

    result += f"\nTotal Kalori: {total_calories_consumed:.2f} (Target: {daily_calories:.2f}) | Selisih: {(total_calories_consumed - daily_calories):.2f} kal ({((total_calories_consumed - daily_calories)/daily_calories)*100:.2f}%)"

    return result

# Food class definition
class Food:
    def __init__(self, calories, carbs, protein, fat, nama_makanan,kantin):
        self.calories = calories
        self.carbs = carbs
        self.protein = protein
        self.fat = fat
        self.nama_makanan = nama_makanan
        self.kantin= kantin

# Food data (same as before)
# Food data
food_list = [
    Food(360, 79.6, 6, 0.6, "Nasi putih","CC Barat/kantin Delaraos/Labtek 5"),# per 200 gram
    Food(410, 74.8, 19.4, 3.5, "Gurame Asam Manis Seadanya","Delaraos"),
    Food(418, 74, 9.6, 11.2, "Gurame saos mangga", "Delaraos"),
    Food(433, 50.1, 31.2, 17.5, "Pindang Serani Ikan Patin", "CC Barat"),
    Food(452, 19.3, 27, 29.7, "Hot Tuna Puffs Super Simple","Delaraos"),
    Food(459, 81.3, 20.2, 11.4, "Tenggiri Rica Rica", "Delaraos"),
    Food(484, 81.1, 24.4, 12.4, "Tuna Tahu Bumbu Merah 🐟", "Delapan Padi"),
    Food(539, 99.2, 21.7, 12.2, "Sup Gurame Honje","Delaraos"),
    Food(553, 90.2, 20.4, 15.2, "Pempek Adaan Tenggiri","Kantin Barrack"),
    Food(563, 83, 24.2, 21, "Ikan Tongkol Kemangi Kuah Santan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(331, 60, 7.9, 7.4, "Sate Taichan Ayam Bakar","CC Barat/kantin Delaraos/Labtek 5"),
    Food(330, 17.9, 17.4, 21.8, "Bakso ayam (tanpa tepung) diet keto/debm","CC Barat/kantin Delaraos/Labtek 5"),
    Food(330, 17.9, 17.4, 21.8, "Nugget Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(330, 57.5, 12.9, 7.5, "Ayam rica2 super hotttt.","CC Barat/kantin Delaraos/Labtek 5"),
    Food(328, 47.7, 7.8, 13.5, "Ayam goreng bawang daun jeruk","CC Barat/kantin Delaraos/Labtek 5"),
    Food(326, 34.8, 7.7, 18.8, "Ayam ukep bumbu sederhana","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 37, 9.6, 16.1, "Ayam Geprek ala Mama os","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 37, 9.6, 16.1, "Bakso ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 37, 9.6, 16.1, "Ayam geprek sambel bawang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 37, 9.6, 16.1, "Ayam geprek crispy sambel trasi bali","CC Barat/kantin Delaraos/Labtek 5"),
    Food(322, 55.3, 8.3, 8.2, "Ayam Kecap Manis Cabai","CC Barat/kantin Delaraos/Labtek 5"),
    Food(322, 55.3, 8.3, 8.2, "Semur ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(320, 54.8, 9.4, 8.3, "Opor ayam ala anak kost an","CC Barat/kantin Delaraos/Labtek 5"),
    Food(320, 55.7, 9.9, 7.9, "Tumis Ayam Bumbu Kuning","CC Barat/kantin Delaraos/Labtek 5"),
    Food(319, 46.9, 12.7, 10.4, "Ayam masak kicap ala malay","CC Barat/kantin Delaraos/Labtek 5"),
    Food(319, 21.4, 16.2, 20.9, "Saus sambal Ayam fillet","CC Barat/kantin Delaraos/Labtek 5"),
    Food(318, 39.6, 23.6, 8.1, "Bakso ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(317, 57.6, 6.5, 6.9, "Ayam goreng lepas tulang lembut","CC Barat/kantin Delaraos/Labtek 5"),
    Food(317, 56.8, 9.8, 7.8, "Baked chicken with herbs","CC Barat/kantin Delaraos/Labtek 5"),
    Food(315, 55.4, 12.2, 7.9, "Sop Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(473, 45, 6, 30, "Ayam Woku Manado","CC Barat/kantin Delaraos/Labtek 5"),
    Food(403, 37, 4, 27, "Ayam Goreng Tulang Lunak","CC Barat/kantin Delaraos/Labtek 5"),
    Food(263, 23, 5, 17, "Ayam Cabai Kawin","CC Barat/kantin Delaraos/Labtek 5"),
    Food(345, 3, 1, 37, "Minyak Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(347, 30, 12, 20, "Ayam Saus Hintalu Jaruk","CC Barat/kantin Delaraos/Labtek 5"),
    Food(317, 33, 8, 17, "Steak Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(433, 20, 58, 13, "Mie Ayam Homemade","CC Barat/kantin Delaraos/Labtek 5"),
    Food(350, 30, 20, 17, "Semur Ayam Kentang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 20, 8, 13, "Tulang Ayam Pedas Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(247, 23, 8, 13, "Sop Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(277, 27, 5, 17, "Ayam Suwir","CC Barat/kantin Delaraos/Labtek 5"),
    Food(380, 37, 13, 20, "Nugget Ayam Home Made","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 27, 7, 17, "Ayam Suwir Bali","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 23, 5, 13, "Pindang Ayam Jadul","CC Barat/kantin Delaraos/Labtek 5"),
    Food(367, 30, 17, 20, "Tongseng Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 27, 8, 17, "Ayam Kecap Pedas Jeruk Limao","CC Barat/kantin Delaraos/Labtek 5"),
    Food(333, 30, 8, 20, "Ayam Kecap Rumahan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(240, 23, 7, 13, "Sop Ayam Garang Asam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(397, 33, 13, 23, "Ayam Goreng Krutuk","CC Barat/kantin Delaraos/Labtek 5"),
    Food(340, 30, 10, 20, "Ayam Panggang Saos Kecap","CC Barat/kantin Delaraos/Labtek 5"),
    Food(307, 27, 5, 20, "Ayam Goreng Bumbu Kuning","CC Barat/kantin Delaraos/Labtek 5"),
    Food(453, 37, 17, 27, "Sweet Buffalo Chicken","CC Barat/kantin Delaraos/Labtek 5"),
    Food(333, 30, 8, 20, "Ayam Garang Asem","CC Barat/kantin Delaraos/Labtek 5"),
    Food(397, 33, 13, 23, "Ayam Geprek","CC Barat/kantin Delaraos/Labtek 5"),
    Food(353, 30, 13, 20, "Ayam Goreng Tepung Simple","CC Barat/kantin Delaraos/Labtek 5"),
    Food(197, 20, 7, 10, "Sop Balungan Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(307, 27, 5, 20, "Ayam Goreng Lepas Tulang Lembut","CC Barat/kantin Delaraos/Labtek 5"),
    Food(270, 23, 7, 17, "Sayap Goreng Bumbu Ngo Hiang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(333, 30, 8, 20, "Semur Ayam Kampung","CC Barat/kantin Delaraos/Labtek 5"),
    Food(310, 27, 13, 17, "Soto Ayam Surabaya","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 27, 7, 17, "Ayam Suwir Ala Bali","CC Barat/kantin Delaraos/Labtek 5"),
    Food(397, 20, 42, 17, "Risoles Rogut Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(340, 30, 10, 20, "Ayam Goreng Bakar Kecap","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 27, 8, 17, "Ayam Kecap Cabe Ijo","CC Barat/kantin Delaraos/Labtek 5"),
    Food(270, 23, 7, 17, "Ayam Masak Kluwek","CC Barat/kantin Delaraos/Labtek 5"),
    Food(363, 33, 5, 23, "Ayam Goreng Telur","CC Barat/kantin Delaraos/Labtek 5"),
    Food(313, 27, 7, 20, "Ayam Rica-Rica Super Pedes","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 27, 7, 17, "Ayam Goreng","CC Barat/kantin Delaraos/Labtek 5"),
    Food(350, 30, 20, 17, "Ayam Cabe Ijo","CC Barat/kantin Delaraos/Labtek 5"),
    Food(307, 27, 5, 20, "Ayam Fillet Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(277, 23, 8, 17, "Ayam Ukep Bumbu Sederhana","CC Barat/kantin Delaraos/Labtek 5"),
    Food(383, 30, 13, 23, "Tongseng Ati Ampela Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(320, 27, 8, 20, "Ayam Penyet Ala Sy","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 23, 5, 13, "Balado Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(203, 20, 8, 10, "Tim Ayam Bawang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(333, 30, 8, 20, "Sup Kembang Tahu + Bakso Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(277, 23, 8, 17, "Ayam Bumbu Kuning","CC Barat/kantin Delaraos/Labtek 5"),
    Food(413, 27, 17, 27, "Semur Ati Ayam, Telur Puyuh","CC Barat/kantin Delaraos/Labtek 5"),
    Food(240, 20, 3, 17, "Soto Ayam Kampung","CC Barat/kantin Delaraos/Labtek 5"),
    Food(247, 27, 5, 13, "Ayam Santan Ngamuk","CC Barat/kantin Delaraos/Labtek 5"),
    Food(280, 23, 17, 13, "Ikan Kembung Bakar Teflon","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 17, 42, 10, "Gurame Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(270, 23, 7, 17, "Asam Padeh Ikan Tuna","CC Barat/kantin Delaraos/Labtek 5"),
    Food(247, 27, 5, 13, "Lele Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(407, 33, 23, 20, "Pempek Kulit Ikan Tenggiri","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 27, 8, 17, "Tumis Tongkol Petai","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 30, 13, 17, "Ikan Patin Pedas Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(223, 23, 3, 13, "Ikan Patin","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 23, 5, 13, "Gurame Crispy Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(257, 20, 7, 17, "Balado Tongkol & Tahu","CC Barat/kantin Delaraos/Labtek 5"),
    Food(240, 20, 3, 17, "Ikan Nila Saos Pedas Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(263, 23, 5, 17, "Bandeng Presto","CC Barat/kantin Delaraos/Labtek 5"),
    Food(227, 20, 7, 13, "Mujair Bumbu Pepes","CC Barat/kantin Delaraos/Labtek 5"),
    Food(240, 20, 3, 17, "Ikan Cucut Sambal Pedas Pete","CC Barat/kantin Delaraos/Labtek 5"),
    Food(320, 30, 5, 20, "Dadar Telor Ikan Tongkol","CC Barat/kantin Delaraos/Labtek 5"),
    Food(347, 20, 37, 13, "Lele Goreng Krenyes No Amis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(350, 27, 8, 23, "Pindang Patin","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 30, 5, 17, "Pepes Aceh Ikan Tongkol","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 27, 7, 17, "Ikan Dencis Bumbu Kuning Cabe Rawit","CC Barat/kantin Delaraos/Labtek 5"),
    Food(353, 30, 13, 20, "Bandeng Keropok","CC Barat/kantin Delaraos/Labtek 5"),
    Food(433, 20, 58, 13, "Steak Tenggiri Perdana","CC Barat/kantin Delaraos/Labtek 5"),
    Food(250, 20, 5, 17, "Otak-Otak Ikan Tenggiri","CC Barat/kantin Delaraos/Labtek 5"),
    Food(203, 23, 5, 10, "Gulai Ikan Mas Kacang Panjang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(293, 27, 17, 13, "Pindang Serani Ikan Patin","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 30, 5, 17, "Ikan Tongkol Bumbu Kuning Sunda","CC Barat/kantin Delaraos/Labtek 5"),
    Food(220, 20, 5, 13, "Gurame Saos Mangga","CC Barat/kantin Delaraos/Labtek 5"),
    Food(293, 33, 3, 17, "Spageti Tuna Pedas","CC Barat/kantin Delaraos/Labtek 5"),
    Food(293, 23, 5, 20, "Ikan Kembung Goreng Saus Kecap","CC Barat/kantin Delaraos/Labtek 5"),
    Food(463, 20, 58, 17, "Sup Ikan Mujaer","CC Barat/kantin Delaraos/Labtek 5"),
    Food(353, 30, 13, 20, "Tuna Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(277, 27, 5, 17, "Pepes Kakap Fillet","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 30, 5, 17, "Sarden Homemade Simple","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 23, 3, 20, "Tim Ikan Kerapu","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 30, 5, 17, "Lele Sambel Kemangi Terasi","CC Barat/kantin Delaraos/Labtek 5"),
    Food(263, 23, 5, 17, "Spageti Saus Sarden Balado Keju","CC Barat/kantin Delaraos/Labtek 5"),
    Food(257, 20, 7, 17, "Gurame Asam Manis Seadanya","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 23, 5, 13, "Ikan Tenggiri Pesmol Segar","CC Barat/kantin Delaraos/Labtek 5"),
    Food(240, 20, 3, 17, "Ikan Pesmol Nila","CC Barat/kantin Delaraos/Labtek 5"),
    Food(297, 23, 13, 17, "Ikan Tongkol Kemangi Kuah Santan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(393, 30, 8, 27, "Lele Goreng Gurih","CC Barat/kantin Delaraos/Labtek 5"),
    Food(397, 20, 42, 17, "Nila Pedas Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(340, 30, 10, 20, "Pindang Tongkol Bumbu Tomat","CC Barat/kantin Delaraos/Labtek 5"),
    Food(290, 27, 8, 17, "Ikan Mas Bakar Terasi","GKU Barat"),
    Food(270, 23, 7, 17, "Tuna Tahu Bumbu Merah","GKU Barat"),
    Food(363, 33, 5, 23, "Sup Gurame Honje","etitu"),
    Food(313, 27, 7, 20, "Ikan Tongkol Bumbu Kuning","Labtek 5"),
    Food(283, 27, 7, 17, "Sarden ABC Masak Kemangi","Kantin Barrack"),
    Food(350, 30, 20, 17, "Tongkol Sarden Pete","kantin barrack"),
    Food(307, 27, 5, 20, "Mujaer Bumbu Kuning Kemangi","belum ada"),
    Food(277, 23, 8, 17, "Sop Ikan Nila Kemangi","belum ada"),
    Food(383, 30, 13, 23, "Pampis Tongkol","CC Barat/kantin Delaraos/Labtek 5"),
    Food(320, 27, 8, 20, "Bandeng Suwir Sambel Korek","CC Barat/kantin Delaraos/Labtek 5"),
    Food(233, 23, 5, 13, "Semur Ati Ayam Telur Puyuh","CC Barat/kantin Delaraos/Labtek 5"),
    Food(203, 20, 8, 10, "Soto Ayam Kampung","belum ada"),
    Food(333, 30, 8, 20, "Ayam Santan Ngamuk","belum ada"),
    Food(277, 23, 8, 17, "Risoles Rogut Ayam","CC Barat/KKP ITB/Labtek 5"),
    Food(377, 32, 10, 23, "Ayam Goreng Bakar Kecap","CC Barat/kantin Delaraos/Labtek 5"),
    Food(399, 30, 25, 20, "Ayam Kecap Cabe Ijo","CC Barat/kantin Delaraos/Labtek 5"),
    Food(392, 32, 10, 25, "Ayam Masak Kluwek","belum ada"),
    Food(402, 35, 17, 22, "Ayam Goreng Telur","belum ada"),
    Food(305, 28, 7, 18, "Ayam Rica-Rica Super Pedes","CC Barat/kantin Delaraos/Labtek 5"),
    Food(283, 27, 7, 17, "Ayam Goreng","CC Barat/kantin Delaraos/Labtek 5"),
    Food(275, 28, 7, 15, "Ayam Cabe Ijo","CC Barat/kantin Delaraos/Labtek 5"),
    Food(298, 25, 8, 18, "Ayam Fillet Asam Manis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(253, 27, 7, 13, "Ayam Ukep Bumbu Sederhana","CC Barat/kantin Delaraos/Labtek 5"),
    Food(232, 23, 8, 12, "Tongseng Ati Ampela Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 30, 13, 17, "Ayam Penyet Ala Sy","belum ada"),
    Food(282, 32, 5, 15, "Balado Ayam","CC Barat/kantin Delaraos/Labtek 5"),
    Food(353, 33, 10, 20, "Tim Ayam Bawang","belum ada"),
    Food(343, 27, 7, 23, "Sup Kembang Tahu + Bakso Ayam","belum ada"),
    Food(178, 13, 5, 12, "Ayam Bumbu Kuning","labtek 5"),
    Food(367, 17, 30, 20, "Semur Ati Ayam Telur Puyuh","belum ada"),
    Food(270, 20, 10, 17, "Soto Ayam Kampung","belum ada"),
    Food(297, 13, 23, 17, "Ayam Santan Ngamuk","belum ada"),
    Food(332, 15, 27, 18, "Ayam Betutu","belum ada"),
    Food(247, 12, 20, 13, "Ayam Pop","labtek 5"),
    Food(562, 45, 17, 35, "Ayam Taliwang","belum ada"),
    Food(532, 48, 13, 32, "Ayam Bakar Kalasan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(472, 42, 20, 25, "Ayam Cincane","belum ada"),
    Food(402, 38, 13, 22, "Ikan Bumbu Bali","belum ada"),
    Food(435, 35, 10, 28, "Ikan Kuah Kuning","belum ada"),
    Food(293, 17, 27, 13, "Ikan Woku","belum ada"),
    Food(183, 10, 13, 10, "Ikan Asam Pedas","CC Barat/kantin dalaraos/Labtek 5"),
    Food(185, 8, 12, 12, "Ikan Sambal Dabu-dabu","CC Barat/kantin Delaraos/Labtek 5"),
    Food(217, 15, 17, 10, "Udang Saus Padang","belum ada"),
    Food(323, 13, 30, 17, "Cumi Hitam","belum ada"),
    Food(523, 20, 58, 23, "Kepiting Saus Tiram","belum ada"),
    Food(480, 23, 52, 20, "Kerang Hijau Kuah Santan","belum ada"),
    Food(403, 17, 47, 17, "Tumis Kangkung Belacan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(567, 27, 55, 27, "Tempe Mendoan","CC Barat/kantin Delaraos/Labtek 5"),
    Food(463, 23, 40, 23, "Tahu Telur","CC Barat/kantin Delaraos/Labtek 5"),
    Food(413, 30, 13, 27, "Sayur Lodeh","CC Barat/kantin Delaraos/Labtek 5"),
    Food(380, 33, 17, 20, "Gado-gado","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 23, 20, 17, "Karedok","delaraos"),
    Food(350, 20, 30, 17, "Rendang","CC Barat/kantin Delaraos/Labtek 5"),
    Food(478, 38, 10, 32, "Gulai Kambing","belum ada"),
    Food(472, 42, 20, 25, "Semur Daging","CC Barat/kantin Delaraos/Labtek 5"),
    Food(402, 38, 13, 22, "Rawon","belum ada"),
    Food(435, 35, 10, 28, "Sop Buntut","belum ada"),
    Food(293, 17, 27, 13, "Capcay","CC Barat/kantin Delaraos/Labtek 5"),
    Food(183, 10, 13, 10, "Tumis Buncis","CC Barat/kantin Delaraos/Labtek 5"),
    Food(185, 8, 12, 12, "Cah Kangkung","CC Barat/kantin Delaraos/Labtek 5"),
    Food(217, 15, 17, 10, "Pepes Jamur","CC Barat/kantin Delaraos/Labtek 5"),
    Food(323, 13, 30, 17, "Perkedel Jagung","CC Barat/kantin Delaraos/Labtek 5"),
    Food(523, 20, 58, 23, "Mie Goreng","CC Barat/kantin Delaraos/Labtek 5"),
    Food(480, 23, 52, 20, "Kwetiau Siram","CC Barat/kantin Delaraos/Labtek 5"),
    Food(403, 17, 47, 17, "Bihun Goreng","CC Barat/kantin Delaraos/Labtek 5"),
    Food(567, 27, 55, 27, "Mie Aceh","belum ada"),
    Food(463, 23, 40, 23, "Laksa","belum ada"),
    Food(413, 30, 13, 27, "Soto Betawi","belum ada"),
    Food(380, 33, 17, 20, "Bakso Malang","etitu"),
    Food(323, 23, 20, 17, "Sup Kimlo","CC Barat/kantin Delaraos/Labtek 5"),
    Food(350, 20, 30, 17, "Tahu Tek","etitu"),
    Food(478, 38, 10, 32, "Sup Konro","CC Barat/kantin Delaraos/Labtek 5")

]

sayur_list = [
    Food(27, 0.9, 1.4, 2.1, "Sayur Asem", "kanton dalaraos/CC Barat "),
    Food(78, 4.1, 2.2, 8.5, "Sayur Lodeh","kantin dalaros/CC Barat"),
    Food(94.5, 8.9, 3.5, 6.5, "Sayur Cap Cai","kantin Delaraos/CC Barat/Labtek 5"),
    Food(55, 1.8, 0.15, 11.5, "Sayur Sop", "CC Barat/kantin dalaraon/labtek 5"),
    Food(24, 1.4, 0.2, 4.5, "Sayur Bayam Bening","CC Barat/kantin Delaraos/Labtek 5"),
    Food(96, 2.5, 5, 10.7, "Urap Sayur","CC Barat/kantin Delaraos/Labtek 5"),
    Food(406, 14.5, 31, 16, "Gado-Gado","CC Barat/kantin Delaraos/Labtek 5"),
    Food(48, 1.25, 3.5, 3, "Tumis Kangkung","CC Barat/kantin Delaraos/Labtek 5"),
    Food(280, 21, 20, 4, "Pecel Lele","CC Barat/kantin Delaraos/Labtek 5"),
    Food(122, 5.7, 7, 6, "Tumis Tahu Tempe Kecap","CC Barat/kantin Delaraos/Labtek 5")
]

snack_list = [
    Food(85, 7.7, 0.9, 6.5, "Alpukat",""),
    Food(57, 12.8, 0.5, 0.4, "Apel malang",""),
    Food(58, 14.9, 0.3, 0.4, "Apel",""),
    Food(36, 8.8, 0.4, 0.4, "Belimbing",""),
    Food(71, 9.1, 1.7, 3.1, "Buah Naga Merah",""),
    Food(56, 10.9, 0.8, 1, "Buah Naga Putih",""),
    Food(63, 16.1, 1, 0.2, "Duku",""),
    Food(46, 11.8, 0.6, 0.2, "Jambu air",""),
    Food(49, 12.2, 0.9, 0.3, "Jambu biji",""),
    Food(48, 12.4, 0.6, 0.2, "Jeruk bali",""),
    Food(45, 11.2, 0.9, 0.2, "Jeruk manis",""),
    Food(68, 14, 1, 0.9, "Kelapa muda, daging",""),
    Food(34, 6.2, 0.5, 0.8, "Lemon",""),
    Food(52, 12.3, 0.7, 0, "Mangga",""),
    Food(63, 15.6, 0.6, 0.6, "Manggis",""),
    Food(144, 29.8, 3.5, 1.2, "Markisa",""),
    Food(37, 7.8, 0.6, 0.4, "Melon",""),
    Food(40, 9.9, 0.6, 0.3, "Nanas",""),
    Food(106, 27.6, 1.2, 0.3, "Nangka masak pohon",""),
    Food(46, 12.2, 0.5, 12, "Pepaya",""),
    Food(108, 24.3, 1, 0.8, "Pisang ambon",""),
    Food(69, 18.1, 0.9, 0.1, "Rambutan",""),
    Food(77, 20.9, 0.4, 0, "Salak",""),
    Food(28, 6.9, 0.5, 0.2, "Semangka",""),
    Food(90, 15, 2, 3.5, "Fitbar Choco Delight",""),
    Food(90, 15, 2, 3.5, "Fitbar Tiramisu Delight",""),
    Food(90, 15, 2, 3.5, "Fitbar Cheese Delight",""),
    Food(90, 15, 2, 3.5, "Fitbar Fruits Delight",""),
    Food(90, 15, 2, 3.5, "Fitbar Nut Delight",""),#per sajian 22 gram
    Food(90, 11, 7, 2, "L-Men Protein Bar",""),#per sajian 22 gram
    Food(150, 12, 5, 9, "Soyjoy Almond & Chocolate",""),#per sajian 30 gram
    Food(150, 19, 4, 5, "Soyjoy Fruit Soy Bar Strawberry",""),#per sajian 30 gram
    Food(150, 8, 6, 10, "Soyjoy Danish Cheese",""),#per sajian 28 gram
    Food(150, 10, 6, 11, "Soyjoy Mochachoco Cashew",""),#per sajian 30 gram
    Food(140, 15, 5, 7, "Soyjoy Raisin Almond",""),#per sajian 30 gram
    Food(150, 13, 6, 8, "Soyjoy Tropical Cranberries",""),#per sajian 30 gram
    Food(150, 12, 5, 9, "Soyjoy Kurma Nastar",""),#per sajian 30 gram
    Food(150, 9, 6, 11, "Soyjoy Lekker & Nuts",""),#per sajian 28 gram
    Food(150, 11, 7, 9, "Soyjoy Open Sesame",""),#per sajian 30 gram
    Food(140, 16, 4, 6, "Soyjoy Fruit Soy Banana",""),#per sajian 30 gram
    Food(150, 15, 3, 3.5, "Soyjoy Tiramisu Delight",""),#per sajian 22 gram
    Food(140, 13, 7, 7, "Soyjoy Fruit Soy Bar Apple",""),#per sajian 30 gram
    Food(140, 15, 5, 7, "Soyjoy Hawthorn Berry",""),#per sajian 30 gram
    Food(150, 9, 7, 9, "Soyjoy Peanut",""),#per sajian 30 gram
    Food(150, 17, 5, 5, "Soyjoy Fruit Soy Bar Mango Coconut",""),#per sajian 30 gram
    Food(120, 10, 6, 6, "Soyjoy Crispy Vanilla",""),#per sajian 25 gram
    Food(130, 9, 6, 8, "Soyjoy Crispy White Macadamia",""),#per sajian 25 gram
    Food(76, 6.14, 7.96, 4.18, "Edamame",""),# per 1 mangkok salad
    Food(164, 5.6, 6.03, 14.36, "Kacang Almond",""),#1 ons
    Food(139.25, 6.9925,5.1525, 11.11, "Kacang Pistachio",""), #100 gram atau 1/2 mangkok salad
    Food(110, 7.78, 8.18, 5.9, "Kacang Kedelai Rebus",""), # per segenggam tangan 28 gram
    Food(119.8, 14.7, 3.175, 5.8, "Kacang Bogor Goreng",""),# per segenggam tangan 28 gram
    Food(40.25, 6.775, 1.925, 0.7, "Kacang Bogor Rebus",""),#per segenggam tangan 28 gram
    Food(157.25, 4.95, 5.1, 14.075, "Kacang Mede Goreng",""),#per segenggam tangan 28 gram
    Food(141.0, 6.375, 6.375, 11.1, "Kacang Tanah Rebus",""),#per segenggam tangan 28 gram
    Food(55.0, 2.0, 2.65, 3.5, "Kacang Tanah goreng",""),#per segenggam tangan 28 gram
    Food(58.8, 15.9, 0.06, 0.0, "Madu",""),
    Food(230, 62.3, 2, 0.3, "Kurma",""), #per 10 biji kurma
    Food(129, 34.05, 1.32, 0.2, "Kismis",""),#per 1/4 mangkok salad
    Food(61, 4.3, 3.2, 2.5, "Susu Sapi Segar",""),# per 100 ml
    Food(359, 52, 35.6, 1, "Susu Skim Bubuk ",""),# per 100 ml
    Food(36, 5.1, 3.5, 0.1, "Susu Skim Segar",""),# per 100 ml
    Food(41, 5, 3.5, 2.5, "Susu Kedelai",""),# per 100 ml
    Food(35, 9, 0, 0, "Pocari Sweat Less Sugar",""),#per kemasan250 ml
    Food(60, 15, 0, 0, "Pocari Sweat",""),# per kemasan 250 ml
    Food(60, 15, 0, 0, "Hydro Coco Original",""),#per kemasan 250 ml
    Food(65, 16.3, 1, 0.3, "Sirsak","")
]

# Main program
if __name__ == "__main__":
    # Input user
    height_cm = float(input("Masukkan tinggi badan (cm): "))
    weight_kg = float(input("Masukkan berat badan (kg): "))
    age = int(input("Masukkan usia (tahun): "))
    gender = input("Masukkan jenis kelamin (male/female): ").strip().lower()

    print("Pilih tingkat aktivitas:")
    print("1. Sedentary\n2. Moderate\n3. Active\n4. Very Active")
    activity_map = {
        '1': 'sedentary',
        '2': 'moderate',
        '3': 'active',
        '4': 'very_active'
    }
    activity_choice = input("Masukkan pilihan aktivitas (1-4): ")
    activity_level = activity_map.get(activity_choice, 'sedentary')

    print("\nPilih musim:")
    print("1. Pre-season")
    print("2. On-Season")
    print("3. Off-Season")
    season_map = {
        '1': 'pre-season',
        '2': 'on-season',
        '3': 'off-season'
    }
    season_choice = input("Masukkan pilihan musim (1-3): ")
    season = season_map.get(season_choice, 'pre-season')

    # Hitung kalori harian
    bmr = calculate_bmr(height_cm, weight_kg, age, gender)
    daily_calories = calculate_tdee(bmr, activity_level)

    # Hitung IMT pengguna
    bmi=calculate_imt (height_cm,weight_kg)
                       

    # Get macronutrient ranges based on season
    macronutrient_ranges = get_macronutrient_ranges(season, weight_kg)

    print(f"\nTotal Kalori Harian (TDEE): {daily_calories:.2f} kalori")
    print(f"\nTarget Makronutrien Harian (per menu):")
    print(f"- Karbohidrat: {macronutrient_ranges['carbs'][0]:.1f}-{macronutrient_ranges['carbs'][1]:.1f}g")
    print(f"- Protein: {macronutrient_ranges['protein'][0]:.1f}-{macronutrient_ranges['protein'][1]:.1f}g")
    print(f"- Lemak: {macronutrient_ranges['fat'][0]:.1f}-{macronutrient_ranges['fat'][1]:.1f}g")

    # Generate rencana makan
    plan = generate_daily_meal_plan(food_list, sayur_list, snack_list,  daily_calories, bmi,  macronutrient_ranges)
    print(plan)
