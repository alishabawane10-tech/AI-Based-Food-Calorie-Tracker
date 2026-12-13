import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")
    return genai.Client(api_key=api_key)


def analyze_nutrients_with_gemini(image=None, text_desc: str = "", cnn_hint: str = ""):
    client = get_gemini_client()
    system_prompt = """
    You are an expert clinical nutritionist using IFCT (Indian Food Composition Tables) and USDA FoodData Central.
    Analyze the provided meal image and/or text description and return ONLY a valid JSON object with this exact schema:
    {
        "food_name": "Identified Dish Name",
        "serving_desc": "Estimated portion (e.g., 1 plate / 200g)",
        "calories": 350,
        "protein_g": 12.0,
        "carbs_g": 45.0,
        "fat_g": 11.0,
        "calcium_mg": 65.0,
        "vitamins": "Key vitamins present (e.g., Vitamin A, B1, B12, C)",
        "extra_water_ml": 250,
        "nutrition_notes": "2-sentence breakdown of macronutrients, calcium, and vitamins."
    }
    """
    contents = []
    if image is not None:
        contents.append(image)
    if cnn_hint:
        contents.append(f"CNN Classifier initial suggestion: {cnn_hint}")
    if text_desc.strip():
        contents.append(f"User description: {text_desc.strip()}")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2,
            response_mime_type="application/json"
        )
    )
    return json.loads(response.text)


def get_two_healthy_swaps(food_name: str, daily_target: int):
    client = get_gemini_client()
    system_prompt = f"""
    Suggest exactly TWO healthier same-category food alternatives for '{food_name}' suited for an Indian diet (User Daily Calorie Target: {daily_target} kcal).
    Prioritize lower calories, lower saturated fat, higher protein/fiber, and better micronutrients.
    Return ONLY a valid JSON object with this exact schema:
    {{
        "original_calories": 480,
        "swap_1": {{
            "dish_name": "Healthier Alternative 1",
            "calories": 220,
            "protein_g": 11.0,
            "carbs_g": 32.0,
            "fat_g": 3.5,
            "calcium_mg": 45.0,
            "vitamins": "Vitamin B1, B2, C",
            "benefit": "1-sentence explanation why this swap is healthier."
        }},
        "swap_2": {{
            "dish_name": "Healthier Alternative 2",
            "calories": 290,
            "protein_g": 16.0,
            "carbs_g": 38.0,
            "fat_g": 5.5,
            "calcium_mg": 60.0,
            "vitamins": "Vitamin A, B6, E",
            "benefit": "1-sentence explanation why this swap is healthier."
        }}
    }}
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[f"Provide 2 healthier alternatives for: {food_name}"],
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.3,
            response_mime_type="application/json"
        )
    )
    return json.loads(response.text)