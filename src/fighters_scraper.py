from playwright.sync_api import sync_playwright
import pandas as pd
import time
import string

all_fighters = []
letters = string.ascii_lowercase

with sync_playwright() as p:
    # Open browser ONCE for all letters
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    for letter in letters:
        url = f"http://ufcstats.com/statistics/fighters?char={letter}&page=all"
        print(f"Scraping letter: {letter.upper()}...", end=" ")

        page.goto(url)
        page.wait_for_timeout(4000)  # wait 4 seconds for page to fully load

        rows = page.query_selector_all("tr.b-statistics__table-row")
        count = 0
        for row in rows:
            cols = row.query_selector_all("td")
            if len(cols) >= 10:
                all_fighters.append({
                    "first":    cols[0].inner_text().strip(),
                    "last":     cols[1].inner_text().strip(),
                    "nickname": cols[2].inner_text().strip(),
                    "height":   cols[3].inner_text().strip(),
                    "weight":   cols[4].inner_text().strip(),
                    "reach":    cols[5].inner_text().strip(),
                    "stance":   cols[6].inner_text().strip(),
                    "wins":     cols[7].inner_text().strip(),
                    "losses":   cols[8].inner_text().strip(),
                    "draws":    cols[9].inner_text().strip(),
                })
                count += 1

        print(f"{count} fighters found")
        time.sleep(3)  # pause between letters

    browser.close()

# Save full dataset
df = pd.DataFrame(all_fighters)
df.replace('--', pd.NA, inplace=True)
df.to_csv("ufc_fighters_all.csv", index=False)

print(f"\n✅ Done! Total fighters scraped: {len(df)}")
print(df.head(10))