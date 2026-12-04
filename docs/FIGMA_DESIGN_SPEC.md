# Figma design spec: Saveetha Events

Build this in Figma first, then compare with the running app. Everything below matches `static/css/style.css`.

## 1. File setup
- New Figma file: **Saveetha Events**. Pages: `Tokens`, `Components`, `Screens - Desktop`, `Screens - Mobile`.
- Frames: Desktop 1440 x 1024 (layout grid: 12 columns, 1120 content width, 24 gutter). Mobile 390 x 844 (4 columns, 16 margin).

## 2. Tokens (create as Figma Variables / Styles)
| Name | Hex | Use |
|---|---|---|
| Ink | #14264F | headings, primary buttons |
| Ink Deep | #0C1A3A | hero, footer |
| Paper | #F6F8FC | page background |
| Marigold | #F2A516 | main call to action, ticket accents |
| Teal | #0F8F86 | seat meter, success |
| Coral | #C93A50 | errors, delete |
| Line | #D9DFEC | borders |
| Muted | #55607A | secondary text |

Type: **Bricolage Grotesque** 800/700 for headings (H1 58, H2 34, H3 20), **Source Sans 3** 400/600/700 for body (17, line height 160%).
Radius: 6 (inputs, buttons), 12 (cards, tickets). Spacing scale: 4, 8, 12, 16, 24, 32, 48, 72.

## 3. Components (Auto Layout, with variants)
1. **Button**: Primary (Ink), Gold, Ghost, Danger. States: default, hover, focus (3px Marigold ring), disabled.
2. **Chip**: default, selected.
3. **Event card**: cover 600x320, tag, title, date/venue, button. Variants: open, few seats (10 or fewer), full.
4. **Ticket** (the signature element): body + 112px stub split by a dashed line, two circular notches at the split. Variants: hero (small), confirmation (large, with ticket ID).
5. **Form field**: label, input, hint, error. States: default, focus, error.
6. **Seat meter**: 8px bar, Teal fill.

## 4. Screens (draw each at desktop and mobile)
1. **Home**: sticky header, dark hero with kolam dot pattern and the next event as a ticket, category chips, 4 event cards.
2. **Events list**: category chips, search, card grid, empty state.
3. **Event detail**: cover, description, sticky facts panel with seat meter and "Register for this event".
4. **Registration form**: two-column fields, team size shows team name when above 1, inline errors under each field.
5. **Ticket confirmation**: large ticket with ticket ID, Print and Browse buttons.
6. **Find my ticket**, **Organizer sign in**, **Organizer dashboard** (stats, add event, events table, registrations table, CSV button).

## 5. Prototype flow to wire
Home > Events > Event detail > Register > Ticket. Add a second flow: Register with errors > corrected form > Ticket.

## 6. Hand-off
Export the five `cover-*.svg` style illustrations and the logo (already included in `static/images/`) and replace them with your own artwork or real campus photos using the same file names.
