const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');

// Auto-resize textarea
userInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 150) + 'px';
});

// Send on Enter (Shift+Enter for new line)
userInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

function addMessage(content, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    if (typeof content === 'string') {
        contentDiv.innerHTML = formatMessage(content);
    } else {
        contentDiv.innerHTML = formatMealPlan(content);
    }

    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;
}

function addTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.id = 'typingIndicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';
    chatMessages.appendChild(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

function formatMessage(text) {
    // Convert markdown-like formatting to HTML
    return text
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');
}

function formatMealDetails(meal) {
    if (typeof meal === 'string') {
        return `<span class="meal-name">${meal}</span>`;
    }

    let html = `<div class="meal-details">`;
    html += `<span class="meal-name">${meal.name || 'Unknown'}</span>`;

    if (meal.ingredients) {
        const ingredients = Array.isArray(meal.ingredients)
            ? meal.ingredients.join(', ')
            : meal.ingredients;
        html += `<div class="meal-ingredients"><strong>Ingredients:</strong> ${ingredients}</div>`;
    }

    html += `<div class="meal-nutrition">`;
    if (meal.calories) html += `<span class="nutrition-tag">🔥 ${meal.calories} cal</span>`;
    if (meal.protein) html += `<span class="nutrition-tag">💪 ${meal.protein}g protein</span>`;
    if (meal.carbs) html += `<span class="nutrition-tag">🍞 ${meal.carbs}g carbs</span>`;
    if (meal.fat) html += `<span class="nutrition-tag">🥑 ${meal.fat}g fat</span>`;
    if (meal.cost) html += `<span class="nutrition-tag">💰 €${meal.cost.toFixed(2)}</span>`;
    if (meal.prep_time) html += `<span class="nutrition-tag">⏱️ ${meal.prep_time} min</span>`;
    html += `</div>`;

    html += `</div>`;
    return html;
}

function formatMealPlan(data) {
    if (!data.weekly_plan) {
        return `<p>${JSON.stringify(data)}</p>`;
    }

    let html = '<div class="meal-plan">';
    html += '<h3>Your Weekly Meal Plan</h3>';

    const dayOrder = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

    for (const day of dayOrder) {
        const meals = data.weekly_plan[day];
        if (!meals) continue;

        html += `<div class="day-card">`;
        html += `<div class="day-header">${day.charAt(0).toUpperCase() + day.slice(1)}</div>`;

        if (typeof meals === 'object' && (meals.breakfast || meals.lunch || meals.dinner)) {
            // Handle {breakfast, lunch, dinner} format with full details
            if (meals.breakfast) {
                html += `<div class="meal-slot"><span class="meal-type">🌅 Breakfast</span>${formatMealDetails(meals.breakfast)}</div>`;
            }
            if (meals.lunch) {
                html += `<div class="meal-slot"><span class="meal-type">☀️ Lunch</span>${formatMealDetails(meals.lunch)}</div>`;
            }
            if (meals.dinner) {
                html += `<div class="meal-slot"><span class="meal-type">🌙 Dinner</span>${formatMealDetails(meals.dinner)}</div>`;
            }
        } else if (typeof meals === 'string') {
            // Handle simple "meal name" format
            html += `<div class="meal-slot">${meals}</div>`;
        }

        html += '</div>';
    }

    if (data.shopping_list && data.shopping_list.length > 0) {
        html += '<h3 style="margin-top: 20px;">🛒 Shopping List</h3>';
        html += '<div class="shopping-list">';
        data.shopping_list.forEach(item => {
            if (typeof item === 'object') {
                html += `<div class="shopping-item"><span class="item-name">${item.item}</span><span class="item-qty">${item.quantity}</span></div>`;
            } else {
                html += `<div class="shopping-item">${item}</div>`;
            }
        });
        html += '</div>';
    }

    if (data.total_cost) {
        html += `<div class="total-cost"><strong>💰 Estimated Total: ${data.total_cost}</strong></div>`;
    }

    html += '</div>';
    return html;
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // Disable input while processing
    userInput.disabled = true;
    sendButton.disabled = true;

    // Add user message
    addMessage(message, true);
    userInput.value = '';
    userInput.style.height = 'auto';

    // Show typing indicator
    addTypingIndicator();

    try {
        const response = await fetch('/api/plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_request: message,
                preferences: extractPreferences(message)
            }),
        });

        removeTypingIndicator();

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        addMessage(data);

    } catch (error) {
        removeTypingIndicator();
        console.error('Error:', error);
        addMessage(`Sorry, I encountered an error: ${error.message}. Please try again.`);
    }

    // Re-enable input
    userInput.disabled = false;
    sendButton.disabled = false;
    userInput.focus();
}

function extractPreferences(message) {
    const preferences = {};
    const lowerMessage = message.toLowerCase();

    // Extract budget
    const budgetMatch = message.match(/\$(\d+)|(\d+)\s*(dollar|euro|€)/i);
    if (budgetMatch) {
        preferences.budget = parseInt(budgetMatch[1] || budgetMatch[2]);
    }

    // Extract dietary preferences
    const dietaryKeywords = ['vegetarian', 'vegan', 'keto', 'low-carb', 'gluten-free', 'dairy-free'];
    preferences.dietary = dietaryKeywords.filter(keyword => lowerMessage.includes(keyword));

    // Extract calorie target
    const calorieMatch = message.match(/(\d+)\s*cal/i);
    if (calorieMatch) {
        preferences.calories = parseInt(calorieMatch[1]);
    }

    // Extract protein target
    const proteinMatch = message.match(/(\d+)\s*g?\s*protein/i);
    if (proteinMatch) {
        preferences.protein = parseInt(proteinMatch[1]);
    }

    return preferences;
}

// Focus input on load
userInput.focus();
