#!/usr/bin/env python3
"""
AI Blog Post Generator for Sreeraj Puthiyedath's Portfolio.
Generates descriptive, production-grade technical articles using Google Gemini.
Can be executed locally or automatically via GitHub Actions.
"""

import datetime
import json
import math
import os
import random
import re
import sys
import urllib.error
import urllib.request

TOPIC_POOL = [
    {
        "topic": "Drupal 11 Architecture & Modern PHP 8.3 Patterns",
        "focus": "Dependency injection, attributes over annotations, Twig components, and upgrade readiness for enterprise teams.",
        "tags": ["Drupal", "PHP", "Architecture", "Backend"],
        "slug": "drupal-11-architecture-php-patterns",
    },
    {
        "topic": "Headless Shopify Storefronts with Storefront API & GraphQL",
        "focus": "Cart mutations, edge caching product queries, checkout handoff, and Core Web Vitals optimization for e-commerce.",
        "tags": ["Shopify", "E-Commerce", "GraphQL", "Architecture"],
        "slug": "headless-shopify-storefront-api-graphql",
    },
    {
        "topic": "Securing Headless CMS Architectures: OAuth2, CORS, and Token Invalidation",
        "focus": "JWT rotation, strict CORS policies, preview-mode auth, and rate limiting for decoupled backends.",
        "tags": ["Web Security", "Headless CMS", "Architecture", "API"],
        "slug": "securing-headless-cms-architectures",
    },
    {
        "topic": "Optimizing Redis and Varnish Caching for High-Concurrency Drupal",
        "focus": "Cache tags, cache contexts, VCL configuration, stale-while-revalidate, and measuring TTFB improvements.",
        "tags": ["Performance", "Drupal", "DevOps", "Caching"],
        "slug": "redis-varnish-caching-drupal",
    },
    {
        "topic": "Modern Jamstack with Astro SSG: Why Islands Architecture Outperforms Monoliths",
        "focus": "Zero-JS static rendering, partial hydration islands, content collections, and SEO advantages.",
        "tags": ["Astro", "Jamstack", "Frontend", "Web Performance"],
        "slug": "astro-islands-architecture-performance",
    },
    {
        "topic": "AI Content Generation Pipelines for E-Commerce: Images, Video & SEO Articles",
        "focus": "Combining Gemini, AI image/video generation, and automated publishing workflows for Shopify and CMS platforms.",
        "tags": ["AI & ML", "Automation", "Shopify", "Content Generation"],
        "slug": "ai-content-generation-pipelines-ecommerce",
    },
    {
        "topic": "GraphQL vs JSON:API: Choosing the Right Strategy for Decoupled Content Hubs",
        "focus": "Over-fetching vs under-fetching, HTTP caching with CDN surrogate keys, schema governance, and team productivity.",
        "tags": ["GraphQL", "API", "Drupal", "Architecture"],
        "slug": "graphql-vs-json-api-content-hubs",
    },
]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:70] or f"article-{datetime.date.today().isoformat()}"


def get_existing_slugs(blog_dir: str) -> set[str]:
    if not os.path.exists(blog_dir):
        return set()
    return {
        os.path.splitext(f)[0]
        for f in os.listdir(blog_dir)
        if f.endswith(".md") or f.endswith(".mdx")
    }


def estimate_reading_time(markdown_text: str) -> str:
    body = re.sub(r"^---[\s\S]*?---\s*", "", markdown_text, count=1)
    words = len(re.findall(r"\b\w+\b", body))
    minutes = max(3, math.ceil(words / 200))
    return f"{minutes} min read"


def update_reading_time(markdown_text: str) -> str:
    reading_time = estimate_reading_time(markdown_text)
    if re.search(r"^readingTime:\s*.*$", markdown_text, flags=re.MULTILINE):
        return re.sub(
            r"^readingTime:\s*.*$",
            f'readingTime: "{reading_time}"',
            markdown_text,
            count=1,
            flags=re.MULTILINE,
        )
    return markdown_text


