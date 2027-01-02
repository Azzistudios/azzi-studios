# CLAUDE.md — azzistudios.com

The live site of Azzi Studios. Static HTML, CSS and JavaScript, no build step.
Business rules and the visual identity live in `~/My Drive/CLAUDE.md`; this file
covers only how the site is put together. Rewritten 10 Nov 2026: the earlier
version was a generic template (Tailwind, serif pairing, placeholder images) that
contradicted the identity. None of it applies.

## The rules that bite

- **Space Mono only.** No second typeface, no Tailwind, no placeholder images.
  Ink #111 on white. Shapes are geometry. No rounded pills.
- **Azzi has no studio of its own.** Never write "our studio", "in-studio" or
  "under one roof".
- **Window display, visual merchandising and events are Atelier Sans Titre's.**
  They stay off this site. Four services only: Campaign Production, Visual
  Content, Visual Identity, Social Media Management.
- **Testimonials are Google reviews only**, quoted verbatim (a marked cut is
  fine), with the reviewer's name.
- **A client number is published only with that client's consent.**
- **Pushing to `main` publishes.** Vercel deploys it within a minute or two, and
  a GitHub Action pings IndexNow for changed pages. Ask Marc before every push.

## Pages

- `index.html` — loader, then the 3D mosaic (`#room`), then the work page
  (`#landing`, `#gallery`). The About, Services and Contact panels are overlays
  on this page (`index.html?panel=contact`).
- `project-<id>.html` — one static page per project. `project.html` is the bare
  template: noindex, kept for old `?id=` links.
- `services.html` and the four service pages, `campaign-production-gcc.html`,
  `restaurant-hospitality-branding.html`, `about.html`, `contact.html`,
  `faq.html`, `privacy.html`, `terms.html`.
- `vm-window-display.html` — noindex pointer to Atelier Sans Titre.
- `enhance.js` and `enhance.css` load on every page: skip link, cookie consent,
  analytics events, the enquiry form. Bump their `?v=` on every page when either
  changes (they are cached for 30 days).

## Adding or removing a project

Internal links are clean and root-relative: `/about`, `/project-<id>`, `/` (never `.html`,
which costs a redirect on every click and every crawl).

