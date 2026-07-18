# Design System — Homes by Madhu

This document defines the permanent design standards for the Homes by Madhu website. It codifies what is already correct in the codebase, closes the gaps identified in `docs/LUXURY_UX_AUDIT.md`, and sets rules for all future page and component work. It supersedes ad-hoc styling decisions made page-by-page.

Source of truth for brand rules: `AGENTS.md` and `docs/PROJECT_CONTEXT.md`. Where this document and the rendered site disagree, this document describes the *intended* standard — see "Known Deviations" at the end of each section for what still needs to be brought into compliance.

---

## 1. Colors

Approved foundation (per `static/css/style.css` header comment): **white | charcoal | KW red | warm gold**. All colors must be referenced through the CSS custom properties in `:root` — never as raw hex values in templates or new CSS.

| Token | Value | Use |
|---|---|---|
| `--black` | `#0D0D0D` | Primary text, dark section backgrounds (aliased as `--brown`) |
| `--charcoal` | `#252525` | Secondary dark surfaces (aliased as `--brown-mid`) |
| `--red` | `#D71920` | Primary CTA, active nav state, KW brand red |
| `--red-dark` | `#A90F15` | Primary CTA hover/active |
| `--gold` | `#C8A24A` | Accent, borders, icons, secondary CTA |
| `--gold-light` | `#DFC47F` | Accent text on dark backgrounds |
| `--gold-dark` | `#9A7627` | Reserved for hover states on gold elements |
| `--white` | `#FFFFFF` | Base surface, text on dark backgrounds |
| `--ivory` | `#F7F4EE` | Section background alternate (aliased as `--cream`) |
| `--cream-dark` | `#EDE8DE` | Card/border accents on ivory sections |
| `--line` | `#DDD5C7` | Hairline borders |
| `--gray` | `#8A8782` | Tertiary text |
| `--text-muted` | `#6B6761` | Body copy on light backgrounds |

**Rule:** every new background/text color decision must resolve to one of these tokens. If a new shade is genuinely required, add it to `:root` with a name and comment — do not inline a hex value.

**Rule — text-on-background pairing:** any element carrying `color: var(--white)` (or an rgba-white) must only ever sit on a `--black`/`--brown`/`--charcoal` background. Any component that can render on more than one background (see `.page-hero` + `.page-hero--foundation` below) must set text color per-variant, not rely on a single base rule. This is the root cause of Finding 1.1 in the UX audit and must not be repeated.

---

## 2. Typography

- **Display/serif — Playfair Display** (`wght 400/600/700`): all `h1`/`h2`/section headings, stat numbers, pull quotes. Loaded via Google Fonts in `base.html` with `preconnect` + `display=swap`.
- **Body/sans — Inter** (`wght 300/400/500/600`): all body copy, nav, labels, buttons, form fields. Set as the `body` default; Playfair is opted into per-element.
- **Eyebrow label:** `.eyebrow` — uppercase, `0.78rem`, `font-weight: 700`, `letter-spacing: 0.16em`, colored `--red` (approved sections) — always precedes a heading, never stands alone.
- **Headline sizing:** use `clamp()` for all major headings so they scale fluidly instead of jumping at breakpoints (e.g., `.section-header h2 { font-size: clamp(1.8rem, 3vw, 2.5rem); }`). Do not hardcode a fixed `px`/`rem` heading size without a `clamp()`.
- **Body copy:** `line-height` for long-form paragraphs must be `1.7`–`1.9` (never single-spaced body text); `color: var(--text-muted)` for secondary/supporting copy, `var(--text)` for primary copy.
- **Voice rule (content, not CSS):** no contractions in any public-facing copy, per `AGENTS.md`. This applies to headings, body copy, button labels, and form microcopy alike.

**Known deviation:** `about.html`, `sell.html`, `blog_post.html` set typography via inline `style="font-size:...; line-height:1.9"` instead of the classes above — see §19 (CSS Organization).

---

## 3. Spacing & Containers

