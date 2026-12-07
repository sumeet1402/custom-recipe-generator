
import os
import json
import requests
import random
from google.genai import errors
from database import (
    create_table,
    save_recipe,
    get_saved_recipes,
    get_saved_recipe,
    delete_recipe,
    save_to_history,
    get_recipe_history,
    clear_recipe_history,
    get_history_recipe
)

from flask import Flask, render_template, request, jsonify
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.jinja_env.filters["from_json"] = json.loads
create_table()

# Initialize Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


@app.route("/")
def home():
    return render_template("index.html")




@app.route("/generate-recipe", methods=["POST"])
def generate_recipe():

    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request data."}), 400
        
        ingredients = data.get("ingredients", "")
        diet = data.get("diet", "any")
        servings = data.get("servings", 2)
        
        # Validate ingredients
        if not isinstance(ingredients, str) or not ingredients.strip():
            return jsonify({"error": "Please enter ingredients."}), 400
        ingredients = ingredients.strip()
        
        # Validate dietary preference
        allowed_diets = ["any", "vegetarian", "vegan", "high-protein", "low-carb"]
        
        if not isinstance(diet, str) or diet not in allowed_diets:
            return jsonify({"error": "Invalid dietary preference."}), 400
        
        # Validate servings
        try:
            servings = int(servings)
        except (ValueError, TypeError):
            return jsonify({"error": "Servings must be a valid number."}), 400
        
        if not 1 <= servings <= 6:
            return jsonify({"error": "Servings must be between 1 and 6."}), 400
        
        if not ingredients:
            return jsonify({"error": "Please enter ingredients."}), 400

        prompt = f"""
        You are a professional chef.

        Create a delicious recipe using:
        {ingredients}

        Dietary preference:
        {diet}

        Number of servings:
        {servings}

        Adjust all ingredient quantities for exactly {servings} servings.
        Follow the dietary preference strictly.

        Return ONLY valid JSON in this exact structure:

        {{
            "name": "Recipe name",
            "description": "Short description",
            "prep_time": "20 minutes",
            "cook_time": "30 minutes",
            "difficulty": "Easy",
            "ingredients": [
                "Ingredient with quantity"
            ],
            "instructions": [
                "Step 1",
                "Step 2"
            ],
            "food_fact": "Interesting food fact"
        }}

        Use realistic quantities and clear cooking instructions.
        Classify the recipe difficulty as exactly one of:
        Easy, Medium, or Hard.
        Consider cooking techniques, preparation complexity,
        and skill required.
        Do not include Markdown code fences.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        recipe = json.loads(response.text)
        required_fields = [
            "name",
            "description",
            "prep_time",
            "cook_time",
            "difficulty",
            "ingredients",
            "instructions",
            "food_fact"
        ]

        if not isinstance(recipe, dict):
            raise ValueError("Invalid recipe format.")

        if not all(field in recipe for field in required_fields):
            raise ValueError("Recipe response is missing required fields.")

        if not isinstance(recipe["ingredients"], list) or not recipe["ingredients"]:
            raise ValueError("Invalid ingredients list.")

        if not isinstance(recipe["instructions"], list) or not recipe["instructions"]:
            raise ValueError("Invalid instructions list.")

        if recipe["difficulty"] not in ["Easy", "Medium", "Hard"]:
            raise ValueError("Invalid difficulty level.")
        
        # Search for a matching food photograph

        # Search for a matching food photograph
        image_data = None

        try:
            search_queries = [
                recipe["name"] + " food",
                recipe["name"] + " Indian food",
                recipe["name"] + " curry"
            ]

            for query in search_queries:

                image_response = requests.get(
                    "https://api.unsplash.com/search/photos",
                    headers={
                        "Authorization": f"Client-ID {os.getenv('UNSPLASH_ACCESS_KEY')}"
                    },
                    params={
                        "query": query,
                        "per_page": 15,
                        "orientation": "portrait",
                        "content_filter": "high"
                    },
                    timeout=10
                )

                image_response.raise_for_status()

                photos = image_response.json().get("results", [])

                print(f"Search: {query} | Photos: {len(photos)}")

                if photos:
                    # Unsplash returns relevance-ranked results.
                    # Use the first result instead of choosing randomly.
                    photo = photos[0]

                    image_data = {
                        "url": photo["urls"]["regular"],
                        "photographer": photo["user"]["name"],
                        "photographer_url": photo["user"]["links"]["html"],
                        "photo_url": photo["links"]["html"]
                    }

                    break

        except requests.RequestException:
            app.logger.exception("Unsplash image search failed")

        image_url = image_data["url"] if image_data else None


        save_to_history(
        recipe,
        servings,
        diet,
        image_url
        )    
        
        return jsonify({
            "recipe": recipe,
            "image": image_data
        })

    except errors.APIError as e:
        app.logger.exception("Gemini API error")

        if e.code == 429:
            message = "Recipe service is busy. Please try again later."
            status_code = 429
        elif e.code in [401, 403]:
            message = "Recipe service authentication failed."
            status_code = 503
        else:
            message = "Recipe generation service is temporarily unavailable."
            status_code = 503

        return jsonify({"error": message}), status_code

    except Exception:
        app.logger.exception("Recipe generation failed")

        return jsonify({
            "error": "Unable to generate recipe. Please try again."
        }), 500



@app.route("/save-recipe", methods=["POST"])
def save_recipe_route():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request data."}), 400

        recipe = data.get("recipe")
        servings = data.get("servings")
        diet = data.get("diet")
        image_url = data.get("image_url")

        if not isinstance(recipe, dict):
            return jsonify({"error": "Invalid recipe format."}), 400

        required_fields = [
            "name", "description", "prep_time", "cook_time",
            "difficulty", "ingredients", "instructions", "food_fact"
        ]

        if not all(field in recipe for field in required_fields):
            return jsonify({"error": "Recipe is missing required fields."}), 400

        # Validate text fields
        text_fields = [
            "name", "description", "prep_time", "cook_time", "food_fact"
        ]

        for field in text_fields:
            if not isinstance(recipe[field], str) or not recipe[field].strip():
                return jsonify({"error": f"Invalid or empty {field}."}), 400

        # Validate ingredients
        if not isinstance(recipe["ingredients"], list) or not recipe["ingredients"]:
            return jsonify({"error": "Invalid ingredients list."}), 400

        if not all(isinstance(item, str) and item.strip() for item in recipe["ingredients"]):
            return jsonify({"error": "Ingredients must contain valid text."}), 400

        # Validate instructions
        if not isinstance(recipe["instructions"], list) or not recipe["instructions"]:
            return jsonify({"error": "Invalid instructions list."}), 400

        if not all(isinstance(item, str) and item.strip() for item in recipe["instructions"]):
            return jsonify({"error": "Instructions must contain valid text."}), 400

        # Validate difficulty
        if recipe["difficulty"] not in ["Easy", "Medium", "Hard"]:
            return jsonify({"error": "Invalid difficulty level."}), 400

        # Validate servings
        try:
            servings = int(servings)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid servings."}), 400

        if not 1 <= servings <= 6:
            return jsonify({"error": "Servings must be between 1 and 6."}), 400

        # Validate diet
        allowed_diets = ["any", "vegetarian", "vegan", "high-protein", "low-carb"]

        if not isinstance(diet, str) or diet not in allowed_diets:
            return jsonify({"error": "Invalid dietary preference."}), 400

        # Save recipe
        save_recipe(recipe, servings, diet, image_url)

        return jsonify({
            "message": "Recipe saved successfully!"
        }), 201

    except Exception:
        app.logger.exception("Failed to save recipe")

        return jsonify({
            "error": "Unable to save recipe."
        }), 500
        
@app.route("/favorites")
def favorites():

    try:
        recipes = get_saved_recipes()

        return render_template(
            "favorites.html",
            recipes=recipes
        )

    except Exception:
        app.logger.exception("Failed to load favorites")
        return "Unable to load saved recipes.", 500

@app.route("/favorites/recipe/<int:recipe_id>")
def view_saved_recipe(recipe_id):

    try:
        recipe = get_saved_recipe(recipe_id)

        if not recipe:
            return "Recipe not found", 404

        recipe["ingredients"] = json.loads(recipe["ingredients"])
        recipe["instructions"] = json.loads(recipe["instructions"])

        return render_template(
            "recipe_detail.html",
            recipe=recipe,
            source="favorites"
        )

    except Exception:
        app.logger.exception("Failed to open saved recipe")
        return "Unable to open recipe.", 500

@app.route("/history")
def history():

    try:
        recipes = get_recipe_history()

        return render_template(
            "history.html",
            recipes=recipes
        )

    except Exception:
        app.logger.exception("Failed to load recipe history")
        return "Unable to load recipe history.", 500


@app.route("/history/recipe/<int:recipe_id>")
def view_history_recipe(recipe_id):

    try:
        recipe = get_history_recipe(recipe_id)

        if not recipe:
            return "Recipe not found", 404

        # Convert stored JSON strings into Python lists
        recipe["ingredients"] = json.loads(recipe["ingredients"])
        recipe["instructions"] = json.loads(recipe["instructions"])

        return render_template(
            "recipe_detail.html",
            recipe=recipe,
            source="history"
        )

    except Exception:
        app.logger.exception("Failed to open recipe")

        return "Unable to open recipe.", 500

    
@app.route("/clear-history", methods=["POST"])
def clear_history():

    try:
        clear_recipe_history()

        return jsonify({
            "message": "Recipe history cleared successfully!"
        })

    except Exception:
        app.logger.exception("Failed to clear recipe history")

        return jsonify({
            "error": "Unable to clear recipe history."
        }), 500

@app.route("/delete-recipe/<int:recipe_id>", methods=["POST"])
def delete_recipe_route(recipe_id):

    try:
        delete_recipe(recipe_id)

        return jsonify({
            "message": "Recipe deleted successfully!"
        })

    except Exception:
        app.logger.exception("Failed to delete recipe")

        return jsonify({
            "error": "Unable to delete recipe."
        }), 500

@app.route("/regenerate-recipe/<int:recipe_id>")
def regenerate_recipe(recipe_id):

    try:
        recipe = get_history_recipe(recipe_id)

        if not recipe:
            return jsonify({
                "error": "Recipe not found."
            }), 404

        recipe["ingredients"] = json.loads(recipe["ingredients"])

        return jsonify({
            "ingredients": recipe["ingredients"],
            "servings": recipe["servings"],
            "diet": recipe["diet"]
        })

    except Exception:
        app.logger.exception("Failed to retrieve recipe")

        return jsonify({
            "error": "Unable to retrieve recipe."
        }), 500

if __name__ == "__main__":
    app.run(debug=False)
