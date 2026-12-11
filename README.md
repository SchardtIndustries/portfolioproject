# Schardt Industries

The public Schardt Industries website. A responsive, multi-page static site built with semantic HTML, CSS, and progressive JavaScript. No build step or frontend framework is required.

## Preview locally

```bash
python3 -m http.server 8080
```

Open http://localhost:8080. Form submissions require Netlify hosting; the local server previews the forms but does not process submissions.

## Design

The visual identity follows the Schardt Industries logo: graphite black, metallic silver, and red. `css/styles.css` contains the shared design system and responsive layouts. `js/main.js` handles mobile navigation, scroll reveals, and the footer year. Motion respects reduced-motion preferences, and content and navigation remain accessible without JavaScript.

All HTML pages share the branded header and footer. Existing product links, Netlify form names, submission actions, and careers functionality are retained. Careers setup is documented in `docs/careers.md`.

## Search and AI discovery

Public pages include canonical URLs and social metadata. The homepage describes the company with Organization structured data. `sitemap.xml` lists public pages; submission confirmation pages are marked noindex.

`llms.txt` follows the proposal at https://llmstxt.org/ and links to clean Markdown versions of the public pages. `llms-full.txt` collects the text in one file; `llm.txt` provides a compatibility copy of the index. `ai.txt` is an informational pointer, not an access-control standard. Crawler access remains in `robots.txt`. These discovery files do not guarantee inclusion in search or AI responses.

After changing public content, regenerate these files:

```bash
python3 scripts/generate-discovery.py
```

## Public text-file inventory

| File | Purpose |
| --- | --- |
| `ai.txt` | Informational entry point to AI-readable content |
| `llms.txt` | Main curated company, product, and site-information index |
| `llm.txt` | Compatibility copy of `llms.txt` |
| `llms-full.txt` | Combined public-page content |
| `humans.txt` | Founder, company credits, and website details |
| `people.txt` | Compatibility copy of `humans.txt` |
| `robots.txt` | Crawler access and XML sitemap location |
| `.well-known/security.txt` | Security reporting contact, following RFC 9116 |
| `security.txt` | Root-level compatibility copy of the security contact |
| `sitemap.txt` | Plain-text public URL list; `sitemap.xml` remains the primary sitemap |

The discovery generator maintains all these files, the Markdown page copies, and the XML sitemap. Every HTML page links to the credits file using `rel="author"`. Public pages also link to the AI index and their Markdown representation.

The security contact uses the existing company email. Review its contact details and renew its expiration **before December 1, 2027** in `scripts/generate-discovery.py`. It does not publish a bounty, response-time promise, or testing authorization.

References: [humans.txt convention](https://humanstxt.org/Standard.html), [security.txt / RFC 9116](https://www.rfc-editor.org/rfc/rfc9116.html), [robots.txt guidance](https://developers.google.com/search/docs/crawling-indexing/robots/intro).

## Social sharing

Each public page has a branded 1200 × 630 PNG social card under `assets/social/`, with editable SVG sources. Product, company, careers, and contact links use their own headlines. Open Graph and Twitter metadata include page-specific titles, descriptions, image dimensions, and image alt text.

To regenerate the cards and metadata (requires Inkscape):

```bash
python3 scripts/generate-social.py
```

Then run `python3 scripts/generate-discovery.py` if page text or descriptions changed. Social image filenames include a version suffix; increment it in the generator when replacing already-published cards. Preview images become public only after deployment.

## Deployment

GitHub pushes trigger deployment. Keep review changes local until deployment is explicitly authorized. Do not push as part of local design work.
