let currentRecipe = null;
let currentImageUrl = null;
// Get HTML elements
const ingredientsInput = document.getElementById("ingredients");
const generateButton = document.getElementById("generate-btn");
const recipeOutput = document.getElementById("recipe-output");
const copyButton = document.getElementById("copy-btn");
const anotherRecipeButton =
    document.getElementById("another-recipe-btn");
const dietInput = document.getElementById("diet");
const servingsInput = document.getElementById("servings");
const saveButton = document.getElementById("save-btn");

// Generate recipe when button is clicked
generateButton.addEventListener("click", async function () {

    // Get ingredients entered by the user
    const ingredients = ingredientsInput.value.trim();
    const diet = dietInput.value;
    const servings = servingsInput.value;

    // Check whether input is empty
    if (ingredients === "") {
        recipeOutput.textContent = "Please enter some ingredients first.";
        return;
    }

    // Show loading message
    recipeOutput.innerHTML = `
    <div class="loading-container">
        <div class="loader"></div>
        <h3>Creating something delicious...</h3>
        <p>Our AI chef is preparing your recipe.</p>
    </div>
`;
    generateButton.disabled = true;

    try {

        // Send ingredients to Flask
        const response = await fetch("/generate-recipe", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                ingredients: ingredients,
                diet: diet,
                servings: servings
            })
        });

        // Convert response into JSON
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        // Display generated recipe
        const recipe = data.recipe;
        currentRecipe = recipe;
        currentImageUrl = data.image ? data.image.url : null;

// Clear previous recipe
recipeOutput.innerHTML = "";
// Display recipe photograph
if (data.image) {

    const image = document.createElement("img");

    image.src = data.image.url;
    image.alt = recipe.name;

    image.className = "recipe-hero-image";

    recipeOutput.appendChild(image);

    // Photographer attribution
    const credit = document.createElement("p");

    const photographerLink = document.createElement("a");
    photographerLink.textContent = data.image.photographer;
    photographerLink.href =
        data.image.photographer_url +
        "?utm_source=custom_recipe_generator&utm_medium=referral";

    photographerLink.target = "_blank";

    const unsplashLink = document.createElement("a");
    unsplashLink.textContent = "Unsplash";
    unsplashLink.href =
        data.image.photo_url +
        "?utm_source=custom_recipe_generator&utm_medium=referral";

    unsplashLink.target = "_blank";

    credit.append("Photo by ", photographerLink, " on ", unsplashLink);

    recipeOutput.appendChild(credit);
}

// Recipe hero heading
const recipeIntro = document.createElement("div");
recipeIntro.className = "recipe-intro";

const recipeEyebrow = document.createElement("span");
recipeEyebrow.className = "recipe-eyebrow";
recipeEyebrow.textContent = "✦ TODAY'S CREATION";

const title = document.createElement("h2");
title.className = "recipe-title";
title.textContent = recipe.name;

const description = document.createElement("p");
description.className = "recipe-description";
description.textContent = recipe.description;

recipeIntro.append(recipeEyebrow, title, description);

recipeOutput.appendChild(recipeIntro);


// Recipe information cards
const metaContainer = document.createElement("div");
metaContainer.className = "recipe-meta";

function createMetaItem(icon, label, value) {
    const item = document.createElement("div");
    item.className = "meta-item";

    const iconElement = document.createElement("span");
    iconElement.textContent = icon;

    const labelElement = document.createElement("small");
    labelElement.textContent = label;

    const valueElement = document.createElement("strong");
    valueElement.textContent = value;

    item.append(iconElement, labelElement, valueElement);

    return item;
}

// Preparation time
metaContainer.appendChild(
    createMetaItem("◷", "PREPARATION", recipe.prep_time)
);

// Cooking time
metaContainer.appendChild(
    createMetaItem("♨", "COOKING TIME", recipe.cook_time)
);

// Servings
metaContainer.appendChild(
    createMetaItem("♧", "SERVINGS", `${servingsInput.value} people`)
);

recipeOutput.appendChild(metaContainer);

// Cooking difficulty badge
const difficulty = document.createElement("span");
const difficultyLevel = (recipe.difficulty || "Not specified").toLowerCase();

difficulty.className = "difficulty-badge";

if (["easy", "medium", "hard"].includes(difficultyLevel)) {
    difficulty.classList.add(`difficulty-${difficultyLevel}`);
}