def generate_via_gemini(api_key: str, topic_info: dict) -> str:
    focus_line = topic_info.get(
        "focus",
        "Practical architecture, implementation details, trade-offs, and business impact.",
    )
    prompt = f"""You are Sreeraj Puthiyedath — a Project Manager and Senior Web Architect with 12+ years of experience in Drupal, Shopify E-Commerce, Full-Stack Web Development, and AI Content & Workflow Automation.

Write a deeply descriptive, authoritative, practical technical article on:
"{topic_info['topic']}"

Focus & Key Points to Cover:
{focus_line}

Tags: {', '.join(topic_info['tags'])}

Strict Requirements:
1. Length: Write 1,200 to 1,800 words so the article is genuinely thorough and insightful.
2. Output Format: Return ONLY valid Markdown starting directly with YAML frontmatter delimited by --- (do NOT wrap the whole response in ```markdown fences).
3. Frontmatter must strictly include:
---
title: "{topic_info['topic']}"
description: "A compelling 1-2 sentence technical summary highlighting the problem solved and key takeaway."
pubDate: {datetime.date.today().isoformat()}
tags: {json.dumps(topic_info['tags'])}
author: "Sreeraj Puthiyedath"
readingTime: "7 min read"
---
4. Required Article Structure:
   - **Introduction & Business Context**: Explain the real-world engineering or business challenge (why CTOs, teams, or e-commerce brands care).
   - **Architecture Overview**: Include a clean ASCII architecture/flow diagram inside a ```text block.
   - **Deep-Dive Implementation**: Walk through step-by-step patterns with realistic, production-ready code or config snippets (using proper language tags like ```php, ```javascript, ```graphql, ```yaml, ```bash).
   - **Trade-offs & Comparison Table**: Include a concise Markdown comparison table comparing approaches, performance, or complexity.
   - **Common Pitfalls & Production Checklist**: Cover caching, security, edge cases, and concrete best practices.
   - **Summary & Next Steps**: End with actionable takeaways."""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 8192},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            candidate = res_data["candidates"][0]["content"]["parts"][0]["text"]
            text = candidate.strip()
            if text.startswith("```markdown"):
                text = text[len("```markdown") :].strip()
            elif text.startswith("```"):
                text = text[3:].strip()
            if text.endswith("```"):
                text = text[:-3].strip()
            return update_reading_time(text)
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"Gemini API Error {e.code}: {error_body}", file=sys.stderr)
        raise


def generate_fallback_post(topic_info: dict) -> str:
    today = datetime.date.today().isoformat()
    focus_line = topic_info.get(
        "focus",
        "Architectural design patterns, performance trade-offs, and production best practices.",
    )
    content = f"""---
title: "{topic_info['topic']}"
description: "Exploring architectural design patterns, implementation strategies, and production trade-offs for {topic_info['topic']}."
pubDate: {today}
tags: {json.dumps(topic_info['tags'])}
author: "Sreeraj Puthiyedath"
readingTime: "4 min read"
---

## Introduction & Business Context

As digital platforms scale across content hubs and e-commerce storefronts, engineering and project leadership teams must balance delivery speed with long-term maintainability. In this guide, we examine **{topic_info['topic']}**, focusing on: {focus_line}

## Core Engineering Pillars

Building resilient systems consistently comes down to three architectural pillars:

1. **Modularity & Maintainability**: Separating domain logic from presentation layers allows teams to iterate independently without regressions.
2. **Edge & Cache Performance**: Combining reverse-proxy caching, granular invalidation tags, and static generation keeps Time to First Byte (TTFB) low under traffic spikes.
3. **Observability & Governance**: Structured logging, automated CI checks, and Core Web Vitals monitoring surface bottlenecks before customers experience them.

## Production Checklist

- Enforce strict API contracts and validation boundaries between services.
- Implement tag-based cache invalidation instead of blunt full-cache flushes.
- Automate build, lint, and Lighthouse checks in CI/CD pipelines.
"""
    return update_reading_time(content)


def main() -> None:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blog_dir = os.path.join(base_dir, "src", "content", "blog")
    os.makedirs(blog_dir, exist_ok=True)

    existing_slugs = get_existing_slugs(blog_dir)
    custom_topic = os.environ.get("CUSTOM_TOPIC", "").strip()
    custom_focus = os.environ.get("CUSTOM_FOCUS", "").strip()

    if custom_topic:
        base_slug = slugify(custom_topic)
        slug = base_slug if base_slug not in existing_slugs else f"{base_slug}-{datetime.date.today().isoformat()}"
        selected = {
            "topic": custom_topic,
            "focus": custom_focus or "Practical architecture, implementation examples, trade-offs, and production takeaways.",
            "tags": ["Architecture", "Web Development", "Engineering"],
            "slug": slug,
        }
    else:
        available_topics = [t for t in TOPIC_POOL if t["slug"] not in existing_slugs]
        if not available_topics:
            timestamp = datetime.date.today().strftime("%Y-%m-%d")
            selected = {
                "topic": f"Engineering Insights: Scalable Web Systems ({timestamp})",
                "focus": "Modern CMS, headless commerce, performance optimization, and AI-assisted delivery.",
                "tags": ["Architecture", "Web Development", "Engineering"],
                "slug": f"engineering-insights-{timestamp}",
            }
        else:
            selected = random.choice(available_topics)

    print(f"Selected Topic: {selected['topic']}")
    print(f"Slug: {selected['slug']}")

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    force_fallback = "--demo" in sys.argv or "--dry-run" in sys.argv

    if api_key and not force_fallback:
        print("Generating descriptive article with Google Gemini API...")
        try:
            content = generate_via_gemini(api_key, selected)
        except Exception as e:
            print(f"Failed to generate via Gemini ({e}). Falling back to template...", file=sys.stderr)
            content = generate_fallback_post(selected)
    else:
        if not api_key:
            print(
                "WARNING: GEMINI_API_KEY secret is not set. Using fallback template! "
                "Add GEMINI_API_KEY in GitHub Settings -> Secrets and variables -> Actions for full AI articles."
            )
        content = generate_fallback_post(selected)

    target_file = os.path.join(blog_dir, f"{selected['slug']}.md")
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

    print(f"Success! Generated article at: {target_file}")


if __name__ == "__main__":
    main()
