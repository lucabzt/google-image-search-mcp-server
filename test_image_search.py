"""
Test script for the Google Image Search MCP Server.
This allows you to test the functionality without needing a full MCP client.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from image_search_mcp_server import search_images


def print_results(result_str: str):
    """Print the search results."""
    print("\n" + "="*80)
    print(result_str)
    print("="*80 + "\n")


def test_basic_search():
    """Test basic image search."""
    print("\n🧪 Test 1: Basic search for 'coffee'")
    result = search_images(q="coffee")
    print_results(result)


def test_filtered_search():
    """Test search with filters."""
    print("\n🧪 Test 2: Search for large photos of 'mountain sunset'")
    result = search_images(
        q="mountain sunset",
        img_size="large",
        img_type="photo"
    )
    print_results(result)


def test_color_search():
    """Test search with color filters."""
    print("\n🧪 Test 3: Search for blue clipart of 'ocean'")
    result = search_images(
        q="ocean",
        img_type="clipart",
        img_dominant_color="blue"
    )
    print_results(result)


def test_custom_query():
    """Allow user to input custom query."""
    print("\n🧪 Test 4: Custom query")
    query = input("Enter search query (or press Enter for 'cat'): ").strip()
    if not query:
        query = "cat"
    
    result = search_images(q=query)
    print_results(result)


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("GOOGLE IMAGE SEARCH MCP SERVER - TEST SUITE")
    print("="*80)
    
    # Check if environment variables are set
    if not os.getenv("GCS_DEVELOPER_KEY") or not os.getenv("GCS_CX"):
        print("\n⚠️  WARNING: Environment variables not set!")
        print("Please create a .env file with:")
        print("  GCS_DEVELOPER_KEY=your_api_key")
        print("  GCS_CX=your_cx_id")
        print("\nOr export them in your shell.")
        return
    
    print("\n✅ Environment variables detected")
    
    # Run tests
    try:
        test_basic_search()
        
        # Ask if user wants to continue with more tests
        if input("\nRun more tests? (y/n): ").lower() == 'y':
            test_filtered_search()
            test_color_search()
            test_custom_query()
        
        print("\n✅ Testing complete!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