difficulty.textContent = `Difficulty: ${recipe.difficulty || "Not specified"}`;

recipeOutput.appendChild(difficulty);


// Ingredients heading
const ingredientsHeading = document.createElement("h3");
ingredientsHeading.textContent = "Ingredients";
recipeOutput.appendChild(ingredientsHeading);

// Ingredients list
const ingredientsList = document.createElement("ul");
ingredientsList.className = "ingredients-grid";


recipe.ingredients.forEach(item => {
    const li = document.createElement("li");
    li.textContent = item;
    ingredientsList.appendChild(li);
});

recipeOutput.appendChild(ingredientsList);

// Instructions heading
const instructionsHeading = document.createElement("h3");
instructionsHeading.textContent = "Cooking Instructions";
recipeOutput.appendChild(instructionsHeading);

// Instructions list
const instructionsList = document.createElement("ol");
instructionsList.className = "instructions-list";

recipe.instructions.forEach(step => {
    const li = document.createElement("li");
    li.textContent = step;
    instructionsList.appendChild(li);
});

recipeOutput.appendChild(instructionsList);


// Food fact card
const factCard = document.createElement("div");
factCard.className = "food-fact-card";

const factLabel = document.createElement("span");
factLabel.className = "food-fact-label";
factLabel.textContent = "✦  A LITTLE FOOD KNOWLEDGE";

const factHeading = document.createElement("h3");
factHeading.textContent = "Did You Know?";

const fact = document.createElement("p");
fact.textContent = recipe.food_fact;

factCard.append(factLabel, factHeading, fact);

recipeOutput.appendChild(factCard);


// Show Generate Another Recipe button
anotherRecipeButton.style.display = "inline-block";

    } catch (error) {

        recipeOutput.textContent = error.message;

    } finally {

        generateButton.disabled = false;

    }

});

// Copy generated recipe
copyButton.addEventListener("click", async function () {

    if (!currentRecipe) {
        alert("Generate a recipe first.");
        return;
    }

    const recipeText = `
${currentRecipe.name}

${currentRecipe.description}

Preparation Time: ${currentRecipe.prep_time}
Cooking Time: ${currentRecipe.cook_time}
Cooking Difficulty: ${currentRecipe.difficulty}

INGREDIENTS
${currentRecipe.ingredients.map(item => "- " + item).join("\n")}

INSTRUCTIONS
${currentRecipe.instructions.map((step, index) =>
    `${index + 1}. ${step}`
).join("\n")}

FOOD FACT
${currentRecipe.food_fact}
    `.trim();

    try {
        await navigator.clipboard.writeText(recipeText);

        copyButton.textContent = "Copied!";

        setTimeout(() => {
            copyButton.textContent = "Copy";
        }, 1500);

    } catch (error) {
        console.error("Copy failed:", error);
        alert("Unable to copy. Please check clipboard permissions.");
    }
});

anotherRecipeButton.addEventListener("click", function () {

    currentRecipe = null;

    ingredientsInput.value = "";

    recipeOutput.textContent = "Enter ingredients to create another recipe.";

    anotherRecipeButton.style.display = "none";

    ingredientsInput.focus();

});

saveButton.addEventListener("click", async function () {

    if (!currentRecipe) {
        alert("Generate a recipe first.");
        return;
    }

    try {
        const response = await fetch("/save-recipe", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                recipe: currentRecipe,
                servings: servingsInput.value,
                diet: dietInput.value,
                image_url: currentImageUrl
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        alert(data.message);

    } catch (error) {
        console.error("Save error:", error);
        alert("Unable to save recipe.");
    }
});

// Check whether the user wants to regenerate an old recipe
const regeneratedRecipeData = sessionStorage.getItem("regeneratedRecipe");

if (regeneratedRecipeData) {

    try {
        const oldRecipe = JSON.parse(regeneratedRecipeData);

        // Restore the original ingredients and preferences
        ingredientsInput.value = oldRecipe.ingredients.join(", ");
        dietInput.value = oldRecipe.diet;
        servingsInput.value = String(oldRecipe.servings);

        // Remove temporary browser data
        sessionStorage.removeItem("regeneratedRecipe");

        // Generate a fresh recipe
        generateButton.click();

    } catch (error) {
        console.error("Unable to regenerate recipe:", error);
    }
}
