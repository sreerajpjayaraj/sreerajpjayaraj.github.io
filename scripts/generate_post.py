#!/usr/bin/env python3
"""
AI Blog Post Generator for Sreeraj Puthiyedath's Portfolio.
Generates production-grade technical articles using Google Gemini.
Can be executed locally or automatically via GitHub Actions.
"""

import datetime
import json
import os
import random
import sys
import urllib.error
import urllib.request

TOPIC_POOL = [
    {
        "topic": "Drupal 11 Architecture & Modern PHP 8.3 Patterns",
        "tags": ["Drupal", "PHP", "Architecture", "Backend"],
        "slug": "drupal-11-architecture-php-patterns",
    },
    {
        "topic": "Headless Shopify Storefronts with Storefront API & GraphQL",
        "tags": ["Shopify", "E-Commerce", "GraphQL", "Architecture"],
        "slug": "headless-shopify-storefront-api-graphql",
    },
    {
        "topic": "Securing Headless CMS Architectures: OAuth2, CORS, and Token Invalidation",
        "tags": ["Web Security", "Headless CMS", "Architecture", "API"],
        "slug": "securing-headless-cms-architectures",
    },
    {
        "topic": "Optimizing Redis and Varnish Caching for High-Concurrency Drupal",
        "tags": ["Performance", "Drupal", "DevOps", "Caching"],
        "slug": "redis-varnish-caching-drupal",
    },
    {
        "topic": "Modern Jamstack with Astro SSG: Why Islands Architecture Outperforms Monoliths",
        "tags": ["Astro", "Jamstack", "Frontend", "Web Performance"],
        "slug": "astro-islands-architecture-performance",
    },
    {
        "topic": "Building Autonomous AI Content Workflows with Gemini API and GitHub Actions",
        "tags": ["AI & ML", "Automation", "Gemini", "CI/CD"],
        "slug": "autonomous-ai-content-workflows-gemini",
    },
    {
        "topic": "GraphQL vs JSON:API: Choosing the Right Strategy for Decoupled Content Hubs",
        "tags": ["GraphQL", "API", "Drupal", "Architecture"],
        "slug": "graphql-vs-json-api-content-hubs",
    },
]


def get_existing_slugs(blog_dir: str) -> set[str]:
    if not os.path.exists(blog_dir):
        return set()
    return {
        os.path.splitext(f)[0]
        for f in os.listdir(blog_dir)
        if f.endswith(".md") or f.endswith(".mdx")
    }


def generate_via_gemini(api_key: str, topic_info: dict) -> str:
    prompt = f"""You are an elite software engineer and web architect specializing in Drupal, Shopify e-commerce, modern JavaScript, Web Performance, and AI workflows writing for Sreeraj Puthiyedath's engineering blog.

Write an in-depth, authoritative, practical technical blog post on the topic:
"{topic_info['topic']}"

Tags: {', '.join(topic_info['tags'])}

Requirements:
1. Return ONLY valid Markdown starting with YAML frontmatter delimited by ---.
2. Frontmatter must strictly include:
---
title: "{topic_info['topic']}"
description: "A comprehensive 1-2 sentence technical summary of the article."
pubDate: {datetime.date.today().isoformat()}
tags: {json.dumps(topic_info['tags'])}
author: "Sreeraj Puthiyedath"
readingTime: "6 min read"
---
3. Article body must include:
   - Clear architectural explanations and trade-offs.
   - Code snippets with appropriate language tags (e.g. ```php, ```javascript, ```yaml, ```bash).
   - Practical real-world takeaways.
   - Professional, engaging engineering tone.
Do not wrap the entire output in ```markdown ticks. Start directly with ---."""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 3000},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            candidate = res_data["candidates"][0]["content"]["parts"][0]["text"]
            text = candidate.strip()
            if text.startswith("```markdown"):
                text = text[len("```markdown") :].strip()
            if text.endswith("```"):
                text = text[:-3].strip()
            return text
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"Gemini API Error {e.code}: {error_body}", file=sys.stderr)
        raise


def generate_fallback_post(topic_info: dict) -> str:
    today = datetime.date.today().isoformat()
    return f"""---
title: "{topic_info['topic']}"
description: "Exploring architectural design patterns, trade-offs, and best practices in modern web development and decoupled systems."
pubDate: {today}
tags: {json.dumps(topic_info['tags'])}
author: "Sreeraj Puthiyedath"
readingTime: "5 min read"
---

## Introduction

As web ecosystems scale in complexity, engineering teams must continuously evaluate architectural trade-offs between monolithic efficiency and decoupled flexibility. In this article, we explore critical considerations around **{topic_info['topic']}**.

## Core Engineering Principles

Building resilient architectures requires addressing three fundamental pillars:

1. **Maintainability**: Separating domain logic from presentation layers ensures modularity and independent deployments.
2. **Performance**: Leveraging edge caching, asset preloading, and static site generation (SSG) to minimize Time to First Byte (TTFB).
3. **Observability**: Implementing structured logging and telemetry to proactively monitor system health and Core Web Vitals.

## Key Takeaways

- Implement granular cache invalidation using entity tags.
- Choose contract-first APIs (OpenAPI / GraphQL) to decouple client release cycles.
- Monitor Core Web Vitals metrics in real-world user monitoring (RUM) pipelines.
"""


def main() -> None:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blog_dir = os.path.join(base_dir, "src", "content", "blog")
    os.makedirs(blog_dir, exist_ok=True)

    existing_slugs = get_existing_slugs(blog_dir)
    available_topics = [t for t in TOPIC_POOL if t["slug"] not in existing_slugs]

    if not available_topics:
        timestamp = datetime.date.today().strftime("%Y-%m-%d")
        selected = {
            "topic": f"Engineering Insights: Scalable Web Systems ({timestamp})",
            "tags": ["Architecture", "Web Development", "Engineering"],
            "slug": f"engineering-insights-{timestamp}",
        }
    else:
        selected = random.choice(available_topics)

    print(f"Selected Topic: {selected['topic']}")
    print(f"Slug: {selected['slug']}")

    api_key = os.environ.get("GEMINI_API_KEY")
    force_fallback = "--demo" in sys.argv or "--dry-run" in sys.argv

    if api_key and not force_fallback:
        print("Generating article with Google Gemini API...")
        try:
            content = generate_via_gemini(api_key, selected)
        except Exception as e:
            print(f"Failed to generate via Gemini ({e}). Falling back to template...", file=sys.stderr)
            content = generate_fallback_post(selected)
    else:
        if not api_key:
            print("Notice: GEMINI_API_KEY not found in environment. Using fallback generator.")
        content = generate_fallback_post(selected)

    target_file = os.path.join(blog_dir, f"{selected['slug']}.md")
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

    print(f"Success! Generated article at: {target_file}")


if __name__ == "__main__":
    main()
