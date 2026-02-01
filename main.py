#!/usr/bin/env python3
"""Search Unsplash for images using playwright-stealth."""

import argparse
from asyncio import run
from playwright.async_api import async_playwright
from playwright_stealth import Stealth


async def search_unsplash(keyword: str, count: int = 1) -> list[str]:
    """
    Search Unsplash for images and return original URLs.

    Args:
        keyword: Search keyword
        count: Number of results to return (default: 1)

    Returns:
        List of original image URLs
    """
    urls = []

    async with async_playwright() as p:
        stealth = Stealth()

        browser = await p.chromium.launch(
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
            ]
        )
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        # Apply stealth to context
        await stealth.apply_stealth_async(context)

        page = await context.new_page()

        # Navigate to Unsplash search
        search_url = f"https://unsplash.com/s/photos/{keyword}"

        # Wait for network to be idle after navigation
        try:
            await page.goto(search_url, wait_until="networkidle", timeout=30000)
        except Exception:
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)

        # Wait additional time for lazy-loaded images
        await page.wait_for_timeout(5000)

        # Try to get images - handle potential context destruction
        images = []
        try:
            # Wait for images to be present
            await page.wait_for_selector("img[srcset]", timeout=10000)
            images = await page.query_selector_all("img[srcset]")
        except Exception:
            # Fallback: try to get any images
            try:
                await page.wait_for_selector("img", timeout=5000)
                images = await page.query_selector_all("img")
            except Exception:
                pass

        # Filter images to only Unsplash images
        unsplash_images = []
        for img in images:
            try:
                src = await img.get_attribute("src")
                if src and ("unsplash.com" in src or "plus.unsplash.com" in src):
                    unsplash_images.append(img)
            except Exception:
                continue

        # Process images up to count
        for img in unsplash_images[:count]:
            try:
                srcset = await img.get_attribute("srcset")
                src = await img.get_attribute("src")

                if srcset:
                    # Get the highest quality URL from srcset (last entry usually)
                    urls_list = [url.split()[0] for url in srcset.split(",")]
                    if urls_list:
                        # Convert to original size URL by removing query params
                        original_url = urls_list[-1].split("?")[0]
                        # Add parameters for high quality
                        urls.append(f"{original_url}?q=80&w=2000&auto=format")
                elif src:
                    # Fallback to src if no srcset
                    original_url = src.split("?")[0]
                    urls.append(f"{original_url}?q=80&w=2000&auto=format")
            except Exception:
                continue

        await browser.close()

    return urls


def main():
    parser = argparse.ArgumentParser(
        description="Search Unsplash for images using playwright-stealth"
    )
    parser.add_argument("keyword", help="Search keyword for images")
    parser.add_argument(
        "-n",
        "--number",
        type=int,
        default=1,
        help="Number of results to return (default: 1)",
    )

    args = parser.parse_args()

    urls = run(search_unsplash(args.keyword, args.number))

    for url in urls:
        print(url)


if __name__ == "__main__":
    main()
