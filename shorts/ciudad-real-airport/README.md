# Spain's ghost airport (Ciudad Real)

A 47-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration. Ciudad Real Central Airport opened in La Mancha in December 2008. It was Spain's first privately financed international airport and had a 4,000 m runway. Very few passengers came, the airlines left, and it closed in April 2012. At a court auction in July 2015, the only bid was €10,000.

The narrator is the blocky guy with curly brown hair and a black tee. He appears in the empty terminal, under the departures board, outside the chained doors at dusk and beside the car in the last shot.

## Files

- `scene.js` holds the whole timeline: 16 shots, the cast, the cameras and the per-shot lighting (dusty day, dusk, golden hour). Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
- `sets.js` builds the sets:
  - the La Mancha plain: field patchwork, olive groves, a ridge of white windmills and the distant sierra
  - the construction site, with a steel frame, two tower cranes, a dump truck, a concrete mixer and welding sparks
  - the terminal: an arched roof with skylights, tree columns, glass walls, the check-in row with "CERRADO" signs, a hanging departures board (busy, then empty), gate seating, a shuttered café and four banks of ceiling lights that switch off one by one
  - the airside: a 4 km runway with markings and edge lights, the apron, jet bridges, the control tower, a hangar and airstairs
  - the courtroom auction hall, with a lectern, a gavel, a "LOTE 1" painting of the airport on an easel, chairs and a wall clock
  - the parked car with a "SE VENDE 12.000 €" sign
- `plane.js` is the generic airliner (no airline logo or registration), with gear and lights.
- `blocky.js` is the character rig.
- `overlay.js` and `index.html` draw the on-screen graphics, themed on an airport:
  - a split-flap departures-board header for the date and place, flipping tile by tile
  - split-flap counters ($480M, MILLIONS, 4,000 M, 100,000, then $480M against €10,000 in red)
  - captions printed on cream ticket stubs, revealed word by word, with keywords underlined in crimson
  - boarding-pass cards for opening day and for the court auction, each with a rubber stamp
  - a red "CLOSED" split-flap end card
- `mix.py` and `master.sh` produce the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - The score is an original piece for nylon-string guitar, strings, piano and light percussion, in A minor with an Andalusian cadence.
  - It starts curious and gentle and grows hopeful through the dream terminal. It stops dead on "nobody came" and turns bright and ceremonial for opening day, then grand for the runway and the hall. It cuts out on "one problem", goes sparse and a little comic at the bored check-in desk, and melancholy on the apron.
  - A falling cadence plays as the doors are chained, and a low hit lands when the last lights go out. A half-step suspense ostinato carries "the craziest part", and curious pizzicato plays over the auction clock. A riser and a short silence lead into the gavel, and the opening motif returns, slower, for the ending.
  - Sound effects and ambience: construction clanks, a crane motor and diesel trucks; a PA chime, footsteps and roller cases in the busy terminal; a lone chime echoing through the empty one; skylarks and wind on the plain; the scissors snip, applause, a cheer and a confetti cannon; wind rush along the runway; a yawn at the desk; a full-thrust takeoff; the chain, the padlock click, the sign creaking, footsteps leaving and four breaker clunks with the light hum dropping; a tumbleweed; the auction-room clock, a paddle swish and the gavel; crickets and birds at golden hour.
  - The split-flap clacks, ticket and boarding-pass paper sounds and stamps come from `events.json`, which `ev.js` exports from the page.

## Build

```bash
npm install
npm run frames
npm run events
npm run mix
npm run video
```

The `frames` step renders headless with Chromium and Playwright and takes a while on a CPU.

## Facts used on screen

