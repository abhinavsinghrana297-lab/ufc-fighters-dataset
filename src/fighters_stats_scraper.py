from playwright.sync_api import sync_playwright
import pandas as pd
import time
import re
import os

# ── Config ────────────────────────────────────────────────────────────────────

CHECKPOINT_FILE = 'ufc_stats_checkpoint.csv'
SESSION_LIMIT   = 1000  # change per session

# ── Helpers ───────────────────────────────────────────────────────────────────

def clean_for_url(text):
    text = str(text).strip().lower()
    text = re.sub(r'[^a-z0-9-]', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')

def build_direct_url(first, last):
    return f"https://www.ufc.com/athlete/{clean_for_url(first)}-{clean_for_url(last)}"

def safe_get(elements, index):
    try:
        val = elements[index].inner_text().strip()
        if any(c.isdigit() for c in val) and val != '00:00':
            return val
        return None
    except:
        return None

# ── Core Scraper ──────────────────────────────────────────────────────────────

def scrape_page(page, fighter_name):
    stats = {k: None for k in [
        'wins_by_ko', 'wins_by_sub',
        'striking_accuracy', 'takedown_accuracy',
        'sig_strikes_landed', 'sig_strikes_attempted',
        'takedowns_landed', 'takedowns_attempted',
        'str_landed_per_min', 'str_absorbed_per_min',
        'td_avg_per_15min', 'sub_avg_per_15min',
        'str_defense', 'td_defense',
        'knockdown_avg', 'avg_fight_time',
        'ko_win_pct', 'dec_win_pct', 'sub_win_pct'
    ]}
    try:
        ko_sub = page.query_selector_all('.athlete-stats__stat-numb')
        stats['wins_by_ko']  = safe_get(ko_sub, 0)
        stats['wins_by_sub'] = safe_get(ko_sub, 1)

        two_col = page.query_selector_all('.stats-records--two-column')
        if len(two_col) >= 1:
            text = two_col[0].inner_text().strip().split('\n')[0].strip()
            stats['striking_accuracy'] = text if any(c.isdigit() for c in text) else None
        if len(two_col) >= 2:
            text = two_col[1].inner_text().strip().split('\n')[0].strip()
            stats['takedown_accuracy'] = text if any(c.isdigit() for c in text) else None

        overlap_vals = page.query_selector_all('.c-overlap__stats-value')
        stats['sig_strikes_landed']    = safe_get(overlap_vals, 0)
        stats['sig_strikes_attempted'] = safe_get(overlap_vals, 1)
        stats['takedowns_landed']      = safe_get(overlap_vals, 2)
        stats['takedowns_attempted']   = safe_get(overlap_vals, 3)

        compare_nums = page.query_selector_all('.c-stat-compare__number')
        stats['str_landed_per_min']   = safe_get(compare_nums, 0)
        stats['str_absorbed_per_min'] = safe_get(compare_nums, 1)
        stats['td_avg_per_15min']     = safe_get(compare_nums, 2)
        stats['sub_avg_per_15min']    = safe_get(compare_nums, 3)
        stats['str_defense']          = safe_get(compare_nums, 4)
        stats['td_defense']           = safe_get(compare_nums, 5)
        stats['knockdown_avg']        = safe_get(compare_nums, 6)
        stats['avg_fight_time']       = safe_get(compare_nums, 7)

        bar_vals = page.query_selector_all('.c-stat-3bar__value')
        stats['ko_win_pct']  = safe_get(bar_vals, 3)
        stats['dec_win_pct'] = safe_get(bar_vals, 4)
        stats['sub_win_pct'] = safe_get(bar_vals, 5)

    except Exception as e:
        print(f"  ⚠️ Scrape error: {e}")
    return stats

# ── Path 1: Direct URL ────────────────────────────────────────────────────────

def scrape_direct(page, first, last, fighter_name):
    empty = {k: None for k in [
        'wins_by_ko', 'wins_by_sub', 'striking_accuracy', 'takedown_accuracy',
        'sig_strikes_landed', 'sig_strikes_attempted', 'takedowns_landed',
        'takedowns_attempted', 'str_landed_per_min', 'str_absorbed_per_min',
        'td_avg_per_15min', 'sub_avg_per_15min', 'str_defense', 'td_defense',
        'knockdown_avg', 'avg_fight_time', 'ko_win_pct', 'dec_win_pct', 'sub_win_pct'
    ]}
    try:
        url = build_direct_url(first, last)
        page.goto(url, timeout=60000, wait_until='domcontentloaded')
        page.wait_for_timeout(4000)
        title = page.title()
        if 'not found' in title.lower() or '404' in title.lower():
            print(f"  ❌ No page: {fighter_name}")
            return empty
        print(f"  ✅ Direct hit: {fighter_name}")
        return scrape_page(page, fighter_name)
    except Exception as e:
        print(f"  ⚠️ Direct error: {e}")
        return empty

# ── Path 2: Search Page ───────────────────────────────────────────────────────

def scrape_via_search(page, first, last, nickname, fighter_name):
    empty = {k: None for k in [
        'wins_by_ko', 'wins_by_sub', 'striking_accuracy', 'takedown_accuracy',
        'sig_strikes_landed', 'sig_strikes_attempted', 'takedowns_landed',
        'takedowns_attempted', 'str_landed_per_min', 'str_absorbed_per_min',
        'td_avg_per_15min', 'sub_avg_per_15min', 'str_defense', 'td_defense',
        'knockdown_avg', 'avg_fight_time', 'ko_win_pct', 'dec_win_pct', 'sub_win_pct'
    ]}
    try:
        page.goto('https://www.ufc.com/athletes/all',
                  timeout=60000, wait_until='domcontentloaded')
        page.wait_for_timeout(3000)

        # Find and fill search box
        search_box = page.query_selector('input[type="search"]') \
                  or page.query_selector('input[name="search"]') \
                  or page.query_selector('.field-search input') \
                  or page.query_selector('input[type="text"]')

        if not search_box:
            print(f"  ⚠️ Search box not found: {fighter_name}")
            return empty

        search_box.click()
        search_box.fill(f"{first} {last}")
        page.wait_for_timeout(3000)

        # Get all athlete cards
        cards = page.query_selector_all('.c-listing-athlete-flipcard')
        if not cards:
            cards = page.query_selector_all('[class*="athlete-card"]')
        if not cards:
            print(f"  ❌ No results: {fighter_name}")
            return empty

        print(f"  🔍 {len(cards)} card(s) found for {fighter_name}")

        # Single result — scrape directly
        if len(cards) == 1:
            cards[0].click()
            page.wait_for_timeout(4000)
            print(f"  ✅ Single result: {fighter_name}")
            return scrape_page(page, fighter_name)

        # Multiple results — match by nickname
        target_card    = None
        nickname_clean = nickname.strip().lower()

        for card in cards:
            try:
                card_text = card.inner_text().lower()
                if nickname_clean and nickname_clean in card_text:
                    target_card = card
                    print(f"  ✅ Nickname match '{nickname}': {fighter_name}")
                    break
            except:
                continue

        # Fallback — pick first card
        if not target_card:
            target_card = cards[0]
            if nickname_clean:
                print(f"  ⚠️ '{nickname}' not matched, using first card: {fighter_name}")
            else:
                print(f"  ⚠️ No nickname, using first card: {fighter_name}")

        target_card.click()
        page.wait_for_timeout(4000)

        title = page.title()
        if 'not found' in title.lower() or '404' in title.lower():
            print(f"  ❌ Card click 404: {fighter_name}")
            return empty

        return scrape_page(page, fighter_name)

    except Exception as e:
        print(f"  ⚠️ Search error: {e}")
        return empty

# ── Checkpoint ────────────────────────────────────────────────────────────────

def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        df   = pd.read_csv(CHECKPOINT_FILE)
        done = set(zip(
            df['first'].fillna(''),
            df['last'].fillna(''),
            df['nickname'].fillna('')
        ))
        print(f"✅ Resuming — {len(df)} already done")
        return df.to_dict('records'), done
    return [], set()

def save_checkpoint(results):
    pd.DataFrame(results).to_csv(CHECKPOINT_FILE, index=False)

# ── Main ──────────────────────────────────────────────────────────────────────

df    = pd.read_csv('ufc_fighters_all.csv')
total = len(df)

# Find duplicate names before scraping
# Only consider rows where BOTH first and last are non-empty
df_named = df[df['first'].notna() & df['last'].notna() & 
              (df['first'].str.strip() != '') & 
              (df['last'].str.strip() != '')]

name_counts     = df_named.groupby(['first', 'last']).size()
duplicate_names = set(
    (first, last)
    for (first, last), count in name_counts.items()
    if count > 1
)

print(f"📊 Total fighters  : {total}")
print(f"📊 Duplicate names : {len(duplicate_names)} pairs")
print(f"📊 Will use search : {sum(1 for _, r in df.iterrows() if (str(r['first']).strip(), str(r['last']).strip()) in duplicate_names)} fighters")

results, already_done = load_checkpoint()
session_count = 0

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page    = browser.new_page()

    for i, (_, row) in enumerate(df.iterrows()):

        first    = str(row['first']).strip()    if pd.notna(row['first'])    else ''
        last     = str(row['last']).strip()     if pd.notna(row['last'])     else ''
        nickname = str(row['nickname']).strip() if pd.notna(row['nickname']) else ''

        if (first, last, nickname) in already_done:
            continue

        if session_count >= SESSION_LIMIT:
            print(f"\n🛑 Session limit {SESSION_LIMIT} reached. Run again to continue.")
            break

        print(f"\n[{i+1}/{total}] {first} {last}"
              + (f' | "{nickname}"' if nickname else ''))

        if (first, last) in duplicate_names:
            print(f"  → Search path")
            stats = scrape_via_search(page, first, last, nickname, f"{first} {last}")
        else:
            print(f"  → Direct path")
            stats = scrape_direct(page, first, last, f"{first} {last}")

        stats['first']    = first
        stats['last']     = last
        stats['nickname'] = nickname
        results.append(stats)
        session_count += 1

        if len(results) % 50 == 0:
            save_checkpoint(results)
            print(f"  💾 Checkpoint — {len(results)} done")

        time.sleep(2)

    browser.close()

# Final save
save_checkpoint(results)
final_df = pd.DataFrame(results)
cols     = ['first', 'last', 'nickname'] + [
    c for c in final_df.columns if c not in ['first', 'last', 'nickname']
]
final_df = final_df[cols]
final_df.to_csv('ufc_stats_full.csv', index=False)

print(f"\n✅ DONE! Total scraped: {len(final_df)}")
print(final_df.head(10))