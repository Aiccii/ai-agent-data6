const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const profileList = document.getElementById('profileList');
const sidebar = document.getElementById('sidebar');
const menuToggle = document.getElementById('menuToggle');

// Profile icons mapping
const profileIcons = {
    'student_budget': '🎓',
    'fitness_enthusiast': '💪',
    'vegetarian_single': '🥗',
    'weight_loss': '⚖️'
};

// Load profiles on page load
document.addEventListener('DOMContentLoaded', loadProfiles);

// Toggle sidebar on mobile
menuToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
});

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

async function loadProfiles() {
    try {
        const response = await fetch('/api/profiles');
        if (!response.ok) throw new Error('Failed to load profiles');

        const data = await response.json();
        renderProfiles(data.profiles);
    } catch (error) {
        console.error('Error loading profiles:', error);
        profileList.innerHTML = '<p class="error">Failed to load profiles</p>';
    }
}

function renderProfiles(profiles) {
    profileList.innerHTML = profiles.map(profile => `
        <div class="profile-card" onclick="selectProfile('${profile.id}')">
            <div class="profile-icon">${profileIcons[profile.id] || '👤'}</div>
            <div class="profile-info">
                <h3>${profile.name}</h3>
                <p>${profile.description || ''}</p>
                <div class="profile-tags">
                    <span class="tag">€${profile.budget_weekly}/week</span>
                    <span class="tag">${profile.calories_target} cal</span>
                    ${profile.dietary_restrictions?.length ?
                        profile.dietary_restrictions.map(r => `<span class="tag diet">${r}</span>`).join('') : ''}
                </div>
            </div>
        </div>
    `).join('');
}

async function selectProfile(profileId) {
    // Close sidebar on mobile
    sidebar.classList.remove('open');

    // Show user selection
    const profile = await getProfileById(profileId);
    addMessage(`Using profile: ${profile?.name || profileId}`, true);

    // Show typing indicator
    addTypingIndicator();

    // Disable input while processing
    userInput.disabled = true;
    sendButton.disabled = true;

    try {
        const response = await fetch('/api/plan/profile', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ profile_id: profileId })
        });

        removeTypingIndicator();

        if (!response.ok) throw new Error(`Server error: ${response.status}`);

        const data = await response.json();
        addMessage(data);
    } catch (error) {
        removeTypingIndicator();
        console.error('Error:', error);
        addMessage(`Sorry, I encountered an error: ${error.message}. Please try again.`);
    }

    userInput.disabled = false;
    sendButton.disabled = false;
    userInput.focus();
}

async function getProfileById(profileId) {
    try {
        const response = await fetch('/api/profiles');
        const data = await response.json();
        return data.profiles.find(p => p.id === profileId);
    } catch {
        return null;
    }
}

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
    if (meal.calories) html += `<span class="nutrition-tag cal">${meal.calories} cal</span>`;
    if (meal.protein) html += `<span class="nutrition-tag protein">${meal.protein}g protein</span>`;
    if (meal.carbs) html += `<span class="nutrition-tag carbs">${meal.carbs}g carbs</span>`;
    if (meal.fat) html += `<span class="nutrition-tag fat">${meal.fat}g fat</span>`;
    if (meal.cost) html += `<span class="nutrition-tag cost">€${Number(meal.cost).toFixed(2)}</span>`;
    if (meal.prep_time) html += `<span class="nutrition-tag time">${meal.prep_time} min</span>`;
    html += `</div>`;

    html += `</div>`;
    return html;
}

function formatThoughts(thoughts) {
    if (!thoughts || thoughts.length === 0) {
        return '';
    }

    // Group thoughts by step
    const steps = {};
    thoughts.forEach(thought => {
        const step = thought.step || 0;
        if (!steps[step]) {
            steps[step] = [];
        }
        steps[step].push(thought);
    });


    const stepTitles = {
        0: 'Initialization',
        1: 'Nutrition Analysis',
        2: 'Budget Evaluation',
        3: 'Meal Selection',
        4: 'Schedule Building',
        5: 'Final Result'
    };

    let html = `
        <div class="thoughts-section">
            <button class="thoughts-toggle" onclick="toggleThoughts(this)">
                <span>Agent Thought Process</span>
                <span class="thoughts-toggle-icon">▼</span>
            </button>
            <div class="thoughts-content">
                <div class="thoughts-list">`;

    const sortedSteps = Object.keys(steps).sort((a, b) => Number(a) - Number(b));

    for (const step of sortedSteps) {
        const stepThoughts = steps[step];
        const stepTitle = stepTitles[step] || `Step ${step}`;

        html += `
            <div class="thought-step">
                <div class="thought-step-header">
                    <span class="thought-step-number">${Number(step) + 1}</span>
                    <span class="thought-step-title">${stepTitle}</span>
                </div>`;

        for (const thought of stepThoughts) {
            const typeClass = thought.type || 'thinking';

            html += `
                <div class="thought-item">
                    <div>
                        <span class="thought-type ${typeClass}">${thought.type || 'thought'}</span>
                        <span class="thought-agent">${thought.agent || 'agent'}</span>
                        <div class="thought-text">${thought.content || ''}</div>
                    </div>
                </div>`;
        }

        html += '</div>';
    }

    html += `
                </div>
            </div>
        </div>`;

    return html;
}

function toggleThoughts(button) {
    button.classList.toggle('open');
    const content = button.nextElementSibling;
    content.classList.toggle('open');
}