- **Opening:** Ciudad Real Central Airport (also known as Don Quijote Airport, and now Ciudad Real International Airport) opened in December 2008. It was Spain's first privately financed international airport.
- **Cost:** estimates vary widely. Around €450 million (roughly $480 million) is commonly cited, and some estimates run past €1 billion.
- **Runway:** 4,000 m, one of the longest in Europe.
- **Passengers:** only around 100,000 used it in total over its first few years, against plans for millions a year.
- **Airlines leaving and closure:** the few airlines that flew there pulled out, and the airport closed in April 2012.
- **The auction (17 July 2015):** the only bid was €10,000, from a Chinese-led investment group, Tzaneen International. The court rejected it as far too low.
- **The sale:** the airport was sold in April 2016 for €56.2 million.

## Narration vs. the record

The voiceover says the facilities "were sold at auction for just 10,000 euros" and that the airport "ended up selling for less than some cars". According to the sources below, €10,000 was the only bid at the July 2015 auction. The court rejected it, and the airport was actually sold in 2016 for €56.2 million.

The video keeps the narration as recorded. The on-screen text stays accurate: the auction card says "Only bid", the €10,000 counter reads "Only bid", and its note says the bid was later rejected as too low, with the 2016 sale for €56.2M. For a fully accurate version, re-record the last lines. For example: "The only bid at auction was just 10,000 euros, less than some cars. A judge threw it out, and it later sold for about 56 million."

Sources:
- [Wikipedia: Ciudad Real International Airport (Don Quijote Airport)](https://en.wikipedia.com/wiki/Don_Quijote_Airport)
- [Al Jazeera: billion-dollar Spanish airport sold for 10,000 euros](https://www.aljazeera.com/economy/2015/7/18/billion-dollar-spanish-airport-sold-for-10000-euros)
- [The Local Spain: €450m airport sells for bargain €10,000](https://www.thelocal.es/20150717/spains-450m-airport-sells-for-bargain-10000)
- [Bloomberg: Spanish ghost airport finds Chinese buyer for less than $11,000](https://www.bloomberg.com/news/articles/2015-07-17/spanish-ghost-airport-finds-chinese-buyer-for-less-than-11-000)
- [Space Daily: Asian fund offers 10,000 euros to buy Spanish airport](https://www.spacedaily.com/reports/Asian_fund_offers_10000_euros_to_buy_Spanish_airport_999.html)
- [Business Standard (PTI): Spain sells off ghost airport](https://www.business-standard.com/article/pti-stories/spain-sells-off-ghost-airport-116041600033_1.html)
- [The Olive Press: Ciudad Real ghost airport finally sold for €56.2 million](https://theolivepress.es/spain-news/2016/04/20/ciudad-real-ghost-airport-finally-sold-for-e56-2-million)
- [Público: Ciudad Real airport sold for €56 million](https://www.publico.es/economia/aeropuerto-ciudad-real-vendido-56.html)
- [thinkSPAIN: Ciudad Real airport to close](https://www.thinkspain.com/news-spain/21060/ciudad-real-airport-to-close-tomorrow)
- [aeroTELEGRAPH: Vueling leaves Ciudad Real](https://www.aerotelegraph.com/vueling-verlaesst-ciudad-real)
- [Euro Weekly News (June 2026): Spain's abandoned ghost airport comes back to life](https://euroweeklynews.com/2026/06/16/spains-abandoned-ghost-airport-finally-comes-back-to-life-after-14-years/)

## Simplifications

- **The terminal and site:** both are low-poly reconstructions that follow the real airport's general layout (a long glass terminal with an arched roof, a single 4 km runway and the La Mancha plain around it). They are not exact copies of the buildings. The windmills are the classic La Mancha type, placed on a ridge for the aerial shot. The departures board lists generic destinations.
- **People:** no real person is portrayed. The officials, workers, travellers, check-in agents, the auctioneer and the bidder are generic characters. The ribbon-cutting is an illustration of opening day, not a recreation of a filmed event.
- **The auction:** the auction room, lectern, paddle and gavel are illustrative. They are not a record of how the court ran the sale.
- **The car:** its "SE VENDE 12.000 €" sign shows that €10,000 is less than an ordinary used car. It is not a real listing.
