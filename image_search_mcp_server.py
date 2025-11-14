"""
MCP Server for Google Image Search with parallel image info and alt text retrieval.

This server provides a tool that searches for images using Google Custom Search API
and retrieves image dimensions and alt text in parallel using threading.
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional, List, Dict, Any
from io import BytesIO

import requests
import imagesize
from google_images_search import GoogleImagesSearch
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP(
    name="google-image-search",
    instructions="Provides advanced Google Image Search with parallel image info retrieval"
)

# Initialize Google Images Search
gis = GoogleImagesSearch(
    os.getenv("GCS_DEVELOPER_KEY"),
    os.getenv("GCS_CX"),
    validate_images=False
)


def get_image_info_fast(url: str) -> Dict[str, Any]:
    """
    Get image dimensions by reading only the header.
    
    Args:
        url: Direct URL to the image
        
    Returns:
        Dict with width, height, and aspect_ratio (or -1 for dimensions on error)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://www.google.com/',
        }

        response = requests.get(url, stream=True, headers=headers, timeout=10)
        response.raise_for_status()

        # Read only first 24KB (enough for most image headers)
        header = response.raw.read(24576)

        # Get dimensions from header
        width, height = imagesize.get(BytesIO(header))

        return {
            'width': width,
            'height': height,
            'aspect_ratio': width / height if height and height > 0 else None
        }
    except Exception as e:
        # Return -1 for both dimensions on error
        return {
            'width': -1,
            'height': -1,
            'aspect_ratio': None
        }


def get_image_alt_text(image_url: str, referrer_url: str) -> Optional[str]:
    """
    Extract alt text for an image from its referrer page.
    
    Args:
        image_url: Direct URL to the image
        referrer_url: URL of the page containing the image
        
    Returns:
        Alt text string if found, None otherwise
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(referrer_url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # Normalize the image URL for comparison
        image_url_normalized = image_url.strip()

        # Find all img tags
        for img in soup.find_all('img'):
            src = img.get('src', '')

            # Handle relative URLs
            if src:
                absolute_src = urljoin(referrer_url, src)

                # Check if this is our image
                if absolute_src == image_url_normalized or src == image_url_normalized:
                    alt_text = img.get('alt', '')
                    # Return alt text only if it's not empty
                    return alt_text if alt_text else None

        return None

    except Exception:
        return None


def process_single_image(image_url: str, referrer_url: str) -> Optional[Dict[str, Any]]:
    """
    Process a single image: retrieve dimensions and alt text in parallel.
    
    Args:
        image_url: Direct URL to the image
        referrer_url: URL of the page containing the image
        
    Returns:
        Dict with image info or None if image should be discarded
    """
    # Create a thread pool for parallel fetching
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit both tasks
        future_dimensions = executor.submit(get_image_info_fast, image_url)
        future_alt = executor.submit(get_image_alt_text, image_url, referrer_url)
        
        # Wait for both to complete
        dimensions = future_dimensions.result()
        alt_text = future_alt.result()
    
    # Discard images with invalid dimensions
    if dimensions['width'] == -1 or dimensions['height'] == -1:
        return None
    
    # Build result dict
    result = {
        'image_url': image_url,
        'referrer_url': referrer_url,
        'width': dimensions['width'],
        'height': dimensions['height']
    }
    
    # Only add alt_text if it was found
    if alt_text:
        result['alt_text'] = alt_text
    
    return result


@mcp.tool()
def search_images(
    q: str,
    img_type: Optional[str] = None,
    img_size: Optional[str] = None,
    img_dominant_color: Optional[str] = None,
    img_color_type: Optional[str] = None
) -> str:
    """
    Search for images using Google Custom Search API and retrieve image information in parallel.
    
    Args:
        q: Search query string (required)
        img_type: Optional image type filter - one of: clipart, face, lineart, stock, photo, animated, imgTypeUndefined
        img_size: Optional image size filter - one of: huge, icon, large, medium, small, xlarge, xxlarge, imgSizeUndefined
        img_dominant_color: Optional dominant color filter - one of: black, blue, brown, gray, green, orange, pink, purple, red, teal, white, yellow, imgDominantColorUndefined
        img_color_type: Optional color type filter - one of: color, gray, mono, trans, imgColorTypeUndefined
        
    Returns:
        Formatted string with image results including dimensions and optional alt text
    """
    # Build search parameters
    params = {
        'q': q,
        'num': 15,
    }
    
    # Add optional parameters if provided
    if img_type and img_type != 'imgTypeUndefined':
        params['imgType'] = img_type
    if img_size and img_size != 'imgSizeUndefined':
        params['imgSize'] = img_size
    if img_dominant_color and img_dominant_color != 'imgDominantColorUndefined':
        params['imgDominantColor'] = img_dominant_color
    if img_color_type and img_color_type != 'imgColorTypeUndefined':
        params['imgColorType'] = img_color_type
    
    # Perform the search
    try:
        search_start = time.time()
        gis.search(search_params=params)
        search_end = time.time()
        
        search_results = gis.results()
        
        if not search_results:
            return "Image Search currently not available"
        
        # Process all images in parallel
        results = []
        with ThreadPoolExecutor(max_workers=15) as executor:
            # Submit all image processing tasks
            future_to_image = {
                executor.submit(process_single_image, image.url, image.referrer_url): image
                for image in search_results
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_image):
                try:
                    result = future.result()
                    if result is not None:  # Only add valid results
                        results.append(result)
                except Exception:
                    # Skip images that fail to process
                    continue
        
        process_end = time.time()
        
        # Check if we got any valid results
        if not results:
            return "Image Search currently not available"
        
        # Format results as a readable string
        output = []
        output.append(f"Image Search Results for: '{q}'")
        print(f"Found {len(search_results)} images, {len(results)} valid")
        print(f"Search time: {round(search_end - search_start, 2)}s")
        print(f"Processing time: {round(process_end - search_end, 2)}s")
        print(f"Total time: {round(process_end - search_start, 2)}s")
        print("\n" + "="*80 + "\n")
        
        for idx, img in enumerate(results, 1):
            output.append(f"Image {idx}:")
            output.append(f"  URL: {img['image_url']}")
            output.append(f"  Referrer: {img['referrer_url']}")
            output.append(f"  Dimensions: {img['width']}x{img['height']}")
            if 'alt_text' in img:
                output.append(f"  Alt text: {img['alt_text']}")
            output.append("")  # Empty line between images
        
        return "\n".join(output)
        
    except Exception:
        return "Image Search currently not available"


# Entry point for running the server
if __name__ == "__main__":
    # Run with stdio transport (default for MCP)
    mcp.run()