Each project page ships its own title and description in the HTML (client first,
only Azzi's real role, about 60 and 160 characters). The page script no longer
overwrites the title. Old `/project?id=<id>` links redirect to `/project-<id>` in
`vercel.json`: add a pair for every new project. `vercel.json` sends
`X-Robots-Tag: index` on every path, so a noindex page also needs a header override there.

A project lives in several places. Miss one and a link breaks.

1. `project-<id>.html` — copy a recent one. Change the title, descriptions,
   canonical, Open Graph tags, both JSON-LD blocks (CreativeWork with its pictures,
   BreadcrumbList), the hidden H1, `window.__PROJECT_ID__`, the three case-study
   paragraphs, the Service link under them and the `<noscript>` pictures. Alt text is
   written from the `PROJECTS` entry. The H1 also names the page in WhatsApp leads.
2. The `PROJECTS` object inside every `project*.html` (each page carries its own
   copy; newer entries exist only in newer pages), and the `ids` list (arrow keys) in
   all of them.
3. `index.html`: a tile in `#gallery` and a row in `.gal-list-mode`, entries in
   `IMGS` (the work-page pool; the mosaic has its own `ROOMS`) and the folder in `PROJECT_PAGE`.
   The tile's cover decides which folder of `IMGS` the work page draws from.
4. `about.html`: the same tile and list row.
5. `sitemap.xml`, `llms.txt`, and for a removal a redirect in `vercel.json`.

## Images

| Folder | What | Used by |
|---|---|---|
| `images/<Project>/` | originals, 2000px | hero slides, loop videos |
| `thumbs/`, `thumbs-lg/`, `thumbs-xl/` | JPG at 440, 880, 1600px | work page, list preview |
| `mz/s`, `mz/m`, `mz/l` | WebP at 300, 440, 880px | the mosaic only |
| `images-hd/` | WebP, about 1400px | project pages |
| `brand_assets/og/` | 1200x630 share images | Open Graph, sitemap |

A picture in `IMGS` needs a file in every `thumbs*` and `mz/*` folder at the same
relative path. Convert to sRGB and embed the profile. Turn images upright from
their orientation tag before resizing. Finished, edited images only.

### YUNG, THE LIST 2026: never cropped

YUNG's usage rules bar any crop or edit and fix the order of the pictures.
`Project24_Yung_TheList` therefore stays out of `IMGS`, `PROJECT_PAGE`, the
mosaic and every cropped cell, and has no `mz/` files and no 1200x630 share
image (the page uses the site default).
- Home: YUNG is the leading carousel (`#asteriHero`, `asteri-window--whole`):
  cover first, then YUNG's sequence, every slide 4:5 with `object-fit:contain`,
  read from `images-hd/`. Each quote spread is one `.asteri-pair` slide: its two
  halves joined with no gap, shown as one landscape picture. Asteri is the one `.gal-row--whole` picture, which the
  gallery script lifts out and puts back after the first grid (Marc, 28 Dec 2026).
- About still shows YUNG as one `.gal-row--whole` tile, the cover at 4:5.
- `project-yung-the-list.html` carries an explicit `layout` in its `PROJECTS`
  entry: YUNG's order, and each quote spread (one picture cut in two) as a
  `joined` pair with no gap, side by side on phones too.
- Web copies are proportional downscales only.

## The visit's colour on the work page

The work page opens in the colour of the room the visitor came through (Marc,
29 Dec 2026). Same layout, other pictures. The room writes its name to
`sessionStorage.azzi_colour`; the gallery script in `index.html` reads it, so
Back from a project keeps the colour. No room seen: the page as authored.
- `FIRST` names the big picture per colour (red Christmas, blue Nara, green
  Sayidaty; white keeps Eloria). It must be at least 1500 px wide and survive a
  16:9 crop; `at` sets the crop. Eloria moves to the place that project leaves.
- The first grid draws from `ROOMS[colour]`, never Plastik or YUNG; its four
  videos stay. The list view puts the colour's projects first.
- YUNG stays first and uncropped, and all projects show in every colour.

## The Instagram row

Home page, above the footer (`.ig`), full width: twelve posts on wide screens
(nine under 1500 px, six under 1200 px, three by two on phones), each linking to
its post.

- **The first three tiles are pinned by hand** (`data-ig="pin"` in `index.html`,
  pictures in `brand_assets/instagram/`). The Instagram API does not report pins
  or a hand-arranged grid, so these stay ours. The YUNG cover is one of them and
  keeps `ig__tile--whole`: it must never be cropped.
- **The other nine update by themselves.** `.github/workflows/instagram.yml` runs
  `scripts/instagram_feed.py` every hour: it reads the newest posts (newest
  first, pinned ones skipped), saves each cover whole at 720 px wide into
  `brand_assets/instagram/feed/<media id>.jpg`, writes
  `brand_assets/instagram/feed.json` and commits when something changed. A small
  script under the section swaps the tiles in from that file.
- **The nine tiles written in `index.html` are the fallback.** No file, a bad
  file or fewer than six posts leaves them as they are.
- **The key** is the repository secret `IG_ACCESS_TOKEN`. It is never in the
  repo, a log or a chat. Since 28 Dec 2026 it comes from the Meta app "Azzi
  Studios Website" (id 1510247034575237, Azzi Studios portfolio), Instagram API
  with Unified login, configuration "Website read only": a system-user key with
  `instagram_basic` only, never expiring. Never use Meta's template
  configuration: it adds posting, messages and ads. The reader tries
  `graph.facebook.com/<IG_USER_ID>/media` first, then `graph.instagram.com/me/media`;
  a key starting with `IG` (Instagram Login, 60 days) goes straight to the
  second and is the only kind the weekly job renews. A failed run prints Meta's
  error code and message, never the URL or the key.
- The bot commits to `main`: pull before every edit.

## Page to page

A soft fade through white, the browser's own view transition, at the end of
`enhance.css`. No script, so nothing can stay hidden; browsers without it open
pages as before, and reduced motion turns it off.

## The // mark (Marc, 1 Jan 2027)

- Tab icon and home-screen icon: white // on black, `brand_assets/mark-*.png`. Images
  are cached for a year, so a changed icon needs a new file name.
- Loading screen: the // alone, black on white. The left stroke rises while the right
  one falls (0.65 s), then it holds. The points come from the approved file in
  `Brand Identity/Logos/Slashes/`: never redraw, thicken or tilt them.
- The full name stays in the header. The design does not change with the mark.

## The client logo line and the list view

- Each logo is repeated six times in `.clients` (only the first carries a label): add a
  new one to all six, in the same place, and lengthen `clientsScroll` by about 10 s so
  the speed stays the same. Real logo files only, one colour, on a transparent ground.
- Not in the line, Marc's decision, 2 Jan 2027: The Local Kitchen and Batroun.
- No new client's logo goes up without that client's OK.
- List view: a row with no picture of its own must show none, never the last project's.
  YUNG's row uses its single pages, whole at 4:5; its double-page spreads stay out.

## The mosaic

Marc, 29 Dec 2026, about cactusdigitale.com: "exactly the same room they have,
with the flow, the speed, the hover, the white haze, the entrance and exit".
The code is ours; the timings below were measured on their site. Keep them.

- Layout: one strict grid on five walls, filled like a checkerboard, small
  pictures and white squares with three big ones off centre (none on phones).
  "Messy but organized, and balanced." A module is 3:4, the shape of the photos,
  so little is cropped. `--m` is the module's width and everything hangs on it.
  Turned down the same day: whole uncropped pictures at mixed sizes, and a plain
  central grid. No picture is ever twice on screen.
- Back wall 14 x 5 (`WALL_LAYOUTS`); upright screens, phone or tablet, 5 x 8
  (`PHONE_LAYOUTS`), chosen in `buildRoom()`, which sets `room-tall` on `<html>`.
- Camera: it turns up to 6 degrees towards the mouse about the viewer's own
  position (630 ms time constant) and is still when the mouse is still.
- Entrance: words fade in and out, a fifth of the pictures appear, then the rest
  while the camera draws back over 2.2 s. Exit (`leave()`): 0.65 s fade, to 96%.
- Hover: the old picture fades to white, then the new one fades in, 0.65 s each.
  Nothing changes by itself, on desktop or phones: "should only when hovering"
  (Marc, 29 Dec 2026). Do not bring back automatic changes.
- A click on a picture opens its project (`PROJECT_PAGE`); a click on white, the
  VIEW WORK button, a scroll or Enter opens the work page.
- On touch the finger turns the room: 23 degrees per screen, 8.6 at most, held
  while the finger is down, home in one second. So a swipe up no longer enters.
  Cells marked `far` fill the ends of the side walls seen only when it turns;
  they are built last so the quiet pictures go where they show at rest.
- White haze on all four edges (`#room::after`). Marc wants it.
- On phones all five surfaces show while the room is still (Marc, 30 Dec 2026:
  "when it's still, I only see one surface"). The back wall is at most 68% of
  the screen's width (`--m` 13.6vw) and the haze ends 12% in from the sides. A
  bigger back wall or a wider haze hides the side walls again. They are five
  modules deep, so they run off the screen even at full turn.
- The room never rests at exactly zero (`REST_X`, `REST_Y` in `applyTransform`). At
  rest its four steps cancel out to no transform at all, and iPhones then drop the
  perspective: the four sides go flat and vanish, or show as thin lines round the
  back wall (Marc's screenshots, 30 Dec 2026 and 1 Jan 2027). A quarter of a degree
  prevents it. Macs do not show the fault; to see it there, set `perspective:none`
  on `#room-persp`. Opening the walls by a degree was tried first and was wrong.
- One colour per visit, phones too (Marc changed his mind on 29 Dec 2026):
  `ROOMS` holds red, white, blue and green, each with its lead pictures and its
  pool. Visits take the rooms in order, and each room its leads in turn
  (`azzi_room` in localStorage). `?room=blue` opens one for checking. The colour
  is on the back wall; the side walls take other pictures (`QUIET`, then `REST`).
- The mosaic no longer reads `IMGS`. A new project's pictures reach it only when
  they are added to a room: truly that colour, no title, masthead or sign a cell
  would cut. The back wall has 25 cells on desktop, about as many as a colour
  has pictures, so hovers there end up borrowing other colours.
- `#room-label` names the project under the cursor, mouse only, and always the
  one a click would open. A new project needs a line in `PROJECT_NAME` beside
  `PROJECT_PAGE`, and its pictures' shapes in `IMG_ORI_STATIC`.
- `#room-persp` and `#room-scene` carry `pointer-events:none` on purpose: they
  sit at z=0 and otherwise swallow the pointer for every cell behind them.
- Phones follow Cactus Digitale's phone room: 17 pictures on the back wall, all
  small, no big square; two wide cells and two half-height ones take their
  picture from `STRIPS` (per colour, checked by eye to survive a horizontal
  cut; replace a picture there when it leaves the site). A lead shows its
  object whole. Phones use the `mz/m` size, load
  on-screen cells first and skip cells out of reach.
- The work page's pictures are parked on `data-src` while the room is in front
  and hydrate on entry or 3.5 s after the reveal. This took the phone largest
  paint from 11.0 s to 4.2 s (PageSpeed, 10 Nov 2026). Do not preload them.

## The enquiry form

`enhance.js` renders it into any `<div data-enquiry>` and posts to the HubSpot
form "Website enquiry (azzistudios.com)" (portal 148861106, EU data centre). The
form holds first name, last name, email and message, so brand, service, visit
source and page travel inside the message. It creates a contact, not a deal.
`vercel.json` allows `api-eu1.hsforms.com` in the Content-Security-Policy.

## Previewing

`python3 serve.py` serves the folder at `http://localhost:3000`. Never open a
`file://` URL: paths are root-relative. A hidden or background browser tab
throttles animation frames, so the loader and the mosaic reveal can look stuck
there; check the DOM, or bring the tab to the front.

## Local-only files

`images/` holds large originals that are deliberately not committed (see
`.gitignore`). Leave them where they are.
