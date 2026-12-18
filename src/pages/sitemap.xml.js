import { getCollection } from "astro:content";

function escapeXml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function toIsoDate(date) {
  return new Date(date).toISOString().split("T")[0];
}

export async function GET(context) {
  const site = (context.site ? context.site.toString() : "https://sreerajpjayaraj.github.io").replace(/\/$/, "");
  const posts = await getCollection("blog");
  const sortedPosts = posts.sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
  );

  const latestDate = sortedPosts.length
    ? toIsoDate(sortedPosts[0].data.updatedDate || sortedPosts[0].data.pubDate)
    : toIsoDate(new Date());

  const urls = [
    {
      loc: `${site}/`,
      lastmod: latestDate,
      changefreq: "weekly",
      priority: "1.0",
    },
    {
      loc: `${site}/blog/`,
      lastmod: latestDate,
      changefreq: "weekly",
      priority: "0.9",
    },
    ...sortedPosts.map((post) => ({
      loc: `${site}/blog/${post.id}/`,
      lastmod: toIsoDate(post.data.updatedDate || post.data.pubDate),
      changefreq: "monthly",
      priority: "0.8",
    })),
  ];

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls
  .map(
    (entry) => `  <url>
    <loc>${escapeXml(entry.loc)}</loc>
    <lastmod>${entry.lastmod}</lastmod>
    <changefreq>${entry.changefreq}</changefreq>
    <priority>${entry.priority}</priority>
  </url>`
  )
  .join("\n")}
</urlset>
`;

  return new Response(body, {
    headers: {
      "Content-Type": "application/xml; charset=utf-8",
    },
  });
}
