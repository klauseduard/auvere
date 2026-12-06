# Auvere läheb katki

An educational browser game, in Estonian, about the failures of the Auvere oil
shale power plant in Ida-Virumaa. The plant has one circulating fluidised bed
boiler and one turbine, and it produced no electricity on 197 of the first 338
days of 2026, about 86 of them because of failures. The game uses a simplified 3D model of the plant to explain where
the failures happen, why a small defect stops the plant for weeks, and where
Estonia's electricity comes from while Auvere stands still.

- Play: https://klauseduard.duckdns.org/auvere/
- Mirror on GitHub Pages: https://klauseduard.github.io/auvere/

The game was made by AI (Claude, Anthropic) on my request, from public sources,
with facts as of 4 December 2026. I am not an energy engineer, and no
specialist has reviewed the content, so there may be errors in the model and in
the texts. Every view of the game names its sources in a box marked
„Tõendatud” and lists what is simplified or invented in a second box.
Corrections are welcome as issues in this repository.

## Dated content and planned updates

The game describes the plant as of 4 December 2026. Only the status line in
the header is live: on the author's server it shows what the current market
message declares. Everything else is a snapshot, and two known events will
make parts of it outdated:

- **The superheater repair.** The leak of 30 November 2026 is described as
  ongoing, with the repair announced until 14 December 2026. When the plant is
  back, update the header („seis 4.12.2026”), the sixth fault of round 2
  („4. detsembril veel pooleli”), the three sentences that say „vähemalt
  14. detsembrini”, the day counts in the intro („197 päeval, neist umbes 86 päeval rikke
  tõttu”) and in the statistics („Kokku 197 päeva 338-st” and the 2026
  calendar), and the December entry of round 3, whose duration is still
  unknown („vastust ei tea veel keegi”).
- **The 2026 annual report.** Eesti Energia publishes its availability figure
  for 2026 in spring 2027; add it to the yearly availability chart.

## Contents

- `source.html`: the game as one HTML page. It was first written as an artifact
  on claude.ai; this file is now the source.
- `build.py`: builds `site/` from `source.html`. It replaces the page's
  references to Google Fonts and to two CDNs with the local copies in
  `vendor-dl/`, so that a visitor's browser contacts no host other than the one
  that serves the game, and it adds the tags for the link preview.
- `vendor-dl/`: Three.js r128, its OrbitControls, the three font families
  (Bricolage Grotesque, JetBrains Mono, Literata) and their licences.
- `server/fetch_status.py`: a script for the author's server. Every 15 minutes it
  writes `status.json` from Nord Pool's public market messages, and the game
  shows that status in its header where the file exists.
- `tools/declared_2026.py`: generates the data for the strip „Turuteadete järgi
  kättesaamatu” in the statistics: the hours of 2026 in which Nord Pool's market
  messages declared Auvere's unit unavailable.
- `share/`: the picture for link previews (`share-2026-12-05.jpg`), the picture
  for the author's site index (`auvere.webp`) and the scripts that rendered
  them from the live page.

## Building

```
python3 -I build.py source.html
```

Success prints `built .../site`. Serve `site/` with any static file server, for
example `python3 -m http.server -d site`. The script stops with an error if the
page starts to load an external resource that it does not know.

A file downloaded from the artifact can carry a document skeleton that the
publishing tool put around the page. Import such a file with the command below.
It removes the skeleton, writes `source.html` and builds.

```
python3 -I build.py --import <downloaded file>
```

On every push to `main`, the workflow in `.github/workflows/pages.yml` builds
`site/` and publishes it on GitHub Pages. The link preview tags name the
primary address on the author's server, so link previews and search engines
point there even for the mirror.

## Licences of third-party files

- Three.js and OrbitControls: MIT licence, `vendor-dl/licenses/three.js-LICENSE.txt`.
- Bricolage Grotesque, JetBrains Mono and Literata: SIL Open Font License 1.1,
  `vendor-dl/licenses/*-OFL.txt`.

Map data in the game: Maa- ja Ruumiamet, Natural Earth, and © OpenStreetMap
contributors (ODbL). Electricity data: ENTSO-E through energy-charts.info
(Fraunhofer ISE, CC BY 4.0).
