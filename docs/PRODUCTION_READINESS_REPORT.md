# Production Readiness Report — Homes by Madhu

Prepared by: Claude Code · Read-only audit, no code changed.
Scope: all 15 routed pages, shared components (`base.html`, header, footer, macros), the 8-file CSS system, and the FastAPI backend (routers, services, config).

## Executive Summary

**This site is not production-ready.** Three issues are launch blockers on their own; several more compound the risk:

1. **Fabricated content is still live.** Invented testimonials, reviewer photos, and statistics (About, Sell, Testimonials, Blog Post) directly violate `AGENTS.md`'s "never invent testimonials or statistics" rule and create real advertising-compliance exposure (FTC endorsement guidelines, DRE advertising rules).
2. **Lead forms do not work.** Contact and Home Valuation collect a name, email, and phone number and then discard them — no CRM delivery, no validation, no spam or rate-limit protection, no CSRF protection, no privacy/consent language. A prospective client's information currently goes nowhere.
3. **A confirmed accessibility bug makes 3 of 9 primary nav destinations unreadable** (white text on a near-white background), and a second page has invisible navigation links. Combined with zero documented accessibility statement, this is meaningful ADA-litigation exposure for a California business.

Beyond blockers: there is no `robots.txt`, `sitemap.xml`, canonical tags, Open Graph data, or structured data on all but one page; no security response headers; and no CSRF/rate-limiting on any form.

**On the positive side:** the design token system, component architecture, responsive breakpoints, and the two most recently built pages (Communities, Intelligence Center) are solid, honestly built (no fabricated data), and a good template for bringing the rest of the site up to the same bar.

---

## Scoring Methodology

Each page starts at 100 and loses points per confirmed finding that applies to it: **Critical −20, High −10, Medium −5, Low −2**, floored at 0. Four findings are sitewide infrastructure gaps (no structured data/sitemap, no security headers, no tablet nav breakpoint, added HTTP requests from the CSS split) and are deducted from every page as a shared baseline (−27 total) — this is why even untouched pages don't score 100. Scores are a relative-priority signal, not a certification.

---

## Page-by-Page Scorecard

| Page | Score | Grade | Top issue(s) |
|---|---|---|---|
| Home (`/`) | 71 | C | Sitewide gaps only; region-preview images are honest placeholders (Low) |
| Communities (`/communities`) | 73 | C | Sitewide gaps only — otherwise the cleanest page on the site |
| Intelligence Center (`/intelligence-center`) | 73 | C | Sitewide gaps only — intentionally pending real data, correctly disclosed |
| Tools and Resources (`/tools-resources`) | 53 | D | **Critical:** invisible hero heading/body text (white-on-ivory) |
| Blog (`/blog`) | 53 | D | Newsletter signup form is dead; hotlinked stock images; duplicate meta description |
| Buy (`/buy`, placeholder) | 53 | D | **Critical:** invisible hero text; intentionally incomplete (noindex) |
| Financing (`/financing`, placeholder) | 53 | D | **Critical:** invisible hero text; intentionally incomplete (noindex) |
| Listings (`/listings`) | 43 | F | Hotlinked stock photos; contraction in copy; duplicate meta; missing image dimensions |
| Blog Post (`/blog/{slug}`) | 26 | F | Fabricated pull-quote attributed to Madhu; identical body copy on every post; contractions |
| Testimonials (`/testimonials`) | 38 | F | **Critical:** entirely fabricated testimonials, avatars, and stats |
| About (`/about`) | 33 | F | **Critical:** fabricated career stats; contractions; heavy inline-style duplication |
| Sell (`/sell`) | 18 | F | **Critical:** fabricated testimonials; hero photo isn't Madhu/not approved; contractions |
| Home Valuation (`/home-valuation`) | 3 | F | **Critical:** POST handler doesn't read submitted data at all; no CRM, no consent |
| Listing Detail (`/listings/{id}`) | 0 | F | **Critical:** broken lead form + invisible breadcrumb + mismatched gallery photos, stacked |
| Contact (`/contact`) | 0 | F | **Critical:** the site's primary lead form has no validation, CRM delivery, spam/rate-limit protection, or consent language |

**Sitewide average: 41/100.**

---

## Findings — Critical

