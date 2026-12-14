# SupaMotors — build plan

**Kind:** place (a used performance car showroom people visit). `data-type="place"`, site-kind `other`.
**Sells:** used performance cars. **Buyer:** drivers looking for a checked, road-tested performance car.
**Actions (alternate per screen):** A = **Book a test drive** (main: nav button, hero, booking, phone bar) · B = **Browse stock** (secondary).
**Location:** not given. Use a stand-in district marked `data-assumed`, with a "See the area" link only (no street, no map pin).
**Inspiration:** DemoVisuals (red giant-type heroes such as "Harbor" and "bone.xyz", the dark heroes), Collect UI, Uber Designer (dark photo-led templates), Evil Buttons (button hover and press feel).

## Deal (already run, kept in `.taste-skill/`)

| Part | Result |
|---|---|
| Palette | client colours via `start.mjs brand`: bg `#0c0c0d`, surface `#17171a`, ink `#f4f1ea`, muted `#a8a39a`, accent red `#d4202a`; gold `#c9a44c` as page CSS for hairlines, prices and the type moment underline |
| Type | Albert Sans (display and text 400, 500 for buttons) |
| Hero | place hero: full photograph under the nav, words under it |
| Nav | nav-split (words left, name centre, button right) |
| Footer | footer-visit |
| Rhythm | space (one ground, sections parted by space) |
| Buttons | solid, radius soft |
| Mark | stack |
| Offer composition | strip (four detail photos under the stock) |
| Place composition | bleed (one full-width photo) |
| Type moment | address: the district set large in the Visit section |
| Moments | picture-develops (Visit photo) + photo-chapters ("How every car is prepared") |

## Page, screen by screen (1440×900)

| # | id | Idea | Pictures | Screens | Action |
|---|---|---|---|---|---|
| 1 | hero | "Used performance cars in [district]": every car inspected and road-tested | red sports car at night | 1 | A + B |
| 2 | visit | The district set large in gold underline, hours (assumed), "See the area" | showroom photo (picture-develops) | 1 | B link |
| 3 | stock | 8 car cards (photo, name, year/miles, price `data-assumed`); each links to the booking with the car pre-selected; detail strip under | 8 cars + 4 details | 2 | A per card (text link) |
| 4 | prepared | photo-chapters: Sourced → Inspected → Road-tested → Handed over | engine bay, wheel/brake, road, key handover | 3–4 | — |
| 5 | (optional) showroom-3d | 3D car turntable with red / black / gold paint buttons | three.js + licensed glTF | 1 | B |
| 6 | book | Book a test drive: 4:3 photo + form (car, date, name, email) | red car in showroom | 1 | A |
| 7 | footer | footer-visit: district large, hours, nav, credits line | — | 1 | — |
| — | phone bar | Book a test drive, full width | — | — | A |

## Stand-in photos (Unsplash, `images.unsplash.com/photo-<id>`)

- **Hero:** 1628890954311-74476fcbf0d4
- **Visit:** 1643142314913-0cf633d9bbb5
- **Stock (8):** 1617531653332-bd46c24f2068, 1601465621041-643db9cc051d, 1618056255948-815057f89f1b, 1570356528233-b442cf2de345, 1556189250-72ba954cfc2b, 1669265178536-378625854dbd, 1609903730357-fc7951f05910, 1626002595481-688505bc19ba
- **Detail strip:** 1594500067118-456bba17ba14 (wheel), 1549064233-945d7063292f (interior), 1521737134452-7ef3103ab90b (headlight), 1582519366734-82dac0fcc12d (seats)
- **Chapters:** 1781689356870-6a084fef4d65 (engine), 1673909448809-596113853f6f (engine close-up), 1715733965804-88ae4496f29a (on the road at night), 1653565217811-85b41bcd1edb (key handover)
- **Booking:** 1644749700856-a82a92828a1b
- **Bleed (if kept):** 1739161763781-32314fdc8249

All are stand-ins for the client's own shots. Credits go in one footer line (Unsplash License).

## Open decision: 3D

- **Option:** three.js plus a CC-BY glTF car (candidate: Khronos "CarConcept"; licence still to be checked) in its own Showroom section. Drag to rotate, paint swatches, a still image for phones and reduced motion.
- **Cost:** about 0.6–1 MB more to download. The car is a concept car, not one in stock, and it needs a footer credit. It also breaks the design skill's "no WebGL on a place" rule, so that rule gets a waiver whose reason is that the client asked for 3D.
- **Not possible with the kit's own renderer** (it can't model a car body).

## Tomorrow

1. Decide on 3D: yes or no.
2. Write all the copy (h1, section heads, car cards, chapters, form) and run `copy-lint`.
3. Build `index.html` from `assets/starter.html` + `hero-place.html` + the moments demo markup.
4. Download the photos locally (sized and compressed), write the credits line.
5. Add the 3D section if chosen.
6. Run the checks (`consistency`, `check.mjs`, `shoot`, `perf`), then `gate.mjs` until it passes.

## Booking workflow (draft: edit this, then I build it)

A stand-in form sits in `#book` until this is agreed. Proposed flow, all on the page, one step visible at a time:

1. **Pick a car.** Photo cards of the cars in stock (the featured two for now). Clicking a featured card on the page skips to step 2 with that car chosen.
2. **Pick a day and time.** A two-week calendar strip (Mon to Sat, Sundays greyed out) and hourly slots, 9:00 to 17:00. Taken slots greyed out (sample data in the mock).
3. **Your details.** Name, email, phone (optional), and a tick box: "I'll bring my full driving licence". Optional: part-exchange yes/no, with the car's reg if yes.
4. **Review and confirm.** Summary card (car photo, day, time, name) with Edit links back to each step, then "Book a test drive".
5. **Confirmation.** "Your test drive is requested", with an Add to calendar link (.ics file) and a "We reply within a day" note.

Open questions:
- Does the mock save anything, or just show the confirmation? (A static site can only open an email or show a message; a real booking needs a backend or a service such as Cal.com.)
- Steps 1 and 2 merged into one screen, or kept apart?
- Part-exchange and finance questions: in or out?
- Progress shown as a step bar (1 of 4) or as numbered tabs?
