import chromadb
import json


class RecipeRAG:
    def __init__(self, recipes_path: str = "src/data/recipes.json"):
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection("recipes")
        self._load_and_index(recipes_path)

    def _load_and_index(self, path: str):
        with open(path, "r") as f:
            recipes = json.load(f)

        for i, recipe in enumerate(recipes):
            # Create searchable document text
            ingredients_str = ', '.join(recipe.get('ingredients', []))
            tags_str = ', '.join(recipe['tags']) if isinstance(recipe.get('tags'), list) else recipe.get('tags', '')
            doc = f"{recipe['name']}. Ingredients: {ingredients_str}. {tags_str}"

            # Convert lists to strings for ChromaDB metadata
            metadata = {}
            for key, value in recipe.items():
                if isinstance(value, list):
                    metadata[key] = ', '.join(str(v) for v in value)
                else:
                    metadata[key] = value

            self.collection.add(
                documents=[doc],
                ids=[str(i)],
                metadatas=[metadata]
            )

    def search(self, query: str, top_k: int = 10) -> list:
        """Search for recipes matching the query."""
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        return results["metadatas"][0] if results["metadatas"] else []

    def get_all(self) -> list:
        """Get all recipes (for small datasets)."""
        results = self.collection.get()
        return results["metadatas"] if results["metadatas"] else []
