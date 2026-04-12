from dotenv import load_dotenv
from model_utils import fetch_and_categorize_models, save_models_to_json

# Load environment variables from .env file
load_dotenv()


def list_and_categorize_models():
    """
    Fetch all available Gemini models and categorize them.
    Saves results to all_models.json.
    """
    models = fetch_and_categorize_models()

    if not models:
        print("Failed to fetch models. Exiting.")
        return

    # Save to all_models.json
    save_models_to_json(models)

    # --- Output the results ---
    for category, model_list in models.items():
        if not model_list:
            continue

        print(f"\n{'#' * len(category)}")
        print(category)
        print(f"{'#' * len(category)}")

        for model in model_list:
            print(f"  - Model ID: {model['id']}")
            print(f"    Name:     {model['display_name']}")
            if model.get("description"):
                # Truncate long descriptions
                desc = model["description"]
                if len(desc) > 60:
                    desc = desc[:60] + "..."
                print(f"    Desc:     {desc}")
            print(f"    Input:    {model['input_limit']} tokens")
            if model.get("output_limit"):
                print(f"    Output:   {model['output_limit']} tokens")
            print("-" * 30)


if __name__ == "__main__":
    list_and_categorize_models()
