#!/usr/bin/env python3
"""Search Google Images for images using playwright-stealth."""

import argparse
from asyncio import run
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

try:
    import browser_cookie3
    HAS_COOKIE3 = True
except ImportError:
    HAS_COOKIE3 = False


def _get_google_cookies() -> list[dict]:
    if not HAS_COOKIE3:
        return []
    try:
        cj = browser_cookie3.chrome(domain_name='google.com')
        return [
            {
                'name': c.name,
                'value': c.value,
                'domain': c.domain,
                'path': c.path,
                'secure': bool(c.secure),
            }
            for c in cj
        ]
    except Exception:
        return []


async def search_google_images(keyword: str, count: int = 1) -> list[str]:
    urls = []

    async with async_playwright() as p:
        stealth = Stealth()

        browser = await p.chromium.launch(
            headless=True,
            args=['--disable-blink-features=AutomationControlled']
        )
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                       'AppleWebKit/537.36 (KHTML, like Gecko) '
                       'Chrome/131.0.0.0 Safari/537.36'
        )

        await stealth.apply_stealth_async(context)

        cookies = _get_google_cookies()
        if cookies:
            await context.add_cookies(cookies)

        page = await context.new_page()

        search_url = f"https://www.google.com/search?q={keyword}&tbm=isch"
        await page.goto(search_url, wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(2000)

        xpath_selector = (
            "xpath=//img[contains(@src, 'encrypted-tbn') "
            "and not(ancestor::span)]"
        )
        try:
            thumbnail_imgs = await page.query_selector_all(xpath_selector)
        except Exception:
            thumbnail_imgs = await page.query_selector_all(
                'img[src*="encrypted-tbn"]'
            )

        seen_urls = set()
        for img in thumbnail_imgs[:count * 10]:
            try:
                src = await img.get_attribute("src")
                if src and src not in seen_urls:
                    seen_urls.add(src)
                    urls.append(src)
                    if len(urls) >= count:
                        break
            except Exception:
                continue

        await browser.close()

    return urls[:count]


def main():
    parser = argparse.ArgumentParser(
        description="Search Google Images for images using playwright-stealth"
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
    urls = run(search_google_images(args.keyword, args.number))

    for url in urls:
        print(url)


if __name__ == "__main__":
    main()
