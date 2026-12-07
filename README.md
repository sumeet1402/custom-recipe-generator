# Recipe Studio 🍳

<div align="center">

  <img src="assets/recipe-studio-banner.png" alt="Recipe Studio" width="100%">

  <p><em>A little inspiration. A lot of flavour.</em></p>

  <p><strong>An AI-powered recipe generator that transforms everyday ingredients into personalised recipes using Google Gemini.</strong></p>

<a href="https://custom-recipe-generator-4q73.onrender.com/">
  <img src="https://img.shields.io/badge/TRY_THE_LIVE_APP-2E7D32?style=for-the-badge&logoColor=white" alt="Try the Live Recipe Studio">
</a>

<br>

<p><em>Enter your ingredients, choose your preferences, and discover your next favourite recipe.</em></p>

<sub>POWERED BY GOOGLE GEMINI · BUILT WITH FLASK</sub>

**Recipe Studio** is an AI-powered custom recipe generator that transforms everyday ingredients into personalized recipes.

Built with Flask and Google's Gemini AI, the application generates recipes based on available ingredients, dietary preferences, and serving size. It also provides food images and lets users save their favorite recipes and revisit their generation history.

The goal is simple: make discovering and preparing meals easier through generative AI.

## ✨ Features

- **AI Recipe Generation:** Generate customized recipes using Google Gemini AI.
- **Ingredient-Based Suggestions:** Create recipes using ingredients you already have.
- **Dietary Preferences:** Choose from vegetarian, vegan, high-protein, low-carb, or no specific preference.
- **Custom Serving Sizes:** Adjust recipes for 1–6 servings.
- **Food Images:** Display relevant food images using the Unsplash API.
- **Save Favorites:** Save recipes for future reference.
- **Recipe History:** View previously generated recipes.
- **Search Functionality:** Search through saved recipes and history.
- **Recipe Details:** View ingredients, cooking instructions, preparation time, cooking time, and difficulty.
- **Copy Recipes:** Copy generated recipes easily.
## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Backend web framework |
| Google Gemini API | AI-powered recipe generation |
| SQLite | Database for storing recipes, favorites, and history |
| HTML5 | Web page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend interactions and API communication |
| Unsplash API | Food image retrieval |
| python-dotenv | Environment variable management |
| Requests | HTTP requests to external APIs |

## ⚙️ How It Works

1. **User Input:** The user enters available ingredients, selects a dietary preference, and chooses the serving size.
2. **Backend Processing:** Flask receives the input and validates the submitted data.
3. **AI Generation:** The backend sends the request to Google Gemini, which generates a structured recipe.
4. **Image Retrieval:** The Unsplash API searches for a relevant food image.
5. **Recipe Display:** The generated recipe and image are displayed on the frontend.
6. **Data Storage:** Generated recipes are stored in SQLite history. Users can separately save recipes to their favorites.
7. **Recipe Management:** Users can search, view, and delete saved recipes, and browse their generation history.

## 📁 Project Structure

```text
custom-recipe-generator/
│
├── app.py                  # Flask application and API routes
├── database.py             # SQLite database operations
├── requirements.txt        # Python dependencies
├── .gitignore              # Files excluded from Git
│
├── templates/
│   ├── index.html          # Main recipe generator page
│   ├── favorites.html      # Saved recipes page
│   ├── history.html        # Recipe generation history
│   └── recipe_detail.html  # Individual recipe details
│
└── static/
    ├── style.css           # Application styling
    ├── script.js           # Frontend JavaScript
    └── favicon.svg         # Browser tab icon
```

## 🚀 Installation & Setup

Follow these steps to run Recipe Studio locally.

### 1. Clone the repository

```bash
git clone https://github.com/sumeet1402/custom-recipe-generator.git
```

### 2. Navigate to the project directory

```bash
cd custom-recipe-generator
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root and add the API keys required by the application.

### 7. Run the application

```bash
python app.py
```

Open the local URL displayed in your terminal to access Recipe Studio.

## 🔐 Environment Variables

Recipe Studio requires API credentials for Google Gemini and Unsplash.

Create a `.env` file in the root directory of the project:

```env
GEMINI_API_KEY=your_gemini_api_key
UNSPLASH_ACCESS_KEY=your_unsplash_access_key
```

### API Key Setup

- **Google Gemini API:** Get your API key from [Google AI Studio](https://aistudio.google.com/).
- **Unsplash API:** Create an application and obtain your access key from [Unsplash Developers](https://unsplash.com/developers).

**Important:** Never commit your `.env` file or expose your API keys publicly. The `.gitignore` file excludes it from Git.

## 🔮 Future Improvements

- User authentication and personalized profiles.
- More advanced dietary and nutritional filters.
- Recipe ratings and reviews.
- Improved recipe recommendations.
- Deployment to a cloud hosting platform.
- Enhanced mobile responsiveness.
