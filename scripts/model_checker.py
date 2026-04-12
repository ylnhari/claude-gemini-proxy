import json
import os

import google.genai
import google.genai.errors
from dotenv import load_dotenv

from model_utils import load_models_from_json, fetch_and_categorize_models

# Load environment variables
load_dotenv()

# Default values
DEFAULT_API_KEY = None  # Will use GEMINI_API_KEY from env
DEFAULT_TIMEOUT = 30
DEFAULT_TEST_PROMPT = "Say 'Hello, I am available' in one sentence."

# Configuration
API_KEY = os.getenv("GEMINI_API_KEY", DEFAULT_API_KEY)
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", DEFAULT_TIMEOUT))
TEST_PROMPT = os.getenv("TEST_PROMPT", DEFAULT_TEST_PROMPT)


def test_model_direct(model_name):
    """
    Test a model by sending a direct request to Gemini API.

    Args:
        model_name (str): Model ID to test (e.g., 'gemini-2.5-flash')

    Returns:
        str: Status ('available', 'unavailable', 'error', or specific error code)
    """
    if not API_KEY:
        print("❌ Error: GEMINI_API_KEY not set")
        return "error_no_api_key"

    try:
        print(f"Testing {model_name}...", end=" ", flush=True)

        # Create client and test with direct API call
        client = google.genai.Client(api_key=API_KEY)

        # Use the full model name for the API
        full_model_name = f"models/{model_name}"

        # Send a simple text generation request
        response = client.models.generate_content(model=full_model_name, contents=TEST_PROMPT)

        if response and response.text:
            print("✅ Available")
            return "available"
        else:
            print("⚠️  Empty Response")
            return "empty_response"

    except google.genai.errors.ClientError as e:
        error_msg = str(e).lower()
        status_code = getattr(e, "status_code", "")

        if (
            "429" in str(status_code)
            or "resource_exhausted" in error_msg
            or "quota" in error_msg
            or "rate" in error_msg
        ):
            print("⚠️  Rate Limited / Quota Exceeded (429)")
            return "rate_limited"
        elif "404" in str(status_code) or "not found" in error_msg:
            print("❌ Not Found (404)")
            return "not_found"
        elif "403" in str(status_code) or "permission" in error_msg or "forbidden" in error_msg:
            print("❌ Permission Denied (403)")
            return "permission_denied"
        elif "500" in str(status_code) or "internal" in error_msg:
            print("❌ Server Error (500)")
            return "server_error"
        else:
            print(f"❌ API Error: {status_code}")
            return f"api_error_{status_code}"

    except Exception as e:
        error_msg = str(e).lower()

        if "timeout" in error_msg:
            print("❌ Timeout")
            return "timeout"
        elif "connection" in error_msg:
            print("❌ Connection Error")
            return "connection_error"
        elif "not found" in error_msg or "404" in error_msg:
            print("❌ Not Found (404)")
            return "not_found"
        elif "permission" in error_msg or "forbidden" in error_msg or "403" in error_msg:
            print("❌ Permission Denied")
            return "permission_denied"
        elif "rate" in error_msg or "quota" in error_msg or "429" in error_msg:
            print("⚠️  Rate Limited")
            return "rate_limited"
        else:
            print(f"❌ Error: {type(e).__name__}")
            return f"error_{type(e).__name__}"


def get_models_to_test():
    """
    Get models to test from all_models.json or API.
    Includes both text-only and multimodal models.

    Returns:
        list: Model names to test
    """
    # First try to load from all_models.json
    models_data = load_models_from_json()

    if not models_data:
        # Fall back to fetching from API
        print("Fetching models from API (all_models.json not found)...")
        models_data = fetch_and_categorize_models()

    if not models_data:
        print("Error: Could not fetch models")
        return []

    # Extract both text-only and multimodal models
    models_to_test = []

    # Add text-only models
    text_models = models_data.get("Text-Only / Legacy Models", [])
    models_to_test.extend([model["id"] for model in text_models])

    # Add multimodal models
    multimodal_models = models_data.get("Multimodal Models (Text, Image, Video, Audio)", [])
    models_to_test.extend([model["id"] for model in multimodal_models])

    return models_to_test


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("GEMINI API MODEL CHECKER")
    print("=" * 60)
    print(f"\nTest Prompt: '{TEST_PROMPT}'")
    print(f"API Key: {'✓ Set' if API_KEY else '✗ Not Set'}")
    print("\n" + "=" * 60)

    models_to_test = get_models_to_test()

    if not models_to_test:
        print("Error: No models to test")
        return

    print(f"\nTesting {len(models_to_test)} models against Gemini API...\n")

    results = {}

    for model in models_to_test:
        status = test_model_direct(model)
        results[model] = status

    # Write results to model_checker_results.json
    with open("model_checker_results.json", "w") as f:
        json.dump(results, f, indent=4)

    # Display summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    available = sum(1 for v in results.values() if v == "available")
    rate_limited = sum(1 for v in results.values() if "rate_limited" in v)
    errors = len(results) - available - rate_limited

    print(f"\n✅ Available:     {available}")
    print(f"⚠️  Rate Limited:  {rate_limited}")
    print(f"❌ Errors:        {errors}")

    print("\n📄 Results saved to model_checker_results.json")
    print("\nDetailed Results:")
    print("-" * 60)

    for model, status in results.items():
        if status == "available":
            print(f"  ✅ {model:30} → {status}")
        elif "rate_limited" in status:
            print(f"  ⚠️  {model:30} → {status}")
        else:
            print(f"  ❌ {model:30} → {status}")


if __name__ == "__main__":
    main()
