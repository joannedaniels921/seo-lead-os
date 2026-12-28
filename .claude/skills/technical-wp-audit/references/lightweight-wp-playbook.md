# Lightweight WordPress playbook

## Decision ladder

Stop at the first option that solves the problem.

1. Remove the cause: unused plugin, oversized image, duplicate script.
2. Use a setting in WordPress core, the theme or a plugin already installed.
3. Add a small snippet to a child theme or an existing snippet manager.
4. Add a server or CDN rule.
5. Add a maintained plugin, and state why steps 1 to 4 do not fit.

A plugin can be the right answer when non-technical staff must manage the feature.

## Before any change

- Take a file and database backup, and confirm it can be restored.
- Test on staging when it exists.
- Record the current behavior: status, headers, screenshot stored outside git, speed result.
- Write the rollback first.
- Keep server access open. A syntax error in `.htaccess` or PHP can take the site down.

## Tracking snippet instead of another plugin

Use one tag loader for the whole site. Check that the theme, tag manager and SEO plugin are not already loading the same ID, or visits are counted twice.

```php
add_action( 'wp_head', function () {
    if ( is_user_logged_in() ) {
        return;
    }
    // Print the approved measurement tag here, copied from the client's own account.
}, 20 );
```

Confirm consent requirements for the client's region before loading marketing tags.

## Click-to-call event

This sends an event to a tag manager. It records a tap, not a completed call.

```html
<script>
document.addEventListener('click', function (event) {
  var link = event.target.closest('a[href^="tel:"]');
  if (!link) { return; }
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({ event: 'phone_click', link_location: link.dataset.location || 'page' });
});
</script>
```

Add `data-location="hero"` or `data-location="footer"` to each phone link to compare positions.

## Server redirects

Apache example for one moved page. Place it above the WordPress block.

```apache
RewriteEngine On
RewriteRule ^drains/?$ /services/drain-cleaning/ [R=301,L]
```

Nginx example, which needs host access and a configuration test before reload:

```nginx
location = /drains/ { return 301 /services/drain-cleaning/; }
```

Rules:

- Redirect straight to the final URL in one hop.
- Choose the closest equivalent page. Redirecting everything to the homepage is often treated as a missing page.
- Update internal links and the sitemap to the final URL.
- Use one system. Server rules plus plugin rules can create loops, and a rule whose pattern also matches its own target loops forever. Check the map with `url_prune_matrix.py --check-redirects`.
- Managed hosts may not read `.htaccess`. Check the server type first.

## Hero image and LCP

1. Identify the real LCP element on mobile. It may be text.
2. Serve the image near its displayed size, using `srcset` and `sizes`.
3. Use WebP or AVIF with sensible compression.
4. Set `width` and `height` to protect CLS.
5. Never lazy-load the LCP image. Exclude it in the cache or image plugin as well.

```html
<img src="/img/hero-800.webp"
     srcset="/img/hero-480.webp 480w, /img/hero-800.webp 800w, /img/hero-1200.webp 1200w"
     sizes="(max-width: 768px) 100vw, 800px"
     width="800" height="533" fetchpriority="high" alt="Technician clearing a kitchen drain">
```

Use `fetchpriority="high"` on one image only. A CSS background image is discovered later, so prefer an `img` element for the hero.

## Caching

- Use one page cache: host, CDN or plugin.
- Exclude carts, accounts, forms with changing tokens and logged-in users.
- Change one setting at a time. Test menu, form, phone link and checkout after each.
- Turn on script delay and CSS removal last, because they break pages most often.
- Clear every cache layer before measuring.

## INP and script weight

| Cause | Lighter option |
|---|---|
| Chat widget on load | Load on click or after interaction |
| Slider in hero | One static image and one message |
| Map embed on every page | Static link, embed on contact page only |
| Several analytics tags | One tag manager, remove unused tags |
| Icon font | Inline SVG for the few icons used |

## Page builder care

- Reduce nested containers, animations, popups and global widgets before proposing a rebuild.
- Do not edit builder data directly in the database.
- Confirm that a builder update keeps headings, links and schema.
- Propose a rebuild only with measured evidence that the template is the bottleneck.

## Common WordPress index problems

| Symptom | Check |
|---|---|
| Whole site noindexed | Settings, Reading, search engine visibility |
| Thin archives in sitemap | Tag, author, date and attachment archives |
| Two canonicals or schema sets | More than one SEO plugin, or theme output |
| HTTP and HTTPS duplicates | Site address settings and server redirect |
| Soft 404 on services | Empty template or missing content on mobile |

Archive pages can be useful. Check clicks before proposing noindex, and get approval.

## Post-change test

Status code, canonical, robots, title, mobile layout, menu, phone link, form delivery, console errors, one unrelated page. Record pass or fail for each.
