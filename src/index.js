// Worker for studio.madebydavidmartin.com and fizola.madebydavidmartin.com.
// Both addresses are served from the same public/ folder:
//  - studio.*  : the studio site, as before.
//  - fizola.*  : the Fizola Cola brand page (public/fizola-site/index.html),
//                plus the shared images, video and fonts it uses.
const ASSET = /\.(css|js|jpe?g|png|svg|webp|gif|mp4|mp3|ico|woff2?|pdf)$/i;
const MEDIA = /\.(mp4|mp3|webm|mov|m4a)$/i;
const CHUNK = 256 * 1024;
// Proof of ownership for Google Search Console. Do not remove.
const GOOGLE = "/google23c59216a22964e7.html";
const LEGACY = {
  "/fizola": "/fizzypop",
  "/fizola.html": "/fizzypop",
  "/lab": "/method#lab",
  "/lab.html": "/method#lab",
};

// Security headers, added to every answer. If the site starts to load something
// from a new outside address, add that address to the policy below.
const SECURITY = {
  "Strict-Transport-Security": 'max-age=31536000',
  "X-Content-Type-Options": 'nosniff',
  "X-Frame-Options": 'SAMEORIGIN',
  "Referrer-Policy": 'strict-origin-when-cross-origin',
  "Permissions-Policy": 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
  "Content-Security-Policy": [
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' https://studio.madebydavidmartin.com https://static.cloudflareinsights.com",
    "style-src 'self' 'unsafe-inline' https://studio.madebydavidmartin.com https://fonts.googleapis.com https://api.fontshare.com",
    "font-src 'self' data: https://studio.madebydavidmartin.com https://fonts.gstatic.com https://cdn.fontshare.com",
    "img-src 'self' data: blob: https://studio.madebydavidmartin.com https://i.ytimg.com",
    "media-src 'self' blob: https://studio.madebydavidmartin.com",
    "frame-src 'self' https://www.youtube-nocookie.com https://www.youtube.com",
    "connect-src 'self' https://studio.madebydavidmartin.com https://formsubmit.co https://cloudflareinsights.com",
    "form-action 'self' https://formsubmit.co",
    "base-uri 'self'",
    "object-src 'none'",
    "frame-ancestors 'self'",
    "upgrade-insecure-requests",
  ].join("; "),
};
// Business paperwork stays out of search results.
const UNLISTED = /^\/looker-docs\//i;

function secure(res, pathname) {
  const out = new Response(res.body, res);
  const page = /text\/html/i.test(out.headers.get("Content-Type") || "");
  for (const [name, value] of Object.entries(SECURITY)) {
    // The content policy is for pages; PDF viewers and media do not need it.
    if (name === "Content-Security-Policy" && !page) continue;
    out.headers.set(name, value);
  }
  if (UNLISTED.test(pathname)) out.headers.set("X-Robots-Tag", "noindex");
  return out;
}

export default {
  async fetch(request, env) {
    return secure(await route(request, env), new URL(request.url).pathname);
  },
};

async function route(request, env) {
    const url = new URL(request.url);
    if (url.pathname === GOOGLE) {
      return new Response(`google-site-verification: ${GOOGLE.slice(1)}`, { headers: { "content-type": "text/html; charset=utf-8" } });
    }

    if (url.hostname.startsWith("fizola.")) {
      if (url.pathname === "/") {
        url.pathname = "/fizola-site/";
        return env.ASSETS.fetch(new Request(url, request));
      }
      if (ASSET.test(url.pathname)) return serve(request, env, url);
      return Response.redirect(`https://${url.hostname}/`, 301);
    }

    // The brand page lives on its own address.
    if (url.pathname.startsWith("/fizola-site") && !ASSET.test(url.pathname)) {
      return Response.redirect("https://fizola.madebydavidmartin.com/", 301);
    }
    if (LEGACY[url.pathname]) {
      return Response.redirect(new URL(LEGACY[url.pathname], url).toString(), 301);
    }
    return serve(request, env, url);
}

// Static files ignore Range requests, but Safari and iPhones need them to play
// video, and every browser needs them to skip ahead. So films and audio are
// answered here with just the part the browser asked for.
async function serve(request, env, url) {
  const res = await env.ASSETS.fetch(request);
  if (!MEDIA.test(url.pathname) || res.status !== 200) return res;

  const headers = new Headers(res.headers);
  headers.set("Accept-Ranges", "bytes");
  const range = request.headers.get("Range");
  const whole = () => new Response(res.body, { status: 200, headers });
  if (request.method !== "GET" || !range || !res.body) return whole();

  // If the file changed since the browser last saw it, send all of it.
  const ifRange = request.headers.get("If-Range");
  if (ifRange && ifRange !== res.headers.get("ETag")) return whole();

  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!m || (!m[1] && !m[2])) return whole();
  const stated = Number(res.headers.get("Content-Length"));
  // Asking for everything from the start: send it now, with no wait to count.
  if (!stated && m[1] && Number(m[1]) === 0 && !m[2]) return whole();
  const size = stated || (await measure(env, url, res.headers.get("ETag")));
  if (!size) return whole();
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (m[1] && m[2] && Number(m[2]) < start) return whole();
  if (start >= size || (!m[1] && Number(m[2]) === 0)) {
    await res.body.cancel();
    headers.delete("Content-Length");
    headers.set("Content-Range", `bytes */${size}`);
    return new Response(null, { status: 416, headers });
  }

  const length = end - start + 1;
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
  headers.set("Content-Length", String(length));
  const { readable, writable } = new FixedLengthStream(length);
  // The visitor closing the page early ends the copy; that is not an error.
  slice(res.body, writable, start, end).catch(() => {});
  return new Response(readable, { status: 206, headers });
}

// The asset store does not always say how big a file is, so count it once and
// remember the answer. A changed file has a new ETag and is counted again.
const sizes = new Map();
async function measure(env, url, etag) {
  const key = `${url.pathname} ${etag}`;
  if (sizes.has(key)) return sizes.get(key);
  const note = new Request(new URL(`/__size/${encodeURIComponent(key)}`, url));
  const saved = etag && (await caches.default.match(note));
  if (saved) {
    const known = Number(await saved.text());
    sizes.set(key, known);
    return known;
  }
  const res = await env.ASSETS.fetch(new Request(url));
  if (res.status !== 200 || !res.body) return 0;
  let total = 0;
  for await (const chunk of chunks(res.body)) total += chunk.length;
  if (etag && total) {
    sizes.set(key, total);
    await caches.default.put(note, new Response(String(total), { headers: { "Cache-Control": "max-age=2592000" } }));
  }
  return total;
}

// Read in large pieces: far fewer steps than the default small ones.
async function* chunks(body) {
  const reader = body.getReader({ mode: "byob" });
  let buffer = new ArrayBuffer(CHUNK);
  try {
    while (true) {
      const { done, value } = await reader.readAtLeast(CHUNK, new Uint8Array(buffer));
      if (value && value.length) yield value;
      if (done || !value) return;
      buffer = value.buffer;
    }
  } finally {
    await reader.cancel().catch(() => {});
  }
}

async function slice(body, writable, start, end) {
  const writer = writable.getWriter();
  let at = 0;
  try {
    for await (const chunk of chunks(body)) {
      const from = Math.max(0, start - at);
      const to = Math.min(chunk.length, end - at + 1);
      // Copied, because the buffer behind the chunk is used again.
      if (from < to) await writer.write(chunk.slice(from, to));
      at += chunk.length;
      if (at > end) break;
    }
    await writer.close();
  } catch (e) {
    await writer.abort(e).catch(() => {});
  }
}