| # | Finding | Category | Pages / Files |
|---|---|---|---|
| C1 | Fabricated testimonials, reviewer photos, and statistics presented as real | Compliance, Branding, Photography | `templates/about.html`, `templates/sell.html`, `templates/testimonials.html`, `templates/blog_post.html`, `app/data/mock_testimonials.py` |
| C2 | White (`#FFFFFF`) heading/body text on an ivory (`#F7F4EE`) background — ~1.05:1 contrast, WCAG AA requires 3:1+ — makes 3 primary nav destinations unreadable | Accessibility | `templates/page_placeholder.html` (Buy, Financing), `templates/tools_resources.html`; root cause `static/css/components.css` `.page-hero--foundation` |
| C3 | Lead forms do not validate input, are not connected to Follow Up Boss or any CRM, and have no spam or rate-limit protection. `home_valuation_submit()` does not even read the submitted `Form` fields — every valuation request is silently discarded | Security, Forms, Compliance | `app/routers/contact.py`, `app/routers/home_valuation.py`, `templates/contact.html`, `templates/home_valuation.html`, `templates/listing_detail.html` (shares the Contact endpoint) |
| C4 | No privacy notice or contact-consent language anywhere a phone number or email is collected | Compliance | Contact, Listing Detail, Home Valuation forms |

## Findings — High

| # | Finding | Category | Pages / Files |
|---|---|---|---|
| H1 | Breadcrumb links render white-on-white (invisible) — `.breadcrumb a` is styled for a dark `.page-hero`, but this page places the breadcrumb on a white section | Accessibility | `templates/listing_detail.html`; `static/css/components.css` |
| H2 | Property, blog, and testimonial imagery is hotlinked third-party stock (`images.unsplash.com`, `randomuser.me`) with no visual consistency; listing-detail gallery images are hardcoded "Kitchen"/"Living Room" regardless of the actual property | Photography, Performance, Compliance | `app/data/mock_properties.py`, `app/routers/blog.py`, `templates/sell.html`, `templates/listing_detail.html` |
| H3 | No CSRF protection on any POST endpoint | Security | `app/routers/contact.py`, `app/routers/home_valuation.py` |
| H4 | No rate limiting or bot/spam defense on any form | Security | Same as above |
| H5 | Sell page hero photo is an unrelated stock image — not Madhu, not on the approved photo plan | Branding, Photography | `templates/sell.html`; `static/css/components.css` `.sell-hero-photo` |
| H6 | No `robots.txt`, `sitemap.xml`, canonical tags, Open Graph/Twitter Card meta, or structured data on all but one page (Communities has `ItemList`/`Place` JSON-LD) | SEO, Structured Data | Sitewide |
| H7 | Contractions in public-facing copy, violating `AGENTS.md` | Branding/Compliance (content rule) | `about.html`, `blog_post.html`, `contact.html`, `home_valuation.html`, `listing_detail.html`, `listings.html`, `sell.html` |
| H8 | No security response headers (CSP, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, HSTS) and no response compression (GZip/Brotli) middleware | Security, Performance | `app/main.py` |

## Findings — Medium

| # | Finding | Category | Pages / Files |
|---|---|---|---|
| M1 | Duplicate meta description — 7 templates never override the homepage default | SEO | `about.html`, `blog.html`, `blog_post.html`, `contact.html`, `listing_detail.html`, `listings.html`, `testimonials.html` |
| M2 | Missing `width`/`height` on most images outside the homepage → Cumulative Layout Shift risk | Performance | About, Contact, Listing Detail, Listings, Blog, Blog Post, Testimonials |
| M3 | No dedicated tablet breakpoint (769–1024px) for the 9-item primary nav; only a 768px mobile collapse exists | Navigation, Mobile/Tablet | `static/css/header-footer.css`, `static/css/responsive.css` |
| M4 | Extensive inline `style=""` duplication of the design system, contradicting "prefer reusable components" | Branding consistency | About, Sell, Testimonials, Blog, Blog Post, Contact, Listing Detail |
| M5 | `app/services/market_ai.py` — an LLM prompt that explicitly generates fabricated market statistics — remains in the codebase. It is currently unwired (no route imports it), but is a live landmine if reconnected | Compliance, Security | `app/services/market_ai.py` |
| M6 | Blog newsletter signup form is non-functional (`onsubmit="return false"`) — emails are silently discarded | Forms | `templates/blog.html` |
| M7 | No cache-busting/versioning strategy for the 8 split CSS files; a deploy can serve a stale mix of old/new CSS to browsers with cached assets | Performance | `templates/base.html`, `static/css/*.css` |

