# Joshua & Priscilla – Wedding Invitation (sample, English + Tamil)

Scroll-driven Christian wedding invitation. Static site: open `index.html` (serve the folder, e.g. `python3 -m http.server`) or deploy as-is.

## Experience
A gate with two ornate doors (tap "Open Invitation" or "தமிழில் திறக்க") swings open onto the story. One short swipe glides to the next page (scroll snapping); each page arrives through a soft-edged wipe or bloom, never a hard cut.

1. Church doors – Holy Wedding Invitation, names, date
2. Altar – "With the abundant grace of the ALMIGHTY GOD…", the couple's names
3. Floral page – parents (Tamil version: full family lineage)
4. Candle-lit aisle – Psalms 126:3
5. Rings & Bible – save the date, live countdown
6. Watercolor church – to be solemnized, Vivaas Mahal, Directions (Google Maps), bus stop info
7. Procession – "With best compliments from" both families, tap-to-call numbers
8. Altar frame – Dear & Near, Share on WhatsApp

An EN | தமிழ் switch (top right) changes every page between English and Tamil. Reduced-motion / no-JS: pages stack as plain sections.

## Edit
- Event date/time, map link, WhatsApp share text, phone numbers: the `inv-config` JSON block at the bottom of `index.html`.
- Wording: the page text is in `index.html`, each line has an `en` and a `ta` version.

## Pictures
`scripts/prepare_images.py` turns source pictures into scene backgrounds: 2x AI upscale (ESRGAN, run separately), scale to 1620 px wide, light sharpen + grain, then extend top/bottom (soft mirrored / colour-wash continuation of the picture's own edges) to a 0.42-aspect canvas so the full width of every picture shows on any phone. The watercolor church is converted to a transparent cut-out. `assets/layout.json` records where each original sits in its canvas.

## Rights (important before selling)
The pictures in this sample were supplied from Pinterest and similar sources; the watercolor church still carries a faint stock-photo watermark pattern and the altar picture includes a religious statue some families may not want. Replace them with licensed or original artwork, and use licensed music, before using this commercially. `music.mp3` here is a placeholder.
