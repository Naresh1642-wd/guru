# Ragavendra — used cars & event services

A static website built with HTML, CSS, and vanilla JavaScript: a second-hand car showroom (listing with search, multi-facet filters, sorting, side-by-side comparison, interactive EMI calculator, and detail pages) and an event-services section (catering, decoration, cakes & live counters, photography, music, an interactive event budget estimator, and vendor detail pages).

## Pages & assets
- `index.html` — home page with quick finder, trust highlights, trade-in valuation estimator, customer stories, FAQ, and contact form
- `cars.html` — car listing with search, body-type, fuel, transmission, city, budget, availability filters, sorting, and 3-car comparison modal
- `cars/*.html` — one detail page per car with interactive EMI calculator, price breakdown, inspection bars, and booking form
- `events.html` — event services by category, occasion presets, interactive budget estimator, and "Plan my event" form
- `events/*.html` — one detail page per vendor with live package & add-on quote estimator
- `css/style.css` — all styles (light/dark theme tokens, responsive layouts, drawers, modals)
- `js/app.js` — client-side interactivity (theme switcher, persistent shortlist drawer, filters, comparison, calculators)

Open `index.html` in a browser; no build step is needed to view the site.

## Editing content
All listings and vendors live in `build.py`. Edit the data there and run `python build.py` to regenerate the HTML pages.

## Notes
- Cars, vendors, prices and contact details are sample content.
- Forms are not connected to a backend; a few lines of JavaScript show a confirmation that says nothing was sent. Connect them to your email or booking system before going live.