function formatMealPlan(data) {
    if (!data.weekly_plan) {
        return `<p>${JSON.stringify(data)}</p>`;
    }

    let html = '<div class="meal-plan">';

    // Profile info section
    if (data.user_profile || data.matched_profile) {
        const profile = data.user_profile || data.matched_profile;
        html += `<div class="profile-summary">
            <h3>Profile: ${profile.name || 'Custom'}</h3>
            <div class="profile-details">
                <span>Calories: ${profile.calories_target || 2000}/day</span>
                <span>Budget: €${profile.budget_weekly || 50}/week</span>
                <span>Household: ${profile.household_size || 1} person(s)</span>
            </div>
        </div>`;
    }

    // Summary section
    if (data.summary) {
        html += `<div class="summary-section">
            <h3>Summary</h3>
            <div class="summary-grid">
                <div class="summary-item">
                    <span class="summary-value">€${data.summary.total_weekly_cost?.toFixed(2) || '0.00'}</span>
                    <span class="summary-label">Total Cost</span>
                </div>
                <div class="summary-item">
                    <span class="summary-value">€${data.summary.cost_per_person?.toFixed(2) || '0.00'}</span>
                    <span class="summary-label">Per Person</span>
                </div>
                <div class="summary-item ${data.summary.budget_remaining >= 0 ? 'positive' : 'negative'}">
                    <span class="summary-value">€${data.summary.budget_remaining?.toFixed(2) || '0.00'}</span>
                    <span class="summary-label">Budget Remaining</span>
                </div>
                <div class="summary-item">
                    <span class="summary-value">${data.summary.meals_planned || 0}</span>
                    <span class="summary-label">Meals Planned</span>
                </div>
            </div>
        </div>`;
    }

    // Weekly plan
    html += '<h3>Your Weekly Meal Plan</h3>';
    const dayOrder = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

    for (const day of dayOrder) {
        const meals = data.weekly_plan[day];
        if (!meals) continue;

        html += `<div class="day-card">`;
        html += `<div class="day-header">${day.charAt(0).toUpperCase() + day.slice(1)}</div>`;

        if (typeof meals === 'object' && (meals.breakfast || meals.lunch || meals.dinner)) {
            if (meals.breakfast) {
                html += `<div class="meal-slot"><span class="meal-type">Breakfast</span>${formatMealDetails(meals.breakfast)}</div>`;
            }
            if (meals.lunch) {
                html += `<div class="meal-slot"><span class="meal-type">Lunch</span>${formatMealDetails(meals.lunch)}</div>`;
            }
            if (meals.dinner) {
                html += `<div class="meal-slot"><span class="meal-type">Dinner</span>${formatMealDetails(meals.dinner)}</div>`;
            }
        } else if (typeof meals === 'string') {
            html += `<div class="meal-slot">${meals}</div>`;
        }

        html += '</div>';
    }

    // Shopping list with portion-based prices
    if (data.shopping_list && data.shopping_list.length > 0) {
        html += '<h3 class="section-title">Shopping List</h3>';
        html += '<div class="shopping-list">';

        // Table header
        html += `<div class="shopping-header">
            <span class="header-item">Ingredient</span>
            <span class="header-portion">Portion</span>
            <span class="header-total">Total</span>
            <span class="header-kg">Price/kg</span>
            <span class="header-cost">Cost/Portion</span>
            <span class="header-price">Total</span>
        </div>`;

        // Group by category
        const categories = {};
        data.shopping_list.forEach(item => {
            const cat = item.category || 'other';
            if (!categories[cat]) categories[cat] = [];
            categories[cat].push(item);
        });

        for (const [category, items] of Object.entries(categories)) {
            html += `<div class="shopping-category">
                <div class="category-header">${category.charAt(0).toUpperCase() + category.slice(1)}</div>`;

            items.forEach(item => {
                const portionGrams = item.portion_grams ? `${item.portion_grams}g` : '-';
                const totalGrams = item.total_grams ? `${item.total_grams}g` : '-';
                const pricePerKg = item.price_per_kg ? `€${Number(item.price_per_kg).toFixed(2)}` : '-';
                const costPerPortion = item.cost_per_portion ? `€${Number(item.cost_per_portion).toFixed(2)}` : '-';
                const totalPrice = item.total_price ? `€${Number(item.total_price).toFixed(2)}` : '-';
                const estimated = item.estimated ? ' (est.)' : '';

                html += `<div class="shopping-item">
                    <span class="item-name">${item.item}${estimated}</span>
                    <span class="item-portion">${portionGrams}</span>
                    <span class="item-total-grams">${totalGrams}</span>
                    <span class="item-kg">${pricePerKg}</span>
                    <span class="item-cost-portion">${costPerPortion}</span>
                    <span class="item-price">${totalPrice}</span>
                </div>`;
            });

            html += '</div>';
        }
        html += '</div>';

        // Shopping total
        if (data.shopping_total) {
            html += `<div class="shopping-total">
                <strong>Estimated Shopping Total: €${Number(data.shopping_total).toFixed(2)}</strong>
            </div>`;
        }
    }

    // Agent Thoughts Section
    if (data.thought_process && data.thought_process.length > 0) {
        html += formatThoughts(data.thought_process);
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
        // Use natural language endpoint
        const response = await fetch('/api/plan/natural', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message }),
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

// Focus input on load
userInput.focus();
