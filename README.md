# Please Feed Mittens

A first-person horror game for the browser, set in an old Filipino house. You are Father Sam, and the family has sent for a priest.
There are six cats in this house. You count seven.

**Play it here: https://please-feed-mittens.vercel.app**

**Warning:** blood, gore, screaming and sudden scares. Best played with headphones, on a computer with a mouse and keyboard.

## Play on your own computer

Needs [Node.js](https://nodejs.org) 22 or newer.

```
npm install
npm run dev
```

Then open http://localhost:5190. `npm run build` makes the finished site in `dist/`.

## Controls

| Key | What it does |
| --- | --- |
| W A S D, mouse | Walk, look around |
| E | Open, talk, pet, hide (hold it for chores) |
| B | Read the book |
| Q | Hold up or put away the book |
| G | Show or hide the way |

The other keys are listed in the game under Options.

## What is where

- `src/`: the game (three.js)
- `public/`: models, house, sounds and voices the game loads
- `tools/`: scripts that made them (Python and Blender); the working art and raw recordings are not in this repo
- `tests/`: automatic checks and a bot that plays the game

## Credits

- Voices and some sound effects made with [elevenlabs.io](https://elevenlabs.io)
- People adapted from the [Microsoft Rocketbox Avatar Library](https://github.com/microsoft/Microsoft-Rocketbox) (MIT, see `public/models/LICENSE-rocketbox.md`)
- Built with [three.js](https://threejs.org) and [Vite](https://vite.dev)
