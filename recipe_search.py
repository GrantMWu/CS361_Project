import requests
import json
from config import API_KEY

BASE_URL = "https://api.spoonacular.com"
CHECK_INTERVAL_SEC = 1

def get_recipes(ingredients):
    endpoint = f"{BASE_URL}/recipes/complexSearch"
    params = {
        "includeIngredients": ingredients,
        "apiKey": API_KEY
    }
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        data = response.json()
        return json.loads(response.text)
    else:
        print(f"Error: {response.status_code}")
        return None



def get_recipe_info(id):
    endpoint = f"{BASE_URL}/recipes/{id}/information"
    params = {
        "includeNutrition": "true",
        "apiKey": API_KEY
    }

    response = requests.get(endpoint, params=params)
    data = response.json()

    print(data)

    return data

def get_random_recipes(number=10):
       endpoint = f"{BASE_URL}/recipes/random"
       params = {
           "number": number,
           "apiKey": API_KEY
       }
       response = requests.get(endpoint, params=params)
       return response.json()
