# The First Webcam (the Trojan Room coffee pot, Cambridge, 1991)

A 42-second vertical Short about the tired researchers who pointed a camera at their coffee pot and ended up making webcam history. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `trojan-room-coffee.mp4` (1080×1920, 30 fps, 42.0 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.6 | POV: you tip the coffee pot over your mug. Two drops come out. |
| 2.6–3.9 | The Computer Laboratory tower in Cambridge, autumn 1991. |
| 3.9–5.4 | **The narrator** in the office with an empty mug, dressed as a researcher of 1991 (forest-green Fair Isle jumper, pale blue shirt collar, brown cords, desert boots), with the same cube hair as in the earlier Shorts. |
| 5.4–7.6 | The building sliced open. A dotted line hops from a desk, up the stairs, to the coffee. |
| 7.6–10.7 | People hurry up and down the stairs. One of them gets there and turns the pot upside down. |
| 10.7–13.3 | **The narrator** draws the plan on the blackboard: pot, camera, computer. |
| 13.3–15.5 | POV: the camera goes on a lab stand. The signal runs under the floor and a picture appears. |
| 15.5–18.8 | The little grey pot in the corner of the screen, then everybody at their desks. |
| 18.8–21.3 | From above: people walking back and forth, footprints piling up, then fading away. |
| 21.3–24.1 | The coffee drops a little with every new picture. Time to run. |
| 24.1–28.5 | **The narrator** at the door of the Trojan Room, then the pot and its camera. |
| 28.5–32.0 | November 1993: the picture loads in a web browser, and lines spread from Cambridge across the globe. |
| 32.0–34.3 | People watching it somewhere snowy and somewhere sunny. |
| 34.3–39.1 | **The narrator** with a full mug, then beside the last pot in a museum, in front of a wall of video calls. |
| 39.1–42.0 | The last picture. The screen switches off. End card. |

## Facts used

- In 1991 about 15 researchers in the Systems Group at the Cambridge Computer Laboratory shared one filter coffee machine. It stood in the corridor just outside a room called the Trojan Room.
- Some of them worked in other parts of the building and had several flights of stairs to climb, often for nothing.
- They fixed a camera to a laboratory retort stand, pointed it at the machine, and ran the wires under the floor to a frame-grabber in the Trojan Room. Paul Jardetzky wrote the server and Quentin Stafford-Fraser wrote the viewer, XCoffee. It took about a day.
- The picture was 128 × 128 pixels, in greyscale, and changed about three times a minute.
- In November 1993 Daniel Gordon and Martyn Johnson put it on the World Wide Web. By 1998 it had been requested more than two million times.
- It was switched off on August 22, 2001, when the laboratory moved. The last machine, a Krups, sold on eBay for £3,350 and is now shown at the Heinz Nixdorf MuseumsForum in Paderborn, Germany.

**Where to be careful.**
- The narration says the coffee machine was "in another room". By the researchers' own account it was in the corridor outside the Trojan Room, so that is where the video puts it.
- "Two million" counts hits, not different people.
- The pot in the museum is the last of four or five machines used over the years, not the one from 1991.

What is dramatised or simplified:
- The laboratory, corridor, offices and museum are typical of the time and place, not copies of photographs. The tower is our own simplified design, not a copy of the real one.
- The faces are invented, and no character stands for a real researcher. The posters, the coffee club tally, the blackboard drawing and the text on the web page are invented too.
- The snowy room, the sunny room and the places on the globe are examples. We have no list of who was watching.
- The coffee percentages are an illustration.
- The narrator is a guide. He was not there in 1991.

## Sources

Quentin Stafford-Fraser's own pages ([biography of the pot](https://www.cl.cam.ac.uk/coffee/qsf/coffee.html), [timeline](https://www.cl.cam.ac.uk/coffee/qsf/timeline.html), [Communications of the ACM, 2001](https://www.cl.cam.ac.uk/coffee/qsf/cacm200107.html), [switch-off](https://www.cl.cam.ac.uk/coffee/qsf/switchoff.html)), [Wikipedia](https://en.wikipedia.org/wiki/Trojan_Room_coffee_pot), [MIT Technology Review](https://www.technologyreview.com/2001/06/01/235785/coffee-cam/amp/), [Guinness World Records](https://www.guinnessworldrecords.com/world-records/114885-first-webcam), [Raspberry Pi](https://www.raspberrypi.com/news/coffee/), [Make Tech Easier](https://maketecheasier.com/cambridge-trojan-room-coffee-pot-first-webcam/) and [History of Information](https://www.historyofinformation.com/detail.php?id=1507). The Cambridge pages could not be opened directly from here, so they were read as search results and excerpts. The map outlines come from [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. Five plucked notes ask one question all the way through: is there any coffee? The question climbs the stairs, gives up over the empty pot, and gets its answer (the same notes turned to rise) when the idea arrives. The answer picks up a soft computer pulse along the wire, grows into strings and horns for the name and the globe, and is left to a piano at the switch-off. The drips, stairs, chalk, clamp, keyboards, picture updates, pouring and power-off are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1260 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The props are in `lab.js`, the rooms in `rooms.js`, the street, the cutaway building and the globe in `outside.js`, the shots in `nm/`. The grey pictures on the screens are taken inside the scene, by a small camera standing where the real one stands in the set. `npm run clipcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, flickering surfaces and jerky motion.
