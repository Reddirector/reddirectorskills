# Trusted Marketplaces & How to Read Each (`marketplaces.md`)

Default country: **India**. Only use the trusted marketplaces below (or verified official brand websites) as primary sources of truth.

## Rule on Unknown Sites
**Never use unknown stores, random blogs, Instagram/WhatsApp shops, or ad landing pages as primary evidence.** If a user shares a link to an unknown site, check if the exact product exists on the trusted marketplaces below; if it only exists on the unknown site, mark it `Unverified` (or `Do Not Buy` if off-platform payment or scam signals appear).

---

## India (Default)

### 1. Amazon.in (`amazon.in`)
- **Verified-purchase badge:** Look for `"Verified Purchase"` in orange/amber text next to the reviewer's date/variant line.
- **Photo reviews:** Filter or check `"Reviews with images"` / `"Customer images"` gallery above the review list.
- **Seller info:** Look under the Buy Box (`"Sold by <Seller Name> and Fulfilled by Amazon"` or `"Ships from Amazon"`). Click the seller name to view seller rating % and launch/account age (or storefront feedback history).
- **Variant check:** Check the `"Colour"` / `"Size"` / `"Style"` selector and verify whether reviews are filtered by `"All formats"` vs `"Current format only"` (prevents variant-merge deception).
- **Login-wall note:** Standalone `/product-reviews/` pages often redirect to `/ap/signin` without cookies. Read `#reviewsMedley` and the *"Review with images"* modal directly on `/dp/<ASIN>` instead.

### 2. Flipkart (`flipkart.com`)
- **Verified-purchase badge:** Look for `"Certified Buyer"` with a checkmark next to the reviewer's name and city.
- **Photo reviews:** Check the customer photo strip at the top of `"Ratings & Reviews"` and filter by `"With Images"` if available.
- **Seller info:** Shown under `"Seller"` on the product page (with seller star rating out of 5). Look for `"Flipkart Assured"` (`F-Assured`) badge for marketplace-fulfilled quality/return handling.
- **Return & warranty:** Listed right below the price/delivery section (`"7 Days Replacement"`, `"1 Year Brand Warranty"`).

### 3. Croma (`croma.com`)
- **Seller & fulfilment:** Croma (Tata) is the direct retailer; listings are first-party retail, though review volume may be lower than Amazon/Flipkart.
- **Reviews:** Check customer reviews at the bottom of the product page; cross-check review volume on Amazon.in/Flipkart if Croma has `<10` reviews.
- **Usefulness:** Strong primary check for electronics MRP, genuine street price, and official warranty terms.

### 4. Reliance Digital (`reliancedigital.in`)
- **Seller & fulfilment:** First-party retail by Reliance Digital.
- **Reviews:** Often sparse; use primarily for price sanity, stock authenticity, and spec verification, and cross-check buyer reviews on Amazon.in/Flipkart.

### 5. Official Brand Stores (e.g., `apple.com/in`, `samsung.com/in`, `sony.co.in`, `boat-lifestyle.com`, `anker.com`)
- **Seller & fulfilment:** Direct from brand (`brand_authorized = true`).
- **Caution:** Brand-owned sites may moderate or curate reviews. If **only** brand-official reviews exist and no independent marketplace reviews are found, apply Flag **FL-6** (`Brand-official sources only`).

---

## Other Regions (When User Specifies Country != India)
- **US:** `amazon.com`, `bestbuy.com`, `walmart.com`, `target.com`, official brand stores.
- **UK:** `amazon.co.uk`, `currys.co.uk`, `argos.co.uk`, `johnlewis.com`, official brand stores.
- **EU / Global:** Regional Amazon domains (`amazon.de`, etc.) and official brand stores.
- Apply the exact same rules: open the real listing, verify seller/fulfilment, inspect verified-purchase badges and photo reviews, and cross-check prices across at least 2 trusted sources.
