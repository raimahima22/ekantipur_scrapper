import asyncio
import json
from playwright.async_api import async_playwright

OUTPUT_FILE = "output.json"
BASE_URL = "https://ekantipur.com"


async def scrape():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto(BASE_URL, timeout=60000)

    
        # Task 1: Entertainment News
        
        # Navigate to "मनोरञ्जन" section
        await page.click("text=मनोरञ्जन")
        await page.wait_for_load_state("networkidle")

        articles = await page.query_selector_all("article")
        articles = articles[:5]
        entertainment_news = []

        for article in articles:
            # Title
            title_el = await article.query_selector("h2, h3")
            title = (await title_el.inner_text()) if title_el else None

            # Image URL
            img_el = await article.query_selector("img")
            image_url = await img_el.get_attribute("src") if img_el else None
            if image_url and image_url.startswith("/"):
                image_url = BASE_URL + image_url

            # Category
            category_el = await article.query_selector("a[rel='category tag'], .category")
            category = (await category_el.inner_text()) if category_el else "मनोरञ्जन"

            # Author
            author_el = await article.query_selector(".author, .byline")
            author = (await author_el.inner_text()) if author_el else None

            entertainment_news.append({
                "title": title,
                "image_url": image_url,
                "category": category,
                "author": author
            })

        
        # Task 2: Cartoon of the Day
    
        await page.goto(f"{BASE_URL}/cartoon", timeout=60000)
        await page.wait_for_load_state("networkidle")

        cartoon_data = {
            "title": None,
            "author": None,
            "image_url": None
        }

        # selector: first cartoon-wrap inside wrapper
        cartoon_wrap = await page.query_selector(
            "div#wrapper.innerpage.category.video .catroon-wrap"
        )
        if cartoon_wrap:
            # Image
            img_el = await cartoon_wrap.query_selector("figure.popup-image img")
            if img_el:
                image_url = await img_el.get_attribute("src")
                if not image_url:
                    image_url = await img_el.get_attribute("data-src")
                if image_url and image_url.startswith("/"):
                    image_url = BASE_URL + image_url
                cartoon_data["image_url"] = image_url

            # Title + Author
            span_el = await cartoon_wrap.query_selector("div.cartoon-author span")
            if span_el:
                text = (await span_el.inner_text()).strip()
                if "-" in text:
                    title, author = text.split("-", 1)
                    cartoon_data["title"] = title.strip()
                    cartoon_data["author"] = author.strip()
                else:
                    cartoon_data["title"] = text

        # Save Output
        
        output = {
            "entertainment_news": entertainment_news,
            "cartoon_of_the_day": cartoon_data
        }

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape())
