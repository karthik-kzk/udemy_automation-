import random
from playwright.sync_api import sync_playwright


def run(playwright):
    browser = playwright.chromium.connect_over_cdp("http://127.0.0.1:9222")
    context = browser.contexts[0]

    # Find the Udemy tab
    page = None
    for p in context.pages:
        if "udemy.com" in p.url:
            page = p
            break

    if page is None:
        print("Udemy tab not found.")
        return

    # Initial 30-second delay before any action
    print("Starting script — waiting 30 seconds before first action...")
    page.wait_for_timeout(30000)

    while True:
        # Step 1: Ensure video element is present
        try:
            page.wait_for_selector("video", timeout=8000)
        except:
            print("No video found yet, waiting...")
            page.wait_for_timeout(5000)

        # Step 2: Try to drag the progress bar handle to the end
        handle = page.locator("div[data-purpose='video-progress-buffer']").first
        progress_bar = page.locator("div.progress-bar--load-progress--plrh4")

        if handle.count() > 0 and progress_bar.count() > 0:
            handle_box = handle.bounding_box()
            bar_box = progress_bar.bounding_box()

            if handle_box and bar_box:
                start_x = handle_box["x"] + handle_box["width"] / 2
                start_y = handle_box["y"] + handle_box["height"] / 2
                end_x = bar_box["x"] + bar_box["width"] - 5

                page.mouse.move(start_x, start_y)
                page.mouse.down()

                # Smooth incremental drag
                for x in range(int(start_x), int(end_x), 20):
                    page.mouse.move(x, start_y)
                    page.wait_for_timeout(random.randint(40, 80))

                page.mouse.move(end_x, start_y)
                page.mouse.up()

                print("Dragged progress bar to end.")
                page.wait_for_timeout(random.randint(3000, 6000))
                page.wait_for_timeout(10000)  # extra 10s delay after action
        else:
            print("Progress bar not found — waiting 60s before Next/Skip...")
            page.wait_for_timeout(60000)

        # Step 3: Move to next lecture if progress bar missing
        next_button_div = page.locator("div[data-purpose='go-to-next']").first
        next_button_btn = page.locator("button:has(span.ud-btn-label:text('Next'))").first
        skip_quiz_btn = page.locator("button:has(span.ud-btn-label:text('Skip quiz'))").first
        next_svg = page.locator("svg[aria-label='Go to Next lecture']").first

        if next_button_div.is_visible():
            print("Moving to next lecture (div)...")
            next_button_div.click()
            page.wait_for_timeout(random.randint(4000, 7000))
            page.wait_for_timeout(10000)
        elif next_button_btn.is_visible():
            print("Moving to next lecture (button)...")
            next_button_btn.click()
            page.wait_for_timeout(random.randint(4000, 7000))
            page.wait_for_timeout(10000)
        elif skip_quiz_btn.is_visible():
            print("Skipping quiz...")
            skip_quiz_btn.click()
            page.wait_for_timeout(random.randint(4000, 7000))
            page.wait_for_timeout(10000)
        elif next_svg.is_visible():
            print("Clicking Next via SVG icon...")
            next_svg.click()
            page.wait_for_timeout(random.randint(4000, 7000))
            page.wait_for_timeout(10000)
        else:
            print("No next or skip quiz button — staying on current lecture.")
            page.wait_for_timeout(10000)

        # Step 4: Occasional idle break
        if random.random() < 0.2:  # 20% chance
            print("Taking a short break...")
            page.wait_for_timeout(random.randint(10000, 15000))
            page.wait_for_timeout(10000)  # extra 10s delay after break


with sync_playwright() as playwright:
    run(playwright)



