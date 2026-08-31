import io

import requests
from PIL import Image


def validate_product_images(
    image_urls,
    timeout=3,
    max_images=1,
):
    """
    Validate product image URLs.

    Returns information about:
    - total image URLs
    - valid images
    - invalid/broken images
    - image dimensions
    - image formats
    """

    if not isinstance(image_urls, list):
        image_urls = []

    result = {
        "total": len(image_urls),
        "checked": 0,
        "valid": 0,
        "invalid": 0,
        "images": [],
    }

    for url in image_urls[:max_images]:

        result["checked"] += 1

        image_info = {
            "url": url,
            "valid": False,
            "width": None,
            "height": None,
            "format": None,
            "error": None,
        }

        try:
            response = requests.get(
                url,
                timeout=timeout,
                headers={
                    "User-Agent": "Mozilla/5.0"
                },
            )

            response.raise_for_status()

            image = Image.open(
                io.BytesIO(response.content)
            )

            image.verify()

            # Re-open after verify()
            image = Image.open(
                io.BytesIO(response.content)
            )

            image_info["valid"] = True
            image_info["width"] = image.width
            image_info["height"] = image.height
            image_info["format"] = image.format

            result["valid"] += 1

        except Exception as exc:

            result["invalid"] += 1
            image_info["error"] = str(exc)

        result["images"].append(image_info)

    return result