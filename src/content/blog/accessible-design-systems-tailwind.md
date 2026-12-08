---
title: "Building Accessible Design Systems with Tailwind CSS and Semantic HTML"
description: "Exploring architectural design patterns, WCAG contrast standards, keyboard navigation, and accessible component primitives."
pubDate: 2026-09-07
tags: ["Accessibility", "UI/UX", "Tailwind CSS", "Frontend"]
author: "Sreeraj Puthiyedath"
readingTime: "5 min read"
---

Accessibility is not an afterthought—it is a foundational aspect of clean software engineering. When building design systems with utility-first frameworks like Tailwind CSS, pairing clean visual hierarchy with semantic HTML ensures every user can navigate and interact effectively.

## Core Principles of Accessible Design Systems

1. **Semantic Structure First**: Use native `<button>`, `<nav>`, `<main>`, `<header>`, and `<article>` elements before reaching for ARIA attributes.
2. **Focus Visibility**: Never strip `:focus` outlines without replacing them with high-contrast `:focus-visible` rings (`focus-visible:ring-2 focus-visible:ring-brand-500`).
3. **Color Contrast**: Maintain WCAG AA contrast ratios (at least `4.5:1` for body text and `3:1` for large headings and UI boundaries).

## Practical Component Pattern

Here is a clean pattern for an accessible disclosure/menu toggle using native attributes:

```html
<button
  type="button"
  aria-expanded="false"
  aria-controls="mobile-nav"
  class="rounded-lg p-2 text-slate-700 hover:bg-slate-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-600"
>
  <span class="sr-only">Toggle navigation menu</span>
  <!-- Menu SVG icon -->
</button>
```

## Key Takeaways

- Keep interactive controls keyboard-operable (`Tab`, `Enter`, `Escape`).
- Test light and dark contrast tokens early in your Tailwind configuration.
- Automate baseline audits with Lighthouse and axe-core in CI pipelines.
