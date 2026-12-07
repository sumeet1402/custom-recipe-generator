
import sqlite3
import json
from contextlib import closing, contextmanager


# DATABASE CONNECTION

def get_connection():
    connection = sqlite3.connect("recipes.db")
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def database_connection():
    with closing(get_connection()) as connection:
        with connection:
            yield connection


# CREATE DATABASE TABLES

def create_table():

    with database_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                prep_time TEXT,
                cook_time TEXT,
                difficulty TEXT,
                ingredients TEXT,
                instructions TEXT,
                food_fact TEXT,
                servings INTEGER,
                diet TEXT,
                image_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS recipe_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                prep_time TEXT,
                cook_time TEXT,
                difficulty TEXT,
                ingredients TEXT,
                instructions TEXT,
                food_fact TEXT,
                servings INTEGER,
                diet TEXT,
                image_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add difficulty column to older databases if missing
        for table_name in ("recipes", "recipe_history"):

            columns = connection.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()

            column_names = [column["name"] for column in columns]

            if "difficulty" not in column_names:
                connection.execute(
                    f"ALTER TABLE {table_name} ADD COLUMN difficulty TEXT"
                )


# SAVE GENERATED RECIPE TO HISTORY

def save_to_history(recipe, servings, diet, image_url):

    with database_connection() as connection:

        connection.execute("""
            INSERT INTO recipe_history (
                name, description, prep_time, cook_time,
                difficulty, ingredients, instructions,
                food_fact, servings, diet, image_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            recipe["name"],
            recipe["description"],
            recipe["prep_time"],
            recipe["cook_time"],
            recipe.get("difficulty", "Not specified"),
            json.dumps(recipe["ingredients"]),
            json.dumps(recipe["instructions"]),
            recipe["food_fact"],
            servings,
            diet,
            image_url
        ))


# SAVE RECIPE TO FAVORITES

def save_recipe(recipe, servings, diet, image_url):

    with database_connection() as connection:

        connection.execute("""
            INSERT INTO recipes (
                name, description, prep_time, cook_time,
                difficulty, ingredients, instructions,
                food_fact, servings, diet, image_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            recipe["name"],
            recipe["description"],
            recipe["prep_time"],
            recipe["cook_time"],
            recipe.get("difficulty", "Not specified"),
            json.dumps(recipe["ingredients"]),
            json.dumps(recipe["instructions"]),
            recipe["food_fact"],
            servings,
            diet,
            image_url
        ))


# GET ALL SAVED RECIPES

def get_saved_recipes():

    with database_connection() as connection:

        recipes = connection.execute("""
            SELECT * FROM recipes
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(recipe) for recipe in recipes]


# GET ONE SAVED RECIPE

def get_saved_recipe(recipe_id):

    with database_connection() as connection:

        recipe = connection.execute("""
            SELECT * FROM recipes
            WHERE id = ?
        """, (recipe_id,)).fetchone()

        return dict(recipe) if recipe else None


# DELETE SAVED RECIPE

def delete_recipe(recipe_id):

    with database_connection() as connection:

        connection.execute(
            "DELETE FROM recipes WHERE id = ?",
            (recipe_id,)
        )


# GET RECIPE HISTORY

def get_recipe_history():

    with database_connection() as connection:

        history = connection.execute("""
            SELECT * FROM recipe_history
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(recipe) for recipe in history]


# GET ONE RECIPE FROM HISTORY

def get_history_recipe(recipe_id):

    with database_connection() as connection:

        recipe = connection.execute("""
            SELECT * FROM recipe_history
            WHERE id = ?
        """, (recipe_id,)).fetchone()

        return dict(recipe) if recipe else None


# CLEAR RECIPE HISTORY

def clear_recipe_history():

    with database_connection() as connection:

        connection.execute("DELETE FROM recipe_history")