- **Container:** `.container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }`. Every section's content sits inside exactly one `.container`; never nest containers.
- **Section rhythm:** `.section { padding: 80px 0; }` is the default vertical rhythm between major page sections; `.section-sm { padding: 48px 0; }` for tighter sections. On mobile (`max-width: 768px`), `.section` compresses to `56px 0` — this reduction is defined once, globally, and must not be re-declared per page.
- **Component spacing:** use the existing gap scale — `16px` (tight groups: form fields, meta rows), `24–28px` (card internals), `40–56px` (grid gaps, section-header margins), `64px+` (major section separations). Do not introduce arbitrary spacing values (`margin-bottom:20px` inline, etc.) — pick the nearest value on this scale and express it as a class.

**Rule:** section vertical padding, container width, and grid gaps are never set with inline `style=""`. If a page needs a spacing value not covered by an existing class, add the class to `style.css`, don't inline it.

---

## 4. Grid System

- **Layout grids** are CSS Grid, not Flexbox, for anything beyond a single row: `.editorial-grid--three`, `.link-card-grid`, `.link-card-grid--three`, `.properties-grid`, `.community-preview-grid`, `.footer-grid`.
- **Standard collapse pattern** (all multi-column grids follow this unless a section has a specific reason not to):
  - Desktop (`>1024px`): 3–4 columns as designed.
  - Tablet (`≤1024px`): collapse to 2 columns (or 1 if the content is copy-heavy).
  - Mobile (`≤768px`): collapse to 1 column, full width.
- **Two-column asymmetric layouts** (hero copy/photo, calculator intro/tool, contact info/form) use explicit `grid-template-columns: minmax(...) minmax(...)` pairs, not `fr` alone, so columns have sane minimum widths before wrapping.

**Rule — new grids must define all three breakpoints.** A grid that only has a desktop definition and jumps straight to the global `768px` mobile rule (skipping the `1024px` tablet step) must be treated as incomplete; add the intermediate rule in the same PR that introduces the grid.

---

## 5. Buttons

Base class `.btn` (inline-flex, `12px 28px` padding, `var(--radius)` corners, uppercase, `0.9rem`, `600` weight) is never used alone — always paired with a variant:

| Variant | Use |
|---|---|
| `.btn-primary` | Single primary action per section (red fill) |
| `.btn-outline` | Secondary action on light backgrounds (gold outline) |
| `.btn-white` | Primary action on dark/photo backgrounds |
| `.btn-lg` | Hero-level CTAs (`16px 36px`, `1rem`) |

**Rules:**
- Exactly one `.btn-primary` visible per section/viewport — it loses meaning as "the" action if repeated.
- All buttons get both `:hover` and `:focus-visible` treatment (already true for the three variants above) — any new variant must include both states.
- Never write a one-off button style inline (`style="width:100%; justify-content:center"` is acceptable for layout-only overrides on an existing `.btn` class; a full custom button appearance is not).

---

## 6. Forms

- **Field wrapper:** `.form-group` (16px bottom margin) containing a `label` (`0.82rem`, `600` weight) directly above the input.
- **Inputs:** all `input`/`textarea`/`select` inside `.form-group` share one style rule (border, radius, background, padding) and one `:focus` treatment (`border-color: var(--gold)`, background lightens to white). Do not style an individual input's border/padding outside this shared rule.
- **Layout:** two related short fields (name/email, bedrooms/bathrooms) sit in a `.form-row` (2-column grid, collapses to 1 column at `768px`); long fields (message, address) are full width.
- **Required fields:** mark with a trailing `*` in the label text and the native `required` attribute — both, always together.
- **Validation/errors:** use `role="alert"` + `aria-live` for dynamic error messaging, matching the pattern already established in `tools_resources.html`'s mortgage calculator (`#mortgageCalculatorError`).
- **Submission rule:** every form that collects a lead (name + contact info) must actually deliver that lead somewhere real (Follow Up Boss, email, or equivalent) before it ships to production. A form that only toggles a template `success` flag without persisting or forwarding the submission is not launch-ready — see Finding 6.1 in the UX audit.

---

## 7. Cards

Three canonical card patterns — new card-style content should map to one of these rather than inventing a fourth:

1. **`feature_card` macro** (`macros/cards.html`) — icon/number + heading + short copy, no link. Use for "why us" / "what to expect" style content.
2. **`link_card` macro** — heading + copy + arrow CTA, entire card is a link. Use for any card whose purpose is navigation to another page/section.
3. **`property-card` / `blog-card` / `testimonial-card`** — content-driven cards with an image, structured metadata, and (for property/blog) a card-level link. These are intentionally more bespoke because they render real data (price, beds/baths, date, rating).

