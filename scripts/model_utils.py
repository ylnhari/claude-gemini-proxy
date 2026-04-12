"""
Shared utility functions for model management.

This module provides common functions for fetching, categorizing, and managing
Gemini models to avoid code duplication across scripts.
"""

import os
import json
import google.genai
from pathlib import Path


def categorize_model(model_obj):
    """
    Categorize a single model based on its capabilities.
    Compatible with google.genai API (uses supported_actions).

    Args:
        model_obj: A genai model object

    Returns:
        tuple: (category_name, model_info_dict)
    """
    # Extract model name safely
    model_name = getattr(model_obj, "name", "unknown")
    if isinstance(model_name, str) and model_name.startswith("models/"):
        model_id = model_name.replace("models/", "")
    else:
        model_id = str(model_name)

    # Get supported actions (new API) or methods (old API)
    supported_actions = getattr(model_obj, "supported_actions", [])
    if not supported_actions:
        supported_actions = getattr(model_obj, "supported_generation_methods", [])

    # Convert supported_actions to lowercase for comparison
    actions_lower = [str(a).lower() for a in supported_actions]

    # Build model info with safe attribute access
    model_info = {
        "id": model_id,
        "display_name": getattr(model_obj, "display_name", model_id),
        "description": getattr(model_obj, "description", ""),
        "input_limit": getattr(model_obj, "input_token_limit", 0) or 0,
        "output_limit": getattr(model_obj, "output_token_limit", 0) or 0,
        "actions": supported_actions,
    }

    # CATEGORIZATION LOGIC
    # Check for embedding capability
    if any("embed" in action for action in actions_lower):
        category = "Embedding Models (For RAG/Search)"
    # Check for generation capability
    elif any("generatecontent" in action or "generate" in action for action in actions_lower):
        # Check if multimodal based on model name or description
        is_multimodal = (
            "1.5" in model_id
            or "3" in model_id
            or "vision" in model_id.lower()
            or "multimodal" in str(getattr(model_obj, "description", "")).lower()
        )
        if is_multimodal:
            category = "Multimodal Models (Text, Image, Video, Audio)"
        else:
            category = "Text-Only / Legacy Models"
    else:
        category = "Specialized Models (AQA/Experimental)"

    return category, model_info


def fetch_and_categorize_models(api_key=None):
    """
    Fetch all available Gemini models from the API and categorize them.
    Compatible with google.genai API.

    Args:
        api_key (str): Google Gemini API key. If None, tries to load from env.

    Returns:
        dict: Categorized models or None if error
    """
    if api_key is None:
        api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env file.")
        return None

    categories = {
        "Multimodal Models (Text, Image, Video, Audio)": [],
        "Text-Only / Legacy Models": [],
        "Embedding Models (For RAG/Search)": [],
        "Specialized Models (AQA/Experimental)": [],
    }

    try:
        client = google.genai.Client(api_key=api_key)

        # Fetch models - handle both old and new API
        try:
            available_models = client.models.list()
        except AttributeError:
            # Fallback for different API structure
            available_models = client.list_models()

        for model in available_models:
            try:
                category, model_info = categorize_model(model)
                categories[category].append(model_info)
            except Exception as e:
                print(f"Warning: Could not categorize model: {e}")
                continue

        return categories

    except Exception as e:
        print(f"An error occurred fetching models: {e}")
        import traceback

        traceback.print_exc()
        return None


def load_models_from_json(json_path=None):
    """
    Load models from a cached JSON file.

    Args:
        json_path (str or Path): Path to the JSON file. If None, looks for
                                all_models.json in the parent directory.

    Returns:
        dict: Categorized models or None if file not found
    """
    if json_path is None:
        json_path = Path(__file__).parent.parent / "all_models.json"
    else:
        json_path = Path(json_path)

    if json_path.exists():
        try:
            with open(json_path, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load from {json_path}: {e}")

    return None


def save_models_to_json(models, output_path="all_models.json"):
    """
    Save categorized models to a JSON file.

    Args:
        models (dict): Categorized models to save
        output_path (str): Path to save the JSON file
    """
    with open(output_path, "w") as f:
        json.dump(models, f, indent=4)
