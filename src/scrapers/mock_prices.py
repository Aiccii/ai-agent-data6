"""
Mock price data - Use this instead of scrapers for demo/presentation
Last updated: Dec 2025 (simulated)
"""

MOCK_PRICES = {
    # ==================== PROTEINS ====================
    "kipfilet": [
        {"name": "AH Kipfilet", "price": 8.99, "unit_price": "€8.99/kg", "store": "ah"},
        {
            "name": "Delhaize Kipfilet Bio",
            "price": 12.49,
            "unit_price": "€12.49/kg",
            "store": "delhaize",
        },
    ],
    "chicken breast": [
        {"name": "AH Chicken Breast", "price": 8.99, "unit_price": "€8.99/kg", "store": "ah"},
        {
            "name": "Delhaize Chicken Filet",
            "price": 9.49,
            "unit_price": "€9.49/kg",
            "store": "delhaize",
        },
    ],
    "chicken thighs": [
        {"name": "AH Chicken Thighs", "price": 6.49, "unit_price": "€6.49/kg", "store": "ah"},
        {
            "name": "Colruyt Kippendijen",
            "price": 5.99,
            "unit_price": "€5.99/kg",
            "store": "colruyt",
        },
    ],
    "rundvlees": [
        {"name": "AH Rundergehakt", "price": 7.99, "unit_price": "€7.99/500g", "store": "ah"},
        {
            "name": "Delhaize Rundergehakt",
            "price": 8.49,
            "unit_price": "€8.49/500g",
            "store": "delhaize",
        },
    ],
    "ground beef": [
        {"name": "AH Ground Beef", "price": 7.99, "unit_price": "€15.98/kg", "store": "ah"},
        {
            "name": "Colruyt Rundergehakt",
            "price": 7.49,
            "unit_price": "€14.98/kg",
            "store": "colruyt",
        },
    ],
    "beef": [
        {"name": "AH Biefstuk", "price": 14.99, "unit_price": "€29.98/kg", "store": "ah"},
        {
            "name": "Delhaize Rundvlees",
            "price": 15.99,
            "unit_price": "€31.98/kg",
            "store": "delhaize",
        },
    ],
    "pork": [
        {"name": "AH Varkenshaas", "price": 9.99, "unit_price": "€19.98/kg", "store": "ah"},
        {
            "name": "Colruyt Varkensvlees",
            "price": 8.99,
            "unit_price": "€17.98/kg",
            "store": "colruyt",
        },
    ],
    "ham": [
        {"name": "AH Ham", "price": 2.49, "unit_price": "€12.45/kg", "store": "ah"},
        {"name": "Delhaize Ham", "price": 2.79, "unit_price": "€13.95/kg", "store": "delhaize"},
    ],
    "bacon": [
        {"name": "AH Bacon", "price": 2.99, "unit_price": "€14.95/kg", "store": "ah"},
        {"name": "Colruyt Spek", "price": 2.79, "unit_price": "€13.95/kg", "store": "colruyt"},
    ],
    "sausage": [
        {"name": "AH Braadworst", "price": 3.49, "unit_price": "€8.73/kg", "store": "ah"},
        {"name": "Delhaize Worst", "price": 3.99, "unit_price": "€9.98/kg", "store": "delhaize"},
    ],
    "turkey": [
        {"name": "AH Kalkoenfilet", "price": 11.99, "unit_price": "€23.98/kg", "store": "ah"},
        {"name": "Delhaize Turkey", "price": 12.49, "unit_price": "€24.98/kg", "store": "delhaize"},
    ],
    "zalm": [
        {"name": "AH Zalmfilet", "price": 14.99, "unit_price": "€14.99/400g", "store": "ah"},
        {
            "name": "Delhaize Zalm Bio",
            "price": 16.99,
            "unit_price": "€16.99/400g",
            "store": "delhaize",
        },
    ],
    "salmon": [
        {"name": "AH Salmon Fillet", "price": 14.99, "unit_price": "€37.48/kg", "store": "ah"},
        {"name": "Delhaize Salmon", "price": 15.99, "unit_price": "€39.98/kg", "store": "delhaize"},
    ],
    "tuna": [
        {"name": "AH Tonijn Blik", "price": 2.49, "unit_price": "€16.60/kg", "store": "ah"},
        {"name": "Colruyt Tonijn", "price": 2.29, "unit_price": "€15.27/kg", "store": "colruyt"},
    ],
    "shrimp": [
        {"name": "AH Garnalen", "price": 8.99, "unit_price": "€44.95/kg", "store": "ah"},
        {
            "name": "Delhaize Crevettes",
            "price": 9.49,
            "unit_price": "€47.45/kg",
            "store": "delhaize",
        },
    ],
    "cod": [
        {"name": "AH Kabeljauw", "price": 12.99, "unit_price": "€32.48/kg", "store": "ah"},
        {
            "name": "Colruyt Kabeljauw",
            "price": 11.99,
            "unit_price": "€29.98/kg",
            "store": "colruyt",
        },
    ],
    # ==================== VEGETABLES ====================
    "tomaat": [
        {"name": "AH Tomaten", "price": 2.49, "unit_price": "€2.49/kg", "store": "ah"},
        {"name": "Delhaize Tomaten", "price": 2.79, "unit_price": "€2.79/kg", "store": "delhaize"},
    ],
    "tomato": [
        {"name": "AH Tomatoes", "price": 2.49, "unit_price": "€2.49/kg", "store": "ah"},
        {"name": "Colruyt Tomaten", "price": 2.29, "unit_price": "€2.29/kg", "store": "colruyt"},
    ],
    "ui": [
        {"name": "AH Uien", "price": 1.49, "unit_price": "€1.49/kg", "store": "ah"},
        {"name": "Delhaize Uien", "price": 1.69, "unit_price": "€1.69/kg", "store": "delhaize"},
    ],
    "onion": [
        {"name": "AH Onions", "price": 1.49, "unit_price": "€1.49/kg", "store": "ah"},
        {"name": "Colruyt Uien", "price": 1.39, "unit_price": "€1.39/kg", "store": "colruyt"},
    ],
    "garlic": [
        {"name": "AH Knoflook", "price": 0.99, "unit_price": "€4.95/kg", "store": "ah"},
        {"name": "Delhaize Knoflook", "price": 1.19, "unit_price": "€5.95/kg", "store": "delhaize"},
    ],
    "sla": [
        {"name": "AH Sla", "price": 1.29, "unit_price": "€1.29/stuk", "store": "ah"},
        {"name": "Delhaize Sla", "price": 1.49, "unit_price": "€1.49/stuk", "store": "delhaize"},
    ],
    "lettuce": [
        {"name": "AH Lettuce", "price": 1.29, "unit_price": "€1.29/pc", "store": "ah"},
        {"name": "Delhaize Lettuce", "price": 1.39, "unit_price": "€1.39/pc", "store": "delhaize"},
    ],
    "paprika": [
        {"name": "AH Paprika Mix", "price": 2.99, "unit_price": "€2.99/500g", "store": "ah"},
        {
            "name": "Delhaize Paprika",
            "price": 3.29,
            "unit_price": "€3.29/500g",
            "store": "delhaize",
        },
    ],
    "bell pepper": [
        {"name": "AH Bell Peppers", "price": 2.99, "unit_price": "€5.98/kg", "store": "ah"},
        {"name": "Colruyt Paprika", "price": 2.79, "unit_price": "€5.58/kg", "store": "colruyt"},
    ],
    "aardappel": [
        {"name": "AH Aardappelen", "price": 2.99, "unit_price": "€2.99/2kg", "store": "ah"},
        {
            "name": "Delhaize Aardappelen",
            "price": 3.49,
            "unit_price": "€3.49/2kg",
            "store": "delhaize",
        },
    ],
    "potato": [
        {"name": "AH Potatoes", "price": 2.99, "unit_price": "€1.50/kg", "store": "ah"},
        {
            "name": "Colruyt Aardappelen",
            "price": 2.69,
            "unit_price": "€1.35/kg",
            "store": "colruyt",
        },
    ],
    "carrot": [
        {"name": "AH Wortelen", "price": 1.29, "unit_price": "€1.29/kg", "store": "ah"},
        {"name": "Delhaize Wortelen", "price": 1.49, "unit_price": "€1.49/kg", "store": "delhaize"},
    ],
    "broccoli": [
        {"name": "AH Broccoli", "price": 1.99, "unit_price": "€3.98/kg", "store": "ah"},
        {"name": "Colruyt Broccoli", "price": 1.79, "unit_price": "€3.58/kg", "store": "colruyt"},
    ],
    "zucchini": [
        {"name": "AH Courgette", "price": 1.49, "unit_price": "€2.98/kg", "store": "ah"},
        {
            "name": "Delhaize Courgette",
            "price": 1.69,
            "unit_price": "€3.38/kg",
            "store": "delhaize",
        },
    ],
    "cucumber": [
        {"name": "AH Komkommer", "price": 0.89, "unit_price": "€0.89/stuk", "store": "ah"},
        {
            "name": "Colruyt Komkommer",
            "price": 0.79,
            "unit_price": "€0.79/stuk",
            "store": "colruyt",
        },
    ],
    "spinach": [
        {"name": "AH Spinazie", "price": 1.99, "unit_price": "€9.95/kg", "store": "ah"},
        {
            "name": "Delhaize Spinazie",
            "price": 2.29,
            "unit_price": "€11.45/kg",
            "store": "delhaize",
        },
    ],
    "mushrooms": [
        {"name": "AH Champignons", "price": 1.79, "unit_price": "€7.16/kg", "store": "ah"},
        {
            "name": "Colruyt Champignons",
            "price": 1.59,
            "unit_price": "€6.36/kg",
            "store": "colruyt",
        },
    ],
    "asparagus": [
        {"name": "AH Asperges", "price": 4.99, "unit_price": "€9.98/kg", "store": "ah"},
        {
            "name": "Delhaize Asperges",
            "price": 5.49,
            "unit_price": "€10.98/kg",
            "store": "delhaize",
        },
    ],
    "celery": [
        {"name": "AH Selder", "price": 1.29, "unit_price": "€1.29/stuk", "store": "ah"},
        {"name": "Colruyt Selder", "price": 1.19, "unit_price": "€1.19/stuk", "store": "colruyt"},
    ],
    "peas": [
        {"name": "AH Doperwten", "price": 1.49, "unit_price": "€2.98/kg", "store": "ah"},
        {"name": "Delhaize Erwten", "price": 1.69, "unit_price": "€3.38/kg", "store": "delhaize"},
    ],
    "cabbage": [
        {"name": "AH Witte Kool", "price": 1.49, "unit_price": "€0.99/kg", "store": "ah"},
        {"name": "Colruyt Kool", "price": 1.29, "unit_price": "€0.86/kg", "store": "colruyt"},
    ],
    "leek": [
        {"name": "AH Prei", "price": 1.49, "unit_price": "€2.98/kg", "store": "ah"},
        {"name": "Delhaize Prei", "price": 1.69, "unit_price": "€3.38/kg", "store": "delhaize"},
    ],
    "corn": [
        {"name": "AH Mais", "price": 1.29, "unit_price": "€4.30/kg", "store": "ah"},
        {"name": "Colruyt Mais", "price": 1.19, "unit_price": "€3.97/kg", "store": "colruyt"},
    ],
    "cauliflower": [
        {"name": "AH Bloemkool", "price": 2.49, "unit_price": "€2.49/stuk", "store": "ah"},
        {
            "name": "Delhaize Bloemkool",
            "price": 2.79,
            "unit_price": "€2.79/stuk",
            "store": "delhaize",
        },
    ],
    "green beans": [
        {"name": "AH Sperziebonen", "price": 2.49, "unit_price": "€4.98/kg", "store": "ah"},
        {"name": "Colruyt Boontjes", "price": 2.29, "unit_price": "€4.58/kg", "store": "colruyt"},
    ],
    "avocado": [
        {"name": "AH Avocado", "price": 1.49, "unit_price": "€1.49/stuk", "store": "ah"},
        {
            "name": "Delhaize Avocado",
            "price": 1.69,
            "unit_price": "€1.69/stuk",
            "store": "delhaize",
        },
    ],
    # ==================== DAIRY ====================
    "melk": [
        {"name": "AH Volle Melk", "price": 1.29, "unit_price": "€1.29/L", "store": "ah"},
        {"name": "Delhaize Melk", "price": 1.39, "unit_price": "€1.39/L", "store": "delhaize"},
    ],
    "milk": [
        {"name": "AH Milk", "price": 1.29, "unit_price": "€1.29/L", "store": "ah"},
        {"name": "Colruyt Melk", "price": 1.19, "unit_price": "€1.19/L", "store": "colruyt"},
    ],
    "kaas": [
        {"name": "AH Gouda Kaas", "price": 3.99, "unit_price": "€15.96/kg", "store": "ah"},
        {
            "name": "Delhaize Goudse Kaas",
            "price": 4.49,
            "unit_price": "€17.96/kg",
            "store": "delhaize",
        },
    ],
    "cheese": [
        {"name": "AH Gouda Cheese", "price": 3.99, "unit_price": "€15.96/kg", "store": "ah"},
        {"name": "Delhaize Cheese", "price": 4.29, "unit_price": "€17.16/kg", "store": "delhaize"},
    ],
    "eieren": [
        {"name": "AH Eieren (10st)", "price": 2.89, "unit_price": "€0.29/stuk", "store": "ah"},
        {
            "name": "Delhaize Eieren (10st)",
            "price": 3.19,
            "unit_price": "€0.32/stuk",
            "store": "delhaize",
        },
    ],
    "eggs": [
        {"name": "AH Eggs (10pc)", "price": 2.89, "unit_price": "€0.29/pc", "store": "ah"},
        {
            "name": "Colruyt Eieren (10st)",
            "price": 2.69,
            "unit_price": "€0.27/pc",
            "store": "colruyt",
        },
    ],
    "butter": [
        {"name": "AH Roomboter", "price": 2.49, "unit_price": "€9.96/kg", "store": "ah"},
        {"name": "Delhaize Boter", "price": 2.79, "unit_price": "€11.16/kg", "store": "delhaize"},
    ],
    "cream": [
        {"name": "AH Slagroom", "price": 1.49, "unit_price": "€5.96/L", "store": "ah"},
        {"name": "Colruyt Room", "price": 1.39, "unit_price": "€5.56/L", "store": "colruyt"},
    ],
    "sour cream": [
        {"name": "AH Zure Room", "price": 1.29, "unit_price": "€6.45/L", "store": "ah"},
        {"name": "Delhaize Zure Room", "price": 1.49, "unit_price": "€7.45/L", "store": "delhaize"},
    ],
    "yogurt": [
        {"name": "AH Yoghurt", "price": 1.29, "unit_price": "€2.58/kg", "store": "ah"},
        {"name": "Colruyt Yoghurt", "price": 1.19, "unit_price": "€2.38/kg", "store": "colruyt"},
    ],
    "mozzarella": [
        {"name": "AH Mozzarella", "price": 1.99, "unit_price": "€15.92/kg", "store": "ah"},
        {
            "name": "Delhaize Mozzarella",
            "price": 2.29,
            "unit_price": "€18.32/kg",
            "store": "delhaize",
        },
    ],
    "parmesan": [
        {"name": "AH Parmezaan", "price": 3.99, "unit_price": "€39.90/kg", "store": "ah"},
        {
            "name": "Delhaize Parmezaan",
            "price": 4.49,
            "unit_price": "€44.90/kg",
            "store": "delhaize",
        },
    ],
    "feta cheese": [
        {"name": "AH Feta", "price": 2.49, "unit_price": "€12.45/kg", "store": "ah"},
        {"name": "Colruyt Feta", "price": 2.29, "unit_price": "€11.45/kg", "store": "colruyt"},
    ],
    "ricotta": [
        {"name": "AH Ricotta", "price": 2.29, "unit_price": "€9.16/kg", "store": "ah"},
        {"name": "Delhaize Ricotta", "price": 2.49, "unit_price": "€9.96/kg", "store": "delhaize"},
    ],
    # ==================== GRAINS & CARBS ====================
    "pasta": [
        {"name": "AH Spaghetti", "price": 1.29, "unit_price": "€2.58/kg", "store": "ah"},
        {"name": "Delhaize Pasta", "price": 1.49, "unit_price": "€2.98/kg", "store": "delhaize"},
    ],
    "noodles": [
        {"name": "AH Noedels", "price": 1.49, "unit_price": "€2.98/kg", "store": "ah"},
        {"name": "Colruyt Noedels", "price": 1.29, "unit_price": "€2.58/kg", "store": "colruyt"},
    ],
    "rijst": [
        {"name": "AH Rijst", "price": 2.19, "unit_price": "€2.19/kg", "store": "ah"},
        {
            "name": "Delhaize Basmati Rijst",
            "price": 2.49,
            "unit_price": "€2.49/kg",
            "store": "delhaize",
        },
    ],
    "rice": [
        {"name": "AH Rice", "price": 2.19, "unit_price": "€2.19/kg", "store": "ah"},
        {"name": "Colruyt Rijst", "price": 1.99, "unit_price": "€1.99/kg", "store": "colruyt"},
    ],
    "brood": [
        {"name": "AH Volkoren Brood", "price": 1.79, "unit_price": "€1.79/800g", "store": "ah"},
        {"name": "Delhaize Brood", "price": 1.99, "unit_price": "€1.99/800g", "store": "delhaize"},
    ],
    "bread": [
        {"name": "AH Whole Wheat Bread", "price": 1.79, "unit_price": "€2.24/kg", "store": "ah"},
        {"name": "Delhaize Bread", "price": 1.89, "unit_price": "€2.36/kg", "store": "delhaize"},
    ],
    "flour": [
        {"name": "AH Bloem", "price": 0.89, "unit_price": "€0.89/kg", "store": "ah"},
        {"name": "Colruyt Bloem", "price": 0.79, "unit_price": "€0.79/kg", "store": "colruyt"},
    ],
    "breadcrumbs": [
        {"name": "AH Paneermeel", "price": 1.29, "unit_price": "€2.58/kg", "store": "ah"},
        {
            "name": "Delhaize Paneermeel",
            "price": 1.49,
            "unit_price": "€2.98/kg",
            "store": "delhaize",
        },
    ],
    "tortillas": [
        {"name": "AH Tortilla Wraps", "price": 1.99, "unit_price": "€1.99/8st", "store": "ah"},
        {"name": "Colruyt Tortillas", "price": 1.79, "unit_price": "€1.79/8st", "store": "colruyt"},
    ],
    "pita bread": [
        {"name": "AH Pitabroodjes", "price": 1.49, "unit_price": "€1.49/6st", "store": "ah"},
        {"name": "Delhaize Pita", "price": 1.69, "unit_price": "€1.69/6st", "store": "delhaize"},
    ],
    "couscous": [
        {"name": "AH Couscous", "price": 1.79, "unit_price": "€3.58/kg", "store": "ah"},
        {"name": "Colruyt Couscous", "price": 1.59, "unit_price": "€3.18/kg", "store": "colruyt"},
    ],
    "quinoa": [
        {"name": "AH Quinoa", "price": 3.49, "unit_price": "€6.98/kg", "store": "ah"},
        {"name": "Delhaize Quinoa", "price": 3.99, "unit_price": "€7.98/kg", "store": "delhaize"},
    ],
    "oats": [
        {"name": "AH Havermout", "price": 1.29, "unit_price": "€2.58/kg", "store": "ah"},
        {"name": "Colruyt Havermout", "price": 1.19, "unit_price": "€2.38/kg", "store": "colruyt"},
    ],
    "croutons": [
        {"name": "AH Croutons", "price": 1.49, "unit_price": "€7.45/kg", "store": "ah"},
        {"name": "Delhaize Croutons", "price": 1.69, "unit_price": "€8.45/kg", "store": "delhaize"},
    ],
    "granola": [
        {"name": "AH Granola", "price": 2.99, "unit_price": "€5.98/kg", "store": "ah"},
        {"name": "Colruyt Granola", "price": 2.79, "unit_price": "€5.58/kg", "store": "colruyt"},
    ],
    # ==================== OILS & CONDIMENTS ====================
    "olijfolie": [
        {"name": "AH Olijfolie", "price": 5.99, "unit_price": "€5.99/500ml", "store": "ah"},
        {
            "name": "Delhaize Extra Vergine",
            "price": 6.49,
            "unit_price": "€6.49/500ml",
            "store": "delhaize",
        },
    ],
    "olive oil": [
        {"name": "AH Olive Oil", "price": 5.99, "unit_price": "€11.98/L", "store": "ah"},
        {"name": "Colruyt Olijfolie", "price": 5.79, "unit_price": "€11.58/L", "store": "colruyt"},
    ],
    "oil": [
        {"name": "AH Zonnebloemolie", "price": 2.49, "unit_price": "€2.49/L", "store": "ah"},
        {
            "name": "Colruyt Zonnebloemolie",
            "price": 2.29,
            "unit_price": "€2.29/L",
            "store": "colruyt",
        },
    ],
    "soy sauce": [
        {"name": "AH Sojasaus", "price": 1.99, "unit_price": "€6.63/L", "store": "ah"},
        {"name": "Delhaize Sojasaus", "price": 2.29, "unit_price": "€7.63/L", "store": "delhaize"},
    ],
    "vinegar": [
        {"name": "AH Wijnazijn", "price": 1.29, "unit_price": "€2.58/L", "store": "ah"},
        {"name": "Colruyt Azijn", "price": 1.19, "unit_price": "€2.38/L", "store": "colruyt"},
    ],
    "balsamic vinegar": [
        {"name": "AH Balsamico", "price": 2.49, "unit_price": "€9.96/L", "store": "ah"},
        {
            "name": "Delhaize Balsamico",
            "price": 2.79,
            "unit_price": "€11.16/L",
            "store": "delhaize",
        },
    ],
    "mustard": [
        {"name": "AH Mosterd", "price": 1.49, "unit_price": "€4.97/kg", "store": "ah"},
        {"name": "Colruyt Mosterd", "price": 1.29, "unit_price": "€4.30/kg", "store": "colruyt"},
    ],
    "mayo": [
        {"name": "AH Mayonaise", "price": 2.29, "unit_price": "€4.58/kg", "store": "ah"},
        {
            "name": "Delhaize Mayonaise",
            "price": 2.49,
            "unit_price": "€4.98/kg",
            "store": "delhaize",
        },
    ],
    "mayonnaise": [
        {"name": "AH Mayonaise", "price": 2.29, "unit_price": "€4.58/kg", "store": "ah"},
        {"name": "Colruyt Mayonaise", "price": 2.19, "unit_price": "€4.38/kg", "store": "colruyt"},
    ],
    "honey": [
        {"name": "AH Honing", "price": 3.49, "unit_price": "€6.98/kg", "store": "ah"},
        {"name": "Delhaize Honing", "price": 3.99, "unit_price": "€7.98/kg", "store": "delhaize"},
    ],
    "lemon": [
        {"name": "AH Citroenen", "price": 0.99, "unit_price": "€0.33/stuk", "store": "ah"},
        {
            "name": "Colruyt Citroenen",
            "price": 0.89,
            "unit_price": "€0.30/stuk",
            "store": "colruyt",
        },
    ],
    "lime": [
        {"name": "AH Limoenen", "price": 1.29, "unit_price": "€0.43/stuk", "store": "ah"},
        {
            "name": "Delhaize Limoenen",
            "price": 1.49,
            "unit_price": "€0.50/stuk",
            "store": "delhaize",
        },
    ],
    # ==================== SAUCES & PREPARED ====================
    "bbq sauce": [
        {"name": "AH BBQ Saus", "price": 1.99, "unit_price": "€3.98/L", "store": "ah"},
        {"name": "Colruyt BBQ Saus", "price": 1.79, "unit_price": "€3.58/L", "store": "colruyt"},
    ],
    "salsa": [
        {"name": "AH Salsa", "price": 2.29, "unit_price": "€5.73/kg", "store": "ah"},
        {"name": "Delhaize Salsa", "price": 2.49, "unit_price": "€6.23/kg", "store": "delhaize"},
    ],
    "teriyaki sauce": [
        {"name": "AH Teriyaki Saus", "price": 2.49, "unit_price": "€8.30/L", "store": "ah"},
        {"name": "Colruyt Teriyaki", "price": 2.29, "unit_price": "€7.63/L", "store": "colruyt"},
    ],
    "pesto": [
        {"name": "AH Pesto", "price": 2.49, "unit_price": "€12.45/kg", "store": "ah"},
        {"name": "Delhaize Pesto", "price": 2.79, "unit_price": "€13.95/kg", "store": "delhaize"},
    ],
    "tzatziki": [
        {"name": "AH Tzatziki", "price": 1.99, "unit_price": "€7.96/kg", "store": "ah"},
        {"name": "Colruyt Tzatziki", "price": 1.79, "unit_price": "€7.16/kg", "store": "colruyt"},
    ],
    "caesar dressing": [
        {"name": "AH Caesar Dressing", "price": 2.29, "unit_price": "€9.16/L", "store": "ah"},
        {"name": "Delhaize Caesar", "price": 2.49, "unit_price": "€9.96/L", "store": "delhaize"},
    ],
    "hummus": [
        {"name": "AH Hummus", "price": 1.99, "unit_price": "€9.95/kg", "store": "ah"},
        {"name": "Colruyt Hummus", "price": 1.79, "unit_price": "€8.95/kg", "store": "colruyt"},
    ],
    "peanut butter": [
        {"name": "AH Pindakaas", "price": 2.49, "unit_price": "€4.98/kg", "store": "ah"},
        {
            "name": "Delhaize Pindakaas",
            "price": 2.79,
            "unit_price": "€5.58/kg",
            "store": "delhaize",
        },
    ],
    "coconut milk": [
        {"name": "AH Kokosmelk", "price": 1.49, "unit_price": "€3.73/L", "store": "ah"},
        {"name": "Colruyt Kokosmelk", "price": 1.39, "unit_price": "€3.48/L", "store": "colruyt"},
    ],
    "chicken broth": [
        {"name": "AH Kippenbouillon", "price": 1.29, "unit_price": "€1.29/L", "store": "ah"},
        {"name": "Delhaize Bouillon", "price": 1.49, "unit_price": "€1.49/L", "store": "delhaize"},
    ],
    "white wine": [
        {"name": "AH Kookwijn Wit", "price": 2.99, "unit_price": "€5.98/L", "store": "ah"},
        {"name": "Colruyt Kookwijn", "price": 2.79, "unit_price": "€5.58/L", "store": "colruyt"},
    ],
    # ==================== HERBS & SPICES ====================
    "curry powder": [
        {"name": "AH Kerrie", "price": 1.49, "unit_price": "€29.80/kg", "store": "ah"},
        {"name": "Delhaize Curry", "price": 1.69, "unit_price": "€33.80/kg", "store": "delhaize"},
    ],
    "cumin": [
        {"name": "AH Komijn", "price": 1.29, "unit_price": "€25.80/kg", "store": "ah"},
        {"name": "Colruyt Komijn", "price": 1.19, "unit_price": "€23.80/kg", "store": "colruyt"},
    ],
    "herbs": [
        {"name": "AH Italiaanse Kruiden", "price": 1.29, "unit_price": "€64.50/kg", "store": "ah"},
        {"name": "Delhaize Kruiden", "price": 1.49, "unit_price": "€74.50/kg", "store": "delhaize"},
    ],
    "oregano": [
        {"name": "AH Oregano", "price": 1.19, "unit_price": "€59.50/kg", "store": "ah"},
        {"name": "Colruyt Oregano", "price": 1.09, "unit_price": "€54.50/kg", "store": "colruyt"},
    ],
    "basil": [
        {"name": "AH Verse Basilicum", "price": 1.49, "unit_price": "€1.49/pot", "store": "ah"},
        {
            "name": "Delhaize Basilicum",
            "price": 1.69,
            "unit_price": "€1.69/pot",
            "store": "delhaize",
        },
    ],
    "parsley": [
        {"name": "AH Peterselie", "price": 0.99, "unit_price": "€0.99/bos", "store": "ah"},
        {
            "name": "Colruyt Peterselie",
            "price": 0.89,
            "unit_price": "€0.89/bos",
            "store": "colruyt",
        },
    ],
    "dill": [
        {"name": "AH Dille", "price": 0.99, "unit_price": "€0.99/bos", "store": "ah"},
        {"name": "Delhaize Dille", "price": 1.19, "unit_price": "€1.19/bos", "store": "delhaize"},
    ],
    "ginger": [
        {"name": "AH Gember", "price": 0.99, "unit_price": "€4.95/kg", "store": "ah"},
        {"name": "Colruyt Gember", "price": 0.89, "unit_price": "€4.45/kg", "store": "colruyt"},
    ],
    "cinnamon": [
        {"name": "AH Kaneel", "price": 1.29, "unit_price": "€25.80/kg", "store": "ah"},
        {"name": "Delhaize Kaneel", "price": 1.49, "unit_price": "€29.80/kg", "store": "delhaize"},
    ],
    "chili flakes": [
        {"name": "AH Chilivlokken", "price": 1.49, "unit_price": "€29.80/kg", "store": "ah"},
        {"name": "Colruyt Chili", "price": 1.29, "unit_price": "€25.80/kg", "store": "colruyt"},
    ],
    "sesame seeds": [
        {"name": "AH Sesamzaad", "price": 1.49, "unit_price": "€7.45/kg", "store": "ah"},
        {"name": "Delhaize Sesam", "price": 1.69, "unit_price": "€8.45/kg", "store": "delhaize"},
    ],
    "capers": [
        {"name": "AH Kappertjes", "price": 1.99, "unit_price": "€19.90/kg", "store": "ah"},
        {
            "name": "Colruyt Kappertjes",
            "price": 1.79,
            "unit_price": "€17.90/kg",
            "store": "colruyt",
        },
    ],
    # ==================== CANNED & LEGUMES ====================
    "beans": [
        {"name": "AH Bonen", "price": 1.09, "unit_price": "€2.73/kg", "store": "ah"},
        {"name": "Colruyt Bonen", "price": 0.99, "unit_price": "€2.48/kg", "store": "colruyt"},
    ],
    "kidney beans": [
        {"name": "AH Kidneybonen", "price": 1.19, "unit_price": "€2.98/kg", "store": "ah"},
        {
            "name": "Delhaize Kidneybonen",
            "price": 1.29,
            "unit_price": "€3.23/kg",
            "store": "delhaize",
        },
    ],
    "black beans": [
        {"name": "AH Zwarte Bonen", "price": 1.29, "unit_price": "€3.23/kg", "store": "ah"},
        {
            "name": "Colruyt Zwarte Bonen",
            "price": 1.19,
            "unit_price": "€2.98/kg",
            "store": "colruyt",
        },
    ],
    "lentils": [
        {"name": "AH Linzen", "price": 1.49, "unit_price": "€2.98/kg", "store": "ah"},
        {"name": "Delhaize Linzen", "price": 1.69, "unit_price": "€3.38/kg", "store": "delhaize"},
    ],
    "olives": [
        {"name": "AH Olijven", "price": 2.29, "unit_price": "€7.63/kg", "store": "ah"},
        {"name": "Colruyt Olijven", "price": 2.09, "unit_price": "€6.97/kg", "store": "colruyt"},
    ],
    # ==================== FRUITS ====================
    "banana": [
        {"name": "AH Bananen", "price": 1.49, "unit_price": "€1.49/kg", "store": "ah"},
        {"name": "Colruyt Bananen", "price": 1.39, "unit_price": "€1.39/kg", "store": "colruyt"},
    ],
    "blueberries": [
        {"name": "AH Bosbessen", "price": 2.99, "unit_price": "€19.93/kg", "store": "ah"},
        {
            "name": "Delhaize Bosbessen",
            "price": 3.29,
            "unit_price": "€21.93/kg",
            "store": "delhaize",
        },
    ],
    "strawberries": [
        {"name": "AH Aardbeien", "price": 2.99, "unit_price": "€7.48/kg", "store": "ah"},
        {"name": "Colruyt Aardbeien", "price": 2.79, "unit_price": "€6.98/kg", "store": "colruyt"},
    ],
    "maple syrup": [
        {"name": "AH Ahornsiroop", "price": 4.99, "unit_price": "€19.96/L", "store": "ah"},
        {
            "name": "Delhaize Esdoornsiroop",
            "price": 5.49,
            "unit_price": "€21.96/L",
            "store": "delhaize",
        },
    ],
}


def get_mock_price(ingredient: str, store: str = None):
    """Get mock price for an ingredient."""
    ingredient_lower = ingredient.lower().strip()

    if ingredient_lower in MOCK_PRICES:
        products = MOCK_PRICES[ingredient_lower]

        if store:
            store_products = [p for p in products if p["store"] == store]
            return store_products[0] if store_products else None

        return min(products, key=lambda x: x["price"])

    return None


def get_all_mock_prices(ingredient: str):
    """Get all mock prices across stores."""
    ingredient_lower = ingredient.lower().strip()
    return MOCK_PRICES.get(ingredient_lower, [])