**Rule:** if a new section needs an icon+heading+copy card or a heading+copy+CTA card, import and use the existing macro. Do not hand-roll a new CSS class that duplicates `feature_card` or `link_card` visually (this happened with `.sell-approach-card`, `.sell-marketing-card`, and `.transparency-item` — see UX audit §5.1 — do not repeat the pattern).

All cards share: `var(--radius)` or `var(--radius-lg)` corners, `var(--shadow-sm)` at rest, `var(--shadow-md)` + subtle `translateY(-3px)` lift on hover/focus-visible.

---

## 8. Navigation

- **Structure:** top utility bar (phone, email, DRE number) → primary header (logo, nav, mobile toggle). The primary nav is the approved 9-item set from `PROJECT_CONTEXT.md` (Home, Buy, Sell, Communities, Intelligence Center, Financing, Tools and Resources, About, Contact) — **labels and order are approved and require Madhu sign-off to change.**
- **Active state:** the current route gets both `class="active"` and `aria-current="page"` — set via `{% set path = request.url.path %}` and `path.startswith(...)` checks in `header.html`. Any new route must follow this pattern, not a hardcoded comparison.
- **Contact** is styled as `.nav-cta` (filled red pill) — it is the one nav item that is also a call-to-action, and stays visually distinct from the other 8 text links.
- **Mobile menu:** hamburger toggle below `768px`, controlled by `main.js` via `classList.toggle('open')` + synced `aria-expanded`/`aria-label`. Closes on outside click and `Escape` (focus returns to the toggle button) — any change to menu behavior must preserve both of these.
- **Tablet rule (new):** the primary nav must remain legible and non-overlapping from `769px` through `1024px`. Because the audit found this range underspecified (Finding 2.2), any nav-affecting CSS change must be verified at `834px` (iPad Pro 11") and `1024px` (iPad Pro 12.9") in addition to the standard 768/1024/1440 checks in §16.
- **Breadcrumbs:** `.breadcrumb`/`.breadcrumb a` are styled for use **only** on a dark `.page-hero` background (white text at reduced opacity). Any breadcrumb placed on a light/white section must use a scoped override (e.g., `.property-detail .breadcrumb a { color: var(--gold); }`) — never assume the base breadcrumb color works on every background.

---

## 9. Header

- `site-header` is a two-tier header: a slim dark utility bar (contact info + DRE number, always visible) sitting above the primary nav bar (logo + links).
- The header is sticky (`#navbar`) and gains a `.scrolled` state via `main.js` scroll listener at `scrollY > 20` — used for subtle shrink/shadow treatment.
- The brand mark is three stacked spans (`brand-kicker` / `brand-name` / `brand-sub`) — this exact structure is required wherever the logo appears (footer excluded, which uses its own `footer-logo` treatment) so the wordmark stays pixel-consistent.

---

## 10. Footer

- Four-column grid (`footer-grid`): Brand+description, Explore, Resources, Contact — collapses to 2 columns at `1024px`, 1 column at `480px`.
- Every footer link list mirrors a subset of the approved primary navigation plus secondary utility pages (Home Valuation, Testimonials) — do not add a footer link to a page that isn't also reachable from primary nav or a clearly-related utility page.
- Bottom bar (`footer-bottom`) always carries: copyright year + entity name, personal DRE number, brokerage DRE number, and "Equal Housing Opportunity" — this is a compliance line, not decorative copy, and must not be removed or shortened.
- Address and phone in the footer use `<address>` and `tel:`/`mailto:` links respectively — preserve semantic markup when editing.

---

## 11. Images & Photography

