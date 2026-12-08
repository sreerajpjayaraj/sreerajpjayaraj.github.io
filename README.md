# Sreeraj Puthiyedath - Portfolio & Technical Blog

A modern, high-performance developer portfolio and technical blog built with **Astro SSG**, **Tailwind CSS**, and an automated **AI Content Generator** powered by Google Gemini.

Hosted on [GitHub Pages](https://sreerajpjayaraj.github.io).

---

## Features

- **Blazing Fast (Zero-JS Content Pages)**: Pure pre-rendered static HTML with zero runtime JavaScript overhead on content pages.
- **Full SEO & Discoverability**:
  - Auto-generated `sitemap-index.xml` via `@astrojs/sitemap`.
  - Auto-generated RSS 2.0 feed (`/rss.xml`) via `@astrojs/rss`.
  - Schema.org JSON-LD (`Person` on Homepage, `BlogPosting` on Articles).
  - Open Graph and Twitter Cards with large image previews.
  - Semantic HTML5 with search-engine-friendly URLs (`/blog/<slug>/`).
- **Interactive Blog & Search**:
  - Filterable by tags (Drupal, Shopify, AI & ML, Architecture, Web Performance, Frontend).
  - Instant client-side search across titles, descriptions, and tags.
- **Periodic AI Blog Generator**:
  - GitHub Actions cron workflow (`.github/workflows/ai-blog-generator.yml`) publishes technical articles weekly and automatically triggers site rebuild & deployment.
  - Powered by Google Gemini API.

---

## Project Structure

```text
├── .github/
│   └── workflows/
│       ├── deploy.yml               # GitHub Pages deployment workflow
│       └── ai-blog-generator.yml    # Weekly automated AI article publisher + deploy
├── public/                          # Static assets (images, favicons, robots.txt)
├── scripts/
│   └── generate_post.py             # Python script for AI post generation
├── src/
│   ├── components/                  # Navbar, Hero, About, Skills, Experience, BlogCard, Contact, Footer
│   ├── content/
│   │   └── blog/                    # Markdown articles with YAML frontmatter
│   ├── layouts/                     # BaseLayout (SEO), BlogPostLayout
│   ├── pages/                       # index.astro, blog/index.astro, blog/[...slug].astro, rss.xml.js
│   ├── styles/                      # Tailwind CSS v4 & custom theme variables
│   └── content.config.ts            # Type-safe Zod schema validation
└── astro.config.mjs                 # Astro configuration & integrations
```

---

## Local Development

### 1. Install Dependencies
```bash
npm install
```

### 2. Start Dev Server
```bash
npm run dev
```
Open `http://localhost:4321` in your browser.

### 3. Build & Preview Production Output
```bash
npm run build
npm run preview
```

---

## Generating Blog Posts Locally

You can generate new technical articles on demand using the included Python generator:

```bash
# Set your Gemini API key (optional; uses fallback template without a key)
export GEMINI_API_KEY="your_api_key_here"

# Run generator
python scripts/generate_post.py
```

The script picks an architectural topic, drafts the article in Markdown with frontmatter, and saves it into `src/content/blog/`. Run `npm run build` to compile it.

---

## GitHub Pages Deployment Setup

1. In your GitHub repository, go to **Settings** > **Pages**.
2. Under **Build and deployment > Source**, select **GitHub Actions**.
3. Push to `master` — `.github/workflows/deploy.yml` will build Astro and publish `./dist` to GitHub Pages automatically.
4. (Optional) For automated weekly AI blog posts, add your Gemini API Key in **Settings** > **Secrets and variables** > **Actions** as `GEMINI_API_KEY`.
