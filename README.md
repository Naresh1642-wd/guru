# AutoFete — used cars & event services

A static website built with HTML and CSS: a second-hand car showroom (listing with filters, a detail page per car) and an event-services section (catering, decoration, cakes & live counters, photography, music — a detail page per vendor).

## Pages
- `index.html` — home page
- `cars.html` — car listing with CSS-only body-type and availability filters
- `cars/*.html` — one detail page per car
- `events.html` — event services by category, plus a "Plan my event" form
- `events/*.html` — one detail page per vendor
- `css/style.css` — all styles

Open `index.html` in a browser; no build step is needed to view the site.

## Editing content
All listings and vendors live in `build.py`. Edit the data there and run `python3 build.py` to regenerate the HTML pages.

## Notes
- Cars, vendors, prices and contact details are sample content.
- Forms are not connected to a backend; a few lines of JavaScript show a confirmation that says nothing was sent. Connect them to your email or booking system before going live.