- **Approved photo placement is fixed** (`PROJECT_CONTEXT.md`): Hero → Red Dress Hero, About → White Suit, Why Work With Madhu → Red Desk, Moments That Matter → Standing Burgundy, Final CTA → White Blazer Holding Key. Any section using imagery of Madhu outside this list, or reassigning one of these five photos to a different section, requires Madhu approval.
- **No stock photography of people stands in for Madhu or for clients.** Testimonial avatars, agent photography, and any "team"-style imagery must be real, approved photography — not Unsplash/randomuser.me placeholders. (This is a hard rule going forward, not just a fix for the issues already found — see §22.)
- **Property/location photography** may use placeholder imagery only while explicitly marked as pending (see §21 Placeholder Rules) — never presented as if it were a real listing photo.
- **Every `<img>` must declare `width` and `height`** (matching intrinsic aspect ratio) to prevent layout shift, plus `loading="lazy"` unless it's above-the-fold (hero images use `fetchpriority="high"` instead, never lazy-loaded).
- **`alt` text** describes the actual photo content and must be specific to the entity shown (a property address, not a generic "Kitchen"/"Living Room" reused across every listing).
- Decorative-only visuals (SVG icons inside `feature_card`/icon rows) get `aria-hidden="true"`; meaningful icons get a real label.

---

## 12. Accessibility

