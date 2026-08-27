import os
import google.generativeai as genai
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# Dynamic Model Discovery: Find a model that supports text generation
selected_model_name = None
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        selected_model_name = m.name
        break

if selected_model_name:
    model = genai.GenerativeModel(selected_model_name)

app = FastAPI()

# HTML, CSS, and JS for the Mobile-First Foody UI
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <!-- Ensures the app scales correctly on mobile devices -->
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <title>Smart Recipe AI</title>
        <style>
            /* Vibrant, food-themed color palette */
            :root {
                --primary-color: #ff6b6b; /* Tomato Red */
                --secondary-color: #feca57; /* Cheese Yellow */
                --bg-color: #fff9e6; /* Creamy background */
                --text-color: #2d3436;
                --card-bg: #ffffff;
            }
            
            body { 
                font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; 
                background-color: #e0e0e0; /* Darker outer background for desktop viewing */
                margin: 0; 
                display: flex; 
                justify-content: center; 
                min-height: 100vh; 
            }
            
            /* Mobile app container styling */
            .app-container { 
                background-color: var(--bg-color); 
                width: 100%; 
                max-width: 414px; /* Standard large phone width */
                height: 100vh;
                position: relative;
                box-shadow: 0 0 20px rgba(0,0,0,0.3); 
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }

            /* Sticky Header */
            .header {
                background: linear-gradient(135deg, var(--primary-color), #ff4757);
                color: white;
                padding: 20px;
                text-align: center;
                border-bottom-left-radius: 20px;
                border-bottom-right-radius: 20px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                z-index: 10;
            }
            
            .header h1 { margin: 0; font-size: 24px; }
            .header p { margin: 5px 0 0; font-size: 14px; opacity: 0.9; }

            /* Scrollable Content Area */
            .content {
                flex: 1;
                padding: 20px;
                overflow-y: auto;
            }

            input[type="text"] { 
                width: 100%; 
                padding: 15px; 
                margin-bottom: 15px; 
                border: 2px solid #ffeaa7; 
                border-radius: 12px; 
                box-sizing: border-box; 
                font-size: 16px; 
                outline: none; 
                transition: border 0.3s; 
                box-shadow: 0 2px 5px rgba(0,0,0,0.05);
            }
            
            input[type="text"]:focus { border-color: var(--secondary-color); }
            
            button { 
                background-color: var(--secondary-color); 
                color: #d35400; 
                padding: 15px 20px; 
                border: none; 
                border-radius: 12px; 
                cursor: pointer; 
                width: 100%; 
                font-size: 18px; 
                font-weight: bold; 
                transition: transform 0.2s; 
                box-shadow: 0 4px 6px rgba(254, 202, 87, 0.3); 
                margin-bottom: 20px;
            }
            
            button:active { transform: scale(0.98); }
            
            /* Recipe Result Card */
            #result { 
                padding: 20px; 
                background-color: var(--card-bg); 
                border-radius: 15px; 
                display: none; 
                line-height: 1.6; 
                color: var(--text-color); 
                box-shadow: 0 4px 10px rgba(0,0,0,0.08);
                border-top: 5px solid var(--primary-color); 
                font-size: 15px;
                margin-bottom: 20px;
            }

            /* History Section */
            .history-section {
                margin-top: 20px;
                border-top: 2px dashed #ffecc7;
                padding-top: 20px;
            }
            .history-title {
                font-size: 18px;
                color: #d35400;
                margin-bottom: 10px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            .clear-btn {
                background: none;
                border: none;
                color: #e74c3c;
                font-size: 14px;
                padding: 0;
                box-shadow: none;
                width: auto;
                margin: 0;
            }
            .history-item {
                background: white;
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 10px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.05);
                border-left: 4px solid var(--secondary-color);
                cursor: pointer;
            }
            .history-item strong { color: var(--primary-color); }

            /* Loading Spinner */
            .loader { 
                border: 4px solid #f3f3f3; 
                border-top: 4px solid var(--primary-color); 
                border-radius: 50%; 
                width: 40px; 
                height: 40px; 
                animation: spin 1s linear infinite; 
                margin: 20px auto; 
                display: none; 
            }
            
            @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        </style>
    </head>
    <body>
        <div class="app-container">
            <div class="header">
                <h1>🍔 Smart Recipe AI</h1>
                <p>Your Personal Pocket Chef</p>
            </div>
            
            <div class="content">
                <input type="text" id="ingredientsInput" placeholder="Enter ingredients (e.g. chicken, onion)...">
                <button onclick="generateRecipe()">Cook Now! 👨‍🍳</button>
                
                <div class="loader" id="loader"></div>
                <div id="result"></div>

                <div class="history-section">
                    <div class="history-title">
                        <span>🕒 Recent Recipes</span>
                        <button class="clear-btn" onclick="clearHistory()">Clear</button>
                    </div>
                    <div id="historyList"></div>
                </div>
            </div>
        </div>

        <script>
            // Load history from Local Storage when the app starts
            document.addEventListener("DOMContentLoaded", loadHistory);

            async function generateRecipe() {
                const input = document.getElementById('ingredientsInput').value;
                const resultDiv = document.getElementById('result');
                const loader = document.getElementById('loader');
                
                if (!input) {
                    alert("Please enter some ingredients!");
                    return;
                }

                const ingredientsList = input.split(',').map(item => item.trim());
                
                // Show loader, hide previous result
                resultDiv.style.display = 'none';
                loader.style.display = 'block';

                try {
                    // Call the FastAPI backend
                    const response = await fetch('/generate-recipe', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ ingredients: ingredientsList })
                    });
                    
                    const data = await response.json();
                    
                    loader.style.display = 'none';
                    resultDiv.style.display = 'block';
                    
                    if (data.recipe) {
                        // Convert Markdown bold to HTML bold
                            let formattedRecipe = data.recipe.replace(/\\*\\*(.*?)\\*\\*/g, '<b>$1</b>');
                            formattedRecipe = formattedRecipe.replace(/\\n/g, '<br>');
                            resultDiv.innerHTML = formattedRecipe;
                        
                        // Save the successful recipe to history
                        saveToHistory(input, formattedRecipe);
                    } else {
                        resultDiv.innerHTML = "Error occurred: " + JSON.stringify(data);
                    }
                } catch (error) {
                    loader.style.display = 'none';
                    resultDiv.style.display = 'block';
                    resultDiv.innerHTML = "Network connection error!";
                }
            }

            // Save recipe to Local Storage
            function saveToHistory(ingredients, recipeHTML) {
                let history = JSON.parse(localStorage.getItem('recipeHistory')) || [];
                // Add new recipe to the beginning of the array
                history.unshift({ ingredients: ingredients, recipe: recipeHTML });
                // Keep only the last 10 recipes to save space
                if(history.length > 10) history = history.slice(0, 10);
                
                localStorage.setItem('recipeHistory', JSON.stringify(history));
                loadHistory();
            }

            // Load and display history from Local Storage
            function loadHistory() {
                const historyList = document.getElementById('historyList');
                let history = JSON.parse(localStorage.getItem('recipeHistory')) || [];
                
                historyList.innerHTML = '';
                
                if (history.length === 0) {
                    historyList.innerHTML = '<p style="color: #999; font-size: 14px;">No recent recipes.</p>';
                    return;
                }

                history.forEach((item, index) => {
                    let div = document.createElement('div');
                    div.className = 'history-item';
                    div.innerHTML = `<strong>Ingredients:</strong> ${item.ingredients}`;
                    // When a history item is clicked, display its recipe again
                    div.onclick = () => {
                        const resultDiv = document.getElementById('result');
                        resultDiv.style.display = 'block';
                        resultDiv.innerHTML = item.recipe;
                        // Scroll to top to see the recipe
                        document.querySelector('.content').scrollTo(0, 0);
                    };
                    historyList.appendChild(div);
                });
            }

            // Clear all history
            function clearHistory() {
                if(confirm("Are you sure you want to clear your recipe history?")) {
                    localStorage.removeItem('recipeHistory');
                    loadHistory();
                    document.getElementById('result').style.display = 'none';
                }
            }
        </script>
    </body>
    </html>
    """

# Data model for the incoming request
class RecipeRequest(BaseModel):
    ingredients: List[str]

@app.post("/generate-recipe")
async def generate_recipe(request: RecipeRequest):
    try:
        # Prompt explicitly instructs AI to match the user's language (Sinhala/English)
        prompt = f"""
        Create a short, delicious recipe using these ingredients: {', '.join(request.ingredients)}. 
        IMPORTANT RULE: If the ingredients are provided in Sinhala, or if the user explicitly asks in Sinhala (e.g., "සිංහලෙන් දෙන්න"), 
        you MUST write the entire recipe in Sinhala. Otherwise, write it in English. 
        Keep it simple and format it clearly.
        """
        
        response = model.generate_content(prompt)
        
        return {
            "message": "Success!",
            "ai_model_used": selected_model_name,
            "recipe": response.text
        }
    except Exception as e:
        return {"detail": str(e)}