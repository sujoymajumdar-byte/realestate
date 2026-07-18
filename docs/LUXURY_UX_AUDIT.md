# Luxury UX Audit — Homes by Madhu

Prepared by: Claude Code (UX Reviewer role)
Scope: Full read-only audit of every implemented route and shared component against the standard of a premium Bay Area real estate advisory site. No code was changed as part of this audit.

## Methodology

- Read `AGENTS.md`, `docs/PROJECT_CONTEXT.md`, `docs/Homes_by_Madhu_Codex_Website_Review.md`, `docs/README.md`, `docs/DESIGN_SYSTEM.md`, `docs/CODEX_WORKFLOW.md` for approved standards, brand rules, and photo plan.
- Read every template in `templates/` (including `partials/` and `macros/`), `static/css/style.css` (1,004 lines), `static/js/main.js`, `static/js/mortgage-calculator.js`, all routers in `app/routers/`, both mock data modules in `app/data/`, and `app/register_fub.py`.
- Visually reviewed the existing screenshot set in `artifacts/luxury-ux-audit/` (39 PNGs covering desktop 1440px, tablet 1024px, and mobile 390px for every route). These screenshots post-date every template/CSS file in the repo (captured 12:53–12:57 vs. the newest source file at 12:42), so they are a valid, current representation of the rendered site — no new screenshots were generated for this audit.
- Cross-referenced visual observations against the underlying CSS rules and Jinja markup to confirm root cause before writing a finding (every finding below is traceable to a specific file/line, not a guess from a screenshot alone).

## Pages Reviewed (15 routes / 13 templates)

| Route | Template | Notes |
|---|---|---|
| `/` | `index.html` | Fully built, approved blueprint |
| `/about` | `about.html` | |
| `/contact` | `contact.html` | |
| `/sell` | `sell.html` | |
| `/listings` | `listings.html` | |
| `/listings/{id}` | `listing_detail.html` | |
| `/testimonials` | `testimonials.html` | |
| `/blog` | `blog.html` | |
| `/blog/{slug}` | `blog_post.html` | |
| `/home-valuation` | `home_valuation.html` | |
| `/tools-resources` | `tools_resources.html` | |
| `/buy`, `/communities`, `/intelligence-center`, `/financing` | `page_placeholder.html` (shared) | Marked `noindex, nofollow`; intentionally unfinished |

Shared components reviewed: `base.html`, `partials/header.html`, `partials/footer.html`, `macros/cards.html`, `static/css/style.css`, `static/js/main.js`, `static/js/mortgage-calculator.js`.

---

## 1. Critical — Site-Breaking Issues

### 1.1 Invisible hero text on 5 of 9 primary nav destinations
- **Severity:** Critical (Blocker)
- **Explanation:** `.page-hero h1 { color: var(--white); }` and `.page-hero p { color: rgba(255,255,255,0.7); }` are written for the dark (`--brown`/`--black`) hero background used on Contact/Listings/Blog/Testimonials. `.page-hero--foundation` (used by `page_placeholder.html` and `tools_resources.html`) overrides the background to `--ivory` (`#F7F4EE`) but does **not** override the text color. Result: white (`#FFFFFF`) headings on an ivory (`#F7F4EE`) background — a measured contrast ratio of roughly **1.05:1**, versus the WCAG AA minimum of 3:1 for large text. The `.development-note` box compounds this: it sets `background: var(--white)` but inherits the same white paragraph color, so its text is fully invisible (white-on-white). Confirmed visually in `artifacts/luxury-ux-audit/buy-desktop-1440.png` and `placeholder-mobile-390.png` — headings and body copy are unreadable ghost text.
- **Recommendation:** Give `.page-hero--foundation` its own text-color rules (e.g., `.page-hero--foundation h1, .page-hero--foundation p { color: var(--brown); }`) and set `.development-note` text to `var(--text-muted)` explicitly rather than relying on inheritance.
- **Files affected:** `static/css/style.css:441-442, 677, 680`; `templates/page_placeholder.html`; `templates/tools_resources.html`.
- **Madhu approval required:** No — pure defect fix, no design or brand decision involved.

### 1.2 Fabricated testimonials, reviewer photos, and statistics
- **Severity:** Critical (Blocker)
- **Explanation:** `AGENTS.md` states "Never invent market statistics, testimonials, or transaction history. Use verified data only." This rule is violated in multiple places:
  - `app/data/mock_testimonials.py` — 6 fully invented client stories (names, quotes, transaction outcomes, dates) paired with `randomuser.me` AI/stock face photos presented as real clients on `/testimonials`.
  - `templates/sell.html:73-99` — 3 additional hard-coded fake testimonials ("Jennifer K.", "David & Lisa R.", "Priya M.") with fabricated outcomes ("6 offers above asking," "sold in 8 days at 112% of list price," "$80K over asking") and Unsplash stock photos used as if they were client headshots.
  - `templates/testimonials.html:17-34` and `templates/about.html:16-21` — hard-coded stat bars ("500+ Happy Clients," "98% Referral Rate," "4.9★," "$1B+ In Transactions") with no data source.
  - `templates/blog_post.html:26` — a quote block attributed directly to "— Madhu Sarkar" that does not exist anywhere else in the codebase; it reads as a fabricated attributed quote.
- **Recommendation:** Remove all placeholder testimonials/stats from templates and mock data before any public launch; replace with verified content once Madhu supplies it, or hide the sections entirely (the homepage already does this correctly — see the `hidden` testimonial-preview section in `index.html:143-145` — apply the same pattern elsewhere until real data exists).
- **Files affected:** `app/data/mock_testimonials.py`, `templates/sell.html`, `templates/testimonials.html`, `templates/about.html`, `templates/blog_post.html`.
- **Madhu approval required:** Yes — this is explicitly a content/compliance decision requiring Madhu's final approval per `AGENTS.md` roles, and is also a real-estate advertising compliance concern (testimonial authenticity).

---

## 2. Navigation

### 2.1 Broken breadcrumb links on the property detail page
- **Severity:** High
- **Explanation:** `.breadcrumb a { color: rgba(255,255,255,0.6); }` is styled for the dark `.page-hero`. `listing_detail.html:8` places its breadcrumb inside the white/cream `.property-detail` section with an inline `color:var(--text-muted)` on the wrapping `<div>` — but that inline style does not reach the `<a>` tags, which keep the near-white color rule. Result: the "Home" and "Listings" breadcrumb links are invisible; only the `/` separators and the area name are visible. Confirmed in `listing_detail-desktop-1440.png` and `listing_detail-mobile-390.png` (breadcrumb reads " / / Peninsula").
- **Recommendation:** Add a scoped override, e.g. `.property-detail .breadcrumb a { color: var(--gold); }`, or move the breadcrumb into a component that doesn't inherit dark-hero defaults.
- **Files affected:** `static/css/style.css:443-448`; `templates/listing_detail.html:8`.
- **Madhu approval required:** No.

### 2.2 No intermediate tablet breakpoint for primary navigation
- **Severity:** Medium
- **Explanation:** The primary nav has 9 items (Home, Buy, Sell, Communities, Intelligence Center, Financing, Tools and Resources, About, Contact) rendered as a `display:flex` row with default `nowrap`. The only collapse to the hamburger menu happens at `max-width: 768px` (`static/css/style.css:964-978`). There is no handling for the 769px–1024px band, which covers common tablets (iPad Air 820px, iPad Pro 11" 834px, iPad Pro 12.9" 1024px). `artifacts/luxury-ux-audit/home-tablet-1024.png` and `listings-tablet-1024.png` (1024px capture) both render only the hamburger icon with no visible nav text, which is inconsistent with the coded 768px breakpoint and suggests the 9-item nav does not reliably fit in this range.
- **Recommendation:** Add an explicit tablet breakpoint (e.g., raise the hamburger threshold to `1080px`, or reduce nav item count/label length above 768px) and verify visually across the 769–1024px range.
- **Files affected:** `static/css/style.css:136-149, 964-978`; `templates/partials/header.html`.
- **Madhu approval required:** No (implementation detail), but shortening nav labels (e.g., "Intelligence Center" → "Intelligence") would need approval since `PROJECT_CONTEXT.md` specifies exact approved navigation labels.

---

## 3. Typography, Visual Hierarchy & Editorial Layout

### 3.1 Homepage sets the bar; interior pages don't consistently meet it
- **Severity:** Medium
- **Explanation:** `index.html` is genuinely strong: Playfair Display serif headlines, generous whitespace, a disciplined `eyebrow / h2 / supporting copy` rhythm, and an editorial grid (`editorial-grid--three`, `link-card-grid`) repeated consistently. By contrast, `about.html`, `sell.html`, `testimonials.html`, `blog_post.html`, and `contact.html` lean on ad-hoc `style=""` blocks with icon-and-card patterns (SVG icon + `<h4>` + `<p>`) that read as a generic template gallery rather than an extension of the homepage's editorial system (see §8 for the code-duplication root cause).
- **Recommendation:** Extract the homepage's `feature_card`/`link_card`/`section-heading` patterns into reusable macros and apply them to interior pages instead of one-off markup, so hierarchy and rhythm stay consistent site-wide.
- **Files affected:** `templates/about.html`, `templates/sell.html`, `templates/testimonials.html`, `templates/blog_post.html`, `templates/contact.html`, `templates/macros/cards.html`.
- **Madhu approval required:** No.

### 3.2 Contractions in public-facing copy
- **Severity:** High
- **Explanation:** `AGENTS.md` states "No contractions in public-facing copy," but contractions appear across nearly every non-homepage template: "Let's talk" / "I'm here to provide" / "you're buying" (`contact.html`), "Here's How I Approach" / "We're here for any questions" / "Let's Discuss Your Marketing Plan" (`sell.html`), "Can't Find Your Perfect Home?" / "Let's talk about what you're looking for" (`listings.html`), "What's Your Home Worth?" / "you're thinking" / "I'll provide" / "You'll get" (`home_valuation.html`). The homepage (`index.html`) correctly avoids this throughout.
- **Recommendation:** Copy-edit pass across all interior templates to remove contractions, matching the homepage's register.
- **Files affected:** `templates/contact.html`, `templates/sell.html`, `templates/listings.html`, `templates/home_valuation.html`, `templates/testimonials.html`.
- **Madhu approval required:** No (mechanical copy compliance), but final copy should be reviewed by Madhu since public-facing voice is brand-sensitive.

---

## 4. Photography & Image Consistency

### 4.1 Sell page hero doesn't feature Madhu and isn't an approved photo
- **Severity:** High
- **Explanation:** `PROJECT_CONTEXT.md`'s "Approved Photo Placement" names exactly five images for five sections (Hero, About, Why Work With Madhu, Moments That Matter, Final CTA). `sell.html`'s hero (`.sell-hero-photo`, `static/css/style.css:851-854`) uses an unrelated Unsplash stock photo of two unidentified women at a table — not Madhu, and not on the approved list. On a single-agent luxury site, the "Sell" page is one of the highest-intent pages a seller will view, and it breaks the personal-brand continuity the rest of the site establishes.
- **Recommendation:** Replace with one of the approved Madhu photographs (e.g., Red Desk / Standing Burgundy) or commission a specific "Sell" hero image and add it to the approved plan.
- **Files affected:** `static/css/style.css:851-854`; `templates/sell.html:9`.
- **Madhu approval required:** Yes — any new or reassigned photo placement requires approval per `AGENTS.md` ("Do not change branding without approval").

### 4.2 Property, blog, and testimonial imagery is all third-party stock, hotlinked live from Unsplash/randomuser.me
- **Severity:** High
- **Explanation:** Every listing photo (`app/data/mock_properties.py`), neighborhood photo, blog post image (`app/routers/blog.py`), gallery side-images (`listing_detail.html:20-21` — hardcoded "Kitchen"/"Living Room" images unrelated to the actual property), and several testimonial avatars are `images.unsplash.com` or `randomuser.me` URLs. This produces (a) visibly inconsistent photographic style/lighting/aspect ratios across the listings grid (confirmed in `listings-desktop-1440.png` — a mix of exterior angles, interiors, and one detail shot with no house visible), (b) a hard runtime dependency on a third-party CDN with no fallback, and (c) unclear image licensing for a commercial site.
- **Recommendation:** Replace with licensed or MLS/IDX-sourced photography once available; in the interim, self-host a curated, consistently graded placeholder set rather than hotlinking arbitrary stock search results.
- **Files affected:** `app/data/mock_properties.py`, `app/routers/blog.py`, `templates/listing_detail.html`, `templates/sell.html`, `static/css/style.css:169`.
- **Madhu approval required:** Yes — real photography sourcing/licensing is a brand and cost decision.

### 4.3 Four identical "photography pending" placeholder tiles on the homepage
- **Severity:** Low
- **Explanation:** The "Featured Communities" section (`index.html:114-126`) renders four identical solid-black `community-image-placeholder` tiles with the text "Local photography pending approval." This is honest (better than fake stock photos) but visually flat and repetitive for a luxury brand's most visual section, and it's the first thing many visitors scroll past on `/`.
- **Recommendation:** Prioritize sourcing four region photographs (or a single approved Bay Area skyline/aerial set) so this section reads as intentional rather than unfinished.
- **Files affected:** `templates/index.html:114-126`; `static/css/style.css` (`.community-image-placeholder`).
- **Madhu approval required:** Yes (new photography).

---

## 5. Cards, Buttons, Grid System & Section Spacing

### 5.1 Consistent design tokens, applied inconsistently
- **Severity:** Low
- **Explanation:** The CSS custom-property system (`:root` in `static/css/style.css:9-34`) is well-built — a single gold/red/ivory/charcoal palette, consistent shadow and radius tokens. Button variants (`.btn-primary`, `.btn-outline`, `.btn-white`) and card patterns (`.editorial-card`, `.link-card`, `.property-card`, `.testimonial-card`) are coherent where used through classes. However, `sell.html` introduces one-off classes (`.sell-approach-card`, `.sell-marketing-card`, `.transparency-item`) that visually duplicate `.editorial-card` without reusing it, and `about.html`/`contact.html`/`blog_post.html` bypass the token system for spacing via inline `style="margin-bottom:20px"` etc. instead of the existing `.section` spacing rhythm.
- **Recommendation:** Consolidate the 3–4 card variants that are visually identical into the existing `feature_card` macro; audit inline spacing values against the token system.
- **Files affected:** `static/css/style.css`, `templates/sell.html`, `templates/about.html`.
- **Madhu approval required:** No.

### 5.2 Grid system holds up across breakpoints where tested
- **Severity:** Informational (no defect)
- **Explanation:** `.editorial-grid`, `.link-card-grid`, `.properties-grid`, and `.footer-grid` all collapse sensibly at 1024px and 768px per the media queries at `static/css/style.css:809-843, 950-989`, and this was confirmed visually on the homepage and listings tablet/mobile captures. This is called out as a positive so it is not lost among the defects above.

---

## 6. Forms

### 6.1 Contact and Home Valuation forms don't actually reach Madhu
- **Severity:** High
- **Explanation:** `docs/Homes_by_Madhu_Codex_Website_Review.md` lists "Connect forms to Follow Up Boss" as an immediate priority. Today, `app/routers/contact.py:13-26` and the equivalent handler in `app/routers/home_valuation.py` only re-render the template with a `success=True` flag — no CRM push, no email notification, no persistence of any kind. `app/register_fub.py` only registers an *inbound* webhook (for FUB call events), it does not push leads *to* FUB. A visitor sees "Thank you, Jane! Madhu will be in touch within the hour" (`contact.html:78`) for a submission that is silently discarded on server restart. This is a trust-breaking gap between promised and actual behavior.
- **Recommendation:** Wire both POST handlers to the Follow Up Boss Person/Event API (or at minimum an email notification) before launch.
- **Files affected:** `app/routers/contact.py`, `app/routers/home_valuation.py`, `app/register_fub.py`.
- **Madhu approval required:** No (functional completion of a stated priority, not a design change), though the FUB API credentials/setup likely need Madhu's or the brokerage's sign-off.

### 6.2 Form fields are otherwise well-built
- **Severity:** Informational (no defect)
- **Explanation:** Labels are correctly associated (`for`/`id`), required fields use native `required`, the mortgage calculator (`tools_resources.html`) has proper `aria-live`, `role="alert"` error messaging, and input affixes. This is a solid accessible forms foundation worth preserving as other forms are brought up to the same standard.

---

## 7. Accessibility

### 7.1 Contrast failures (see §1.1, §2.1 for the two severe cases)
- **Severity:** Critical/High (already covered above — cross-referenced here as an accessibility category item)

### 7.2 Solid accessibility foundations already in place
- **Severity:** Informational (no defect)
- **Explanation:** `partials/header.html` includes a skip link, `aria-current="page"` on active nav items, and proper `aria-label`/`aria-expanded` on the mobile menu button, correctly toggled in `main.js:13-17`. A global `:focus-visible { outline: 3px solid var(--gold); }` (`static/css/style.css:676`) gives every interactive element a visible focus ring. `prefers-reduced-motion` is respected (`static/css/style.css:995`). This is a stronger-than-average baseline; the priority is fixing the two contrast defects above, not rebuilding the foundation.

### 7.3 Decorative vs. informative image alt text is inconsistent
- **Severity:** Medium
- **Explanation:** Most content images have descriptive `alt` text, but the two gallery side-images on `listing_detail.html:20-21` are hardcoded `alt="Kitchen"` / `alt="Living Room"` regardless of the actual property (they're the same stock photos on every listing, see §4.2), which is actively misleading to screen reader users, not just imprecise.
- **Recommendation:** Fix in conjunction with §4.2 (real per-property photography); until then, remove the misleading room labels.
- **Files affected:** `templates/listing_detail.html:20-21`.
- **Madhu approval required:** No.

---

## 8. Component Reuse & Code Duplication

### 8.1 Inline `style=""` attributes duplicate the design system extensively
- **Severity:** Medium
- **Explanation:** `AGENTS.md` states "Prefer reusable components." `about.html`, `contact.html`, `sell.html`, `testimonials.html`, `blog.html`, and `blog_post.html` collectively contain dozens of inline `style="..."` attributes repeating the same declarations (`color:var(--text-muted); margin-bottom:20px; line-height:1.9`, `background:var(--white); border-radius:var(--radius-lg); padding:28px; box-shadow:var(--shadow-sm)`, etc.) that already exist as CSS classes elsewhere in `style.css`. This is the direct cause of the layout inconsistencies noted in §3.1 and §5.1 — every inline override is a place a future change to the design system silently fails to apply.
- **Recommendation:** Sweep inline styles into named classes or Jinja macros; treat any new inline `style=""` in a template as a code-review flag going forward.
- **Files affected:** `templates/about.html`, `templates/contact.html`, `templates/sell.html`, `templates/testimonials.html`, `templates/blog.html`, `templates/blog_post.html`.
- **Madhu approval required:** No.

### 8.2 Blog post body copy is identical for every article
- **Severity:** Medium
- **Explanation:** `blog_post.html:18-27` hardcodes the same three paragraphs and pull-quote for every post regardless of `post.slug` — only the hero title/excerpt/image change per post (`app/routers/blog.py`). Visiting any of the 6 blog posts shows the same "The Bay Area real estate market continues to demonstrate remarkable resilience..." body text. This undermines both the "Real Estate Insights" content premise and SEO uniqueness (duplicate content across 6 URLs).
- **Recommendation:** Add a real `body` field per post in `app/routers/blog.py` and render it instead of the static paragraph block.
- **Files affected:** `templates/blog_post.html:18-27`; `app/routers/blog.py`.
- **Madhu approval required:** No (structural fix); actual article copy would need Madhu/content review.

---

## 9. SEO

### 9.1 No sitemap, robots.txt, canonical tags, Open Graph, or structured data
- **Severity:** Medium
- **Explanation:** No `robots.txt` or `sitemap.xml` exists anywhere in the project. `base.html` sets only `<title>` and a plain meta description — no `og:title`/`og:image`/`og:description`, no `<link rel="canonical">`, and no JSON-LD (`RealEstateAgent`, `LocalBusiness`, or `BreadcrumbList` schema), all of which are standard for a real-estate advisory site and directly affect search visibility and social share previews.
- **Recommendation:** Add a `robots.txt` and generated `sitemap.xml`, extend `base.html` with an Open Graph/Twitter Card block, and add `RealEstateAgent`/`LocalBusiness` JSON-LD (name, phone, address, DRE number are already available in `partials/footer.html`).
- **Files affected:** `templates/base.html`; new `static/robots.txt`, `sitemap.xml`.
- **Madhu approval required:** No.

### 9.2 Duplicate meta descriptions on 7 of 13 templates
- **Severity:** Low
- **Explanation:** `about.html`, `blog.html`, `blog_post.html`, `contact.html`, `listing_detail.html`, `listings.html`, and `testimonials.html` never override `{% block meta_description %}`, so all 7 pages (plus every individual blog post and every individual listing) ship the exact same homepage meta description defined in `base.html:7`. Search engines may treat these as duplicate/low-quality metadata.
- **Recommendation:** Add a page-specific (and, for listings/blog posts, record-specific) meta description block to each template.
- **Files affected:** `templates/about.html`, `templates/blog.html`, `templates/blog_post.html`, `templates/contact.html`, `templates/listing_detail.html`, `templates/listings.html`, `templates/testimonials.html`.
- **Madhu approval required:** No.

---

## 10. Performance

### 10.1 Inconsistent image dimensioning causes layout shift risk
- **Severity:** Medium
- **Explanation:** Only `index.html`'s three hero/why/final-cta images declare `width`/`height` attributes (needed for the browser to reserve space and avoid Cumulative Layout Shift). Every other content image — `about.html`, `contact.html`, `listing_detail.html`, `listings.html` property cards, `blog.html`/`blog_post.html`, `testimonials.html` — omits `width`/`height`, and several also omit `loading="lazy"` (e.g., `about.html:9`, `contact.html:18`, `blog_post.html:17,33,46`). Combined with hotlinked third-party images of unpredictable load time (§4.2), this is a real CLS/LCP risk, particularly on the image-dense `/listings` grid (12 property cards) and `/blog` grid (6 posts).
- **Recommendation:** Add explicit `width`/`height` (or `aspect-ratio` in CSS) to every `<img>`, and apply `loading="lazy"` consistently to all below-the-fold images.
- **Files affected:** `templates/about.html`, `templates/contact.html`, `templates/listing_detail.html`, `templates/listings.html`, `templates/blog.html`, `templates/blog_post.html`, `templates/testimonials.html`.
- **Madhu approval required:** No.

### 10.2 Font loading is reasonably optimized
- **Severity:** Informational (no defect)
- **Explanation:** `base.html:8-10` correctly uses `rel="preconnect"` for Google Fonts and `display=swap`, which avoids invisible-text-on-load (FOIT). This is good practice already in place.

---

## 11. Branding Consistency

### 11.1 Summary
The homepage and About page hero are on-brand and photographically consistent with the approved plan. Beyond that, branding consistency degrades page-by-page: the Sell page hero (§4.1) breaks personal-brand continuity, invented statistics appear in two different places with two different numbers presented as fact (§1.2), copy voice drifts from formal (`index.html`) to conversational-with-contractions (§3.2) on nearly every interior page, and the generic icon-card sections on Sell/About feel templated rather than bespoke to Madhu's brand (§3.1). None of this is visible on the page that a design reviewer would most likely check first (the homepage), which likely explains why it has persisted.

---

## Top 10 Findings (Ranked by Severity/Impact)

| # | Finding | Severity | Madhu Approval |
|---|---|---|---|
| 1 | Invisible white-on-ivory hero text on Buy, Communities, Intelligence Center, Financing, and Tools and Resources (5 of 9 nav destinations) | Critical | No |
| 2 | Fabricated testimonials, reviewer photos, and stats across `mock_testimonials.py`, `sell.html`, `testimonials.html`, `about.html`, `blog_post.html` | Critical | Yes |
| 3 | Invisible breadcrumb links on the listing detail page | High | No |
| 4 | Contact/Home Valuation forms don't reach Madhu — no Follow Up Boss integration, no persistence | High | No |
| 5 | Sell page hero photo is an unrelated stock image, not Madhu, not on the approved photo plan | High | Yes |
| 6 | Property/blog/testimonial imagery is hotlinked third-party stock with no visual consistency (incl. mislabeled "Kitchen"/"Living Room" images on every listing) | High | Yes |
| 7 | Pervasive contractions in public copy violate the "no contractions" content rule | High | No (mechanical fix) |
| 8 | Extensive inline `style=""` duplication of the design system across 6 templates | Medium | No |
| 9 | No sitemap.xml, robots.txt, canonical tags, Open Graph, or structured data; 7 templates share one duplicate meta description | Medium | No |
| 10 | Missing `width`/`height` on images outside the homepage (CLS risk) and no tablet-specific nav breakpoint (769–1024px) | Medium | No |