## Findings — Low

| # | Finding | Category | Pages / Files |
|---|---|---|---|
| L1 | Homepage "Featured Communities" region tiles are black placeholder boxes ("Local photography pending approval") — honest, but visually unfinished for a luxury brand | Photography | `templates/index.html` |
| L2 | Blog post body copy is identical boilerplate across all 6 posts (thin/duplicate content, weak for SEO) | SEO | `templates/blog_post.html`, `app/routers/blog.py` |
| L3 | `.btn-sell-hero` carries a slightly different padding than the shared `.btn` class it's paired with | Typography/Buttons | `static/css/components.css` |
| L4 | The 8-file CSS split (from a prior cleanup pass) adds 7 extra render-blocking requests versus the original single stylesheet; mitigated by HTTP/2 but worth monitoring | Performance | `templates/base.html` |

---

## Category Notes

**Security.** No CSRF tokens, no rate limiting, no security response headers, no input validation on two of three server-side forms. `.env` is correctly gitignored and no real credentials are committed — that part is solid. `market_ai.py` should be deleted, not just left unwired.

**Performance.** Token/base/layout CSS architecture is clean; the regressions are almost entirely inherited from hotlinked third-party images (no control over size/format/availability) and missing image dimensions. No compression middleware.

**Accessibility.** Strong foundation (skip link, global `:focus-visible`, `aria-current`, `prefers-reduced-motion` support) undermined by two confirmed, reproducible contrast/visibility bugs (C2, H1) that were identified in an earlier UX audit and have not yet been fixed.

**SEO.** Communities and Intelligence Center were built with SEO in mind (unique meta, one has structured data); the other 13 pages predate that discipline and share a single generic description.

**Mobile / Desktop / Tablet.** Responsive breakpoints (1024/768/480) are consistently implemented and verified via screenshot for every page built or touched in recent work. The one gap is the primary nav's missing tablet-specific behavior (M3).

**Branding.** The token system (`tokens.css`) and component library are coherent and well-documented (`docs/DESIGN_SYSTEM.md`). Brand *integrity* is what's failing — fabricated testimonials/stats and an off-brand Sell hero photo undermine the trust the rest of the design language is built to convey.

**Photography.** Five approved Madhu photographs are used correctly (Home, About, Why-Work-With-Madhu, Final CTA). Everywhere else — listings, blog, testimonials, Sell hero — is unlicensed third-party stock or fabricated headshots.

**Typography.** Consistent Playfair Display / Inter pairing sitewide; the only defect is the voice/content rule violation (contractions), not the type system itself.

**Forms.** The weakest functional area on the site. Three of four lead-capturing forms (Contact, Home Valuation, Blog newsletter) do not deliver their data anywhere usable today.

**Navigation.** Solid IA and active-state handling; the only structural gap is the tablet breakpoint (M3).

**Structured Data.** Present on exactly one page (Communities). No `LocalBusiness`/`RealEstateAgent` schema on Home or About, no `BreadcrumbList`, no `Product`/real-estate listing schema on individual property pages.

**Compliance.** The highest-exposure category on this audit: fabricated testimonials (advertising/endorsement rules), no privacy policy or phone-contact consent language on lead forms (CCPA + TCPA exposure for a CA-based lead-gen business using a CRM), and unresolved accessibility bugs (ADA litigation exposure). Positives: DRE license numbers and "Equal Housing Opportunity" are correctly present in the footer.

---

## Recommended Remediation Order

1. Fix C2 and H1 (contrast/visibility bugs) — small, isolated CSS fixes with outsized accessibility impact.
2. Connect and harden the lead forms (C3, C4, H3, H4, M6) — this is revenue-critical; leads are currently being lost silently.
3. Remove or replace all fabricated content (C1) and the Sell hero photo (H5) — requires Madhu's input/approval per `AGENTS.md`, so start the conversation early.
4. Add sitewide SEO fundamentals (H6, M1) and security headers/compression (H8).
5. Delete `market_ai.py` (M5); copy-edit out contractions (H7); everything else (M2, M3, M7, L1–L4) can follow as routine hardening.
