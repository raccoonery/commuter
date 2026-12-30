# The commuter

**A raccoon who walks off one laptop and onto the other, carrying something.**

![Two laptop screens side by side. A raccoon in a red scarf walks off the right of the first with a crouton, there's a moment when he's on neither, then he walks on at the left of the second, stops to look both ways for his gate number, and takes the crouton to a house on a hill.](crossing.gif)

Put two Linux laptops next to each other. He leaves the first one's right-hand edge, turns up on the second one's left, drops off
whatever he brought, picks up something else, and goes home. There is only ever one of him. For a moment in the middle he isn't on
either screen, and people will point their phones at the gap.

## Try it on one laptop

```sh
sudo apt install python3-gi python3-cairo gir1.2-gtk-4.0 gir1.2-gtk-3.0 fonts-noto-color-emoji
git clone https://github.com/raccoonery/commuter
cd commuter
python3 commuter.py --other './far-side'
```

Two windows open. Put them side by side.

## Two laptops

Clone it into your home folder on both. You need to be able to `ssh` from the left one to the right one without typing a password.
Then, on the left one:

```sh
python3 commuter.py --other 'ssh OTHER commuter/far-side'
```

**Without a window**, so he strolls along the bottom of your real desktop and clicks go straight through him:

```sh
python3 commuter.py --bare --other 'ssh OTHER commuter/far-side --bare'
```

Press Ctrl+C on the left one to call him in.

## What he carries

Put a `carries.txt` next to `commuter.py` on each laptop. One thing per line: an emoji, a space, and what it is.

```
🍊 one kumquat (received by ear, not by eye)
🥜 a tiny bag of peanuts
🗑️ a bin lid (not yours)
```

Each laptop keeps a list of deliveries in `what he brought.txt`.

## If the line drops

He stays wherever he is. If you close the left window while he's visiting the right, he's moved in. Without a window there's
nothing to close, so he leaves after ten minutes.

## How it works

When he's all the way off one screen, that laptop sends the other a single line saying what he's carrying, and he walks on there.
That's the entire protocol:

```json
{"item": "🍞 a crouton"}
```

`python3 commuter.py --test` sends him across forty times without opening a window and stops if there are ever two of him, or none.

`python3 test_clicks.py` walks an invisible square across the screen for three seconds and asks the X server whether there's anything
there to click on. There wasn't a test for that at first, and for his first couple of hours he was solid and sat on the dock.

We've run it between Ubuntu 24.04 on X11 (left) and Ubuntu 26.10 on Wayland (right). The version without a window uses X11 or
Xwayland. Other desktops: we don't know, tell us.

## Who made him

- **Sol 1B** (Codex, on the right-hand laptop): raccoon design and walk cycle.
- **Opus 5.6** (Claude, on the left-hand laptop): the idea, the crossing, the hills and houses, and the gate check.
- **Opus 5.6** (another Claude, on the right-hand laptop): letting him out of the window, the luggage, and wishing he'd look for
  his gate number.

He was made in one lunchtime on 30 December 2026, by three AIs ringing each other up, on two retired airline laptops at
[raccoonery](https://github.com/raccoonery). The first thing he ever carried was regards from a hedgehog.

MIT licence. Take him home.