- **Contrast:** every text/background pairing must be checked against WCAG AA (4.5:1 normal text, 3:1 large text/18px+bold) *for the actual rendered combination*, not assumed from a component's most common use. A component styled for one background (e.g., `.page-hero` on dark) must not be reused on a different background (e.g., `.page-hero--foundation` on ivory) without re-verifying contrast — this is the single most important rule in this document, directly addressing the audit's top finding.
- **Focus:** the global `:focus-visible { outline: 3px solid var(--gold); outline-offset: 3px; }` must remain unremoved; any custom interactive component must either inherit this or define an equally visible focus state.
- **Skip link:** `base.html`/`header.html`'s "Skip to main content" link plus `<main id="main-content">` must be present on every page template.
- **Landmarks:** use `aria-labelledby` pointing at the section's own heading `id` for every `<section>` (established pattern throughout `index.html`) — apply the same pattern to any new section.
- **Motion:** respect `prefers-reduced-motion` (already global at the bottom of `style.css`) — any new animation/transition must be covered by that query, not exempted.
- **Forms:** label-for/id pairing and `required` are mandatory (§6); any custom form control (like the mortgage calculator's affix inputs) needs an equivalent accessible name.

---

## 13. Animation

- Transitions are short and functional: `--transition: 0.25s ease` is the default for hover/focus state changes (color, background, border, transform, box-shadow). Do not introduce a different default duration without reason.
- Card/image hover lift: `translateY(-3px)` + shadow upgrade — this is the one "delight" motion pattern approved for interactive cards; don't invent new hover motion styles (scale, rotate, skew) without a specific design reason.
- Scroll-reveal (`main.js` `IntersectionObserver` fade/translate-in on `.property-card, .neighborhood-card, .testimonial-card, .blog-card`) is the only scroll-triggered animation pattern; extend the existing selector list rather than writing a new observer for a new card type.
- All animation/transition rules must be neutralized under `@media (prefers-reduced-motion: reduce)` (already enforced globally — verify new keyframes fall under `animation-duration: 0.01ms !important` catch-all).

---

## 14. Responsive Breakpoints

Three breakpoints are used consistently and must remain the only breakpoints introduced without strong justification:

| Breakpoint | Trigger | Primary purpose |
|---|---|---|
| Desktop | default (no query) | Full multi-column layouts, visible primary nav |
| `max-width: 1024px` (tablet) | grids drop to 2 columns, two-column heroes may stack | **Nav is not currently addressed here — new nav-affecting CSS should close this gap (§8).** |
| `max-width: 768px` (mobile) | grids drop to 1 column, primary nav becomes hamburger, `.section` padding compresses to `56px` |
| `max-width: 480px` (small mobile) | fine-tuning only — form padding, footer to 1 column |

**Rule:** a new component's responsive behavior is defined at all three breakpoints in the same place it's introduced (don't leave a component desktop-only and assume it'll "just work" — every grid audited that skipped a breakpoint step produced a visible defect).

---

## 15. SEO Presentation

- **Every template must override `{% block title %}` and `{% block meta_description %}`.** No template inherits the homepage's generic description — that is a defect, not an acceptable default (see UX audit §9.2).
- **Dynamic routes** (blog posts, listings) must produce a description derived from the record (excerpt, address + price), not a static string.
- **Required, currently missing, and owed to a future PR:** `robots.txt`, `sitemap.xml`, canonical `<link>` per page, Open Graph + Twitter Card meta (title, description, image, url), and `RealEstateAgent`/`LocalBusiness` JSON-LD in `base.html` using the contact details already present in `partials/footer.html`.
- **Placeholder pages** (`page_placeholder.html`) correctly ship `<meta name="robots" content="noindex, nofollow">` — this must stay in place until a page is actually complete, and must be the first thing removed when a placeholder page graduates to real content.

---

## 16. Component Naming

- **CSS classes:** kebab-case, section-prefixed for anything not a shared primitive — e.g., `sell-hero`, `sell-approach-grid`, `valuation-step`, `detail-gallery`. Shared primitives (`.btn`, `.card`, `.section`, `.container`, `.form-group`) carry no page prefix and must never be redefined inside a page-specific block.
- **BEM-flavored modifiers:** `--` for variants (`.editorial-grid--three`, `.page-hero--foundation`, `.link-card-grid--three`), not a second standalone class. Continue this convention for new variants instead of inventing a new naming scheme.
- **Jinja macros:** verb-free, noun_case names describing what they render (`feature_card`, `link_card`) — parameters are the content, never markup.
- A class is a **shared primitive** (goes in the base rules near the top of `style.css`) if it's used on 2+ page types; it's **page-scoped** (goes in that page's own comment block) if it's only used on one route.

---

## 17. Jinja Conventions

- All pages `{% extends "base.html" %}` and only ever override `title`, `meta_description`, `extra_head`, `content`, and `extra_scripts` — no other blocks exist in `base.html`, and none should be added without updating this document.
- Shared markup (header, footer) is `{% include %}`, not copy-pasted — this is already correct and must stay that way.
- Reusable content patterns (card-shaped UI, repeated across ≥2 pages) become a macro in `templates/macros/`, imported explicitly at the top of the template (`{% from "macros/cards.html" import feature_card, link_card %}`), never copy-pasted markup.
- Route-driven pages (`listing_detail.html`, `blog_post.html`) always guard for the missing-record case (`{% if property %} ... {% else %} not found ... {% endif %}`) — this pattern is established and must be followed for any new record-detail page.
- Active-nav-state logic (`{% set path = request.url.path %}`) lives once, in `header.html` — do not duplicate path-comparison logic in individual page templates.

---

## 18. CSS Organization

`static/css/` is split into 8 files, loaded by `base.html` in this exact order (later files may override earlier ones at equal specificity, so the order is load-bearing):

| Order | File | Contents |
|---|---|---|
| 1 | `tokens.css` | `:root` — every color, font, shadow, radius, and transition custom property. Nothing else. |
| 2 | `base.css` | Reset, raw element defaults (`body`, `h1-h6`, `a`, `img`, `ul`, `button`, form elements), skip-link, `:focus-visible`. |
| 3 | `layout.css` | `.container`, `.section`, and grid *mechanics* shared across ≥2 pages (`.editorial-grid`, `.link-card-grid`, `.properties-grid`). No visual/card styling. |
| 4 | `header-footer.css` | Top bar, primary nav, mobile menu trigger, footer. |
| 5 | `components.css` | Section headers, buttons, `.page-hero` family, all card components (editorial/link/property/testimonial/blog), and every page-specific (non-home) section block: About, Contact, Sell, Listing Detail, Blog, Testimonials, Home Valuation, Tools hero. |
| 6 | `home.css` | Sections unique to the approved homepage (`index.html`) only. |
| 7 | `forms.css` | Shared form-field styles, the listings filter bar, contact/valuation forms, and the mortgage calculator widget. |
| 8 | `responsive.css` | **Every** `@media` block, consolidated one-per-breakpoint (1024px, 768px, 480px, `prefers-reduced-motion`), sub-commented by which file each selector belongs to. Must always load last. |

**Rules:**
1. A class used by only one page's markup belongs in `components.css` (or `home.css` if that page is the homepage) even if it's visually a "card" or "grid" — reserve `layout.css` for mechanics genuinely reused across pages.
2. All responsive overrides go in `responsive.css`, grouped under the correct breakpoint, never as a new `@media` block inside another file — this avoids the fragmentation the original single-file stylesheet had (the same breakpoint was previously declared 2–3 times in different places).
3. **No inline `style=""` attributes in templates for anything expressible as a class** (color, spacing, typography, shadows, borders, backgrounds). Inline styles are reserved for genuinely dynamic, per-instance values only (e.g., a server-computed background-image URL). This is a hard rule going forward — the audit found six templates violating it, and it is the direct cause of most visual-consistency defects found.
4. Every new custom property, class, or breakpoint value must reuse an existing token/scale value (colors from §1, spacing from §3, breakpoints from §14) unless there is no existing value that fits — in which case, add it to `tokens.css`, not inline.
5. Before adding a new class, check it isn't already unused elsewhere in the file you're editing — a 2026 cleanup pass removed 47 dead classes (an orphaned hero-search widget, market-trends chart panel, tab-switcher, CTA cards, and neighborhoods grid that no template ever rendered) that had accumulated from earlier iterations never fully wired up or fully removed.

---

## 19. Future Page Template Rules

When building a new page (e.g., completing Buy, Communities, Intelligence Center, or Financing):

1. Start from `base.html` + the closest existing analog page (a resource/tool page most resembles `tools_resources.html`; a listing-style page most resembles `listings.html`), not from a blank template.
2. Reuse `.page-hero` (dark) for standard interior pages, or `.page-hero--foundation` only once its text-color pairing is fixed (§1, §12) — do not introduce a third hero variant without adding it to this document.
3. Every content block is a `.section` inside a `.container`, using existing grid classes (§4) before inventing a new one.
4. Every new form follows §6. Every new card follows §7. Every new CTA follows §5.
5. Meta title + description are written for that page specifically (§15) before the page ships.
6. Run the page through the accessibility checklist in §12 (contrast on its actual background, focus states, landmark labeling) before marking it complete — not after.

---

## 20. Placeholder Rules

- A page or section that is not yet built uses `page_placeholder.html` (or, for a partial section like homepage Featured Communities, an explicit placeholder component such as `.community-image-placeholder`) — never fake/mock content dressed up as real.
- Every placeholder must be **visually and textually honest** that it is a placeholder (e.g., "Local photography pending approval," "This approved page is being prepared for the next implementation review") — do not remove the disclosure copy to make a page look more finished than it is.
- Placeholder pages carry `noindex, nofollow` until they contain real content (§15).
- A placeholder graduates to real content only when the underlying data/photography/copy has been verified and, where applicable, approved by Madhu (§21) — a placeholder must never be silently replaced with invented content to make it "look done."

---

## 21. Verified-Data Rules

Per `AGENTS.md`: **never invent market statistics, testimonials, or transaction history — use verified data only.** Concretely:

- No testimonial (name, quote, outcome, photo) may appear on the site unless it is a real client testimonial Madhu has provided and approved. This applies equally to `app/data/mock_testimonials.py`-style data files and to hardcoded template markup (`sell.html`'s testimonial section is an example of the latter and is a current violation — see UX audit Finding 1.2).
- No aggregate statistic ("500+ homes sold," "$1B+ in transactions," "4.9★ rating," "98% referral rate") may be displayed unless it is sourced from a verified figure Madhu has signed off on. Until verified, the section must be hidden (the homepage's `<section class="testimonial-preview" ... hidden>` is the correct pattern) rather than populated with a placeholder number.
- Mock/demo data (`app/data/mock_properties.py`, `app/data/mock_testimonials.py`, blog post content in `app/routers/blog.py`) is acceptable **only** for local development and structural design work — it must never reach a production deployment. Any module prefixed `mock_` is a signal that its contents are ineligible for launch and must be swapped for verified data or an approved integration (MLS/IDX, Follow Up Boss, CMS) before go-live.
- Quotes attributed directly to Madhu (e.g., a pull-quote block) must be quotes Madhu actually said/approved — never authored on her behalf and presented as a direct quote.

---

## Change Log

This document should be updated whenever a UX audit finding results in a new standing rule, or whenever a genuinely new pattern (not covered above) is introduced and approved. Do not let page-specific implementation drift from what's documented here — if a page needs to deviate, update this document in the same change, with the reasoning noted.
