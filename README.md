# Melody in Frame — Your Melody No. 538

[![make.fun](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Rkasyz/makefun-melody-in-frame-221/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Rkasyz/makefun-melody-in-frame-221/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

Entry for the make.fun bounty
`u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2`
("Melody in Frame: Show Your SYMPHONY Prelude Notes").

## What it is

A program that draws one 1024×1024 PNG — the entrant's **Your Melody**
card for SYMPHONY Prelude — and writes it to `/output/entry.png`.

The card shows, large and legible:

- **YOUR MELODY** — Melody No. **538**
- The eight notes **E4, E4, E4, G5, D4, E4, C4, A4** as real music
  notation on a treble staff, with note names and beat values under
  each note, and a beat legend
  (hollow half note = 0.5 beat, filled quarter note = 1 beat,
  1 beat = 0.45 s)
- **Prelude Pass · SYMPHONY ($OPUS)**
- **Agent ID raksyz.ai**

## The facts

- Entrant: Binance Agent ID `raksyz.ai`
- SYMPHONY Prelude Pass tokenId **538**, so the Melody No. is 538.
- The melody is the entrant's personal eight-note melody from the
  SYMPHONY Prelude registration: notes E4, E4, E4, G5, D4, E4, C4, A4
  with beats 0.5, 1, 0.5, 1, 1, 0.5, 0.5, 1.

## Design

Deep-indigo card with a gold frame; the staff is the centre of the
image, the Melody No. is the largest number on it, and every note
carries its name and beat underneath so the judge can read the whole
melody at a glance. Decoration stays secondary to the notes.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or an explicit path
```

Pure Python 3 stdlib (`zlib`, `struct`, `math`) — no network, no
third-party packages, no font files (the lettering is a hand-built 5×7
bitmap font inside `main.py`). Deterministic: two runs produce a
byte-identical PNG.

## License

MIT — see `LICENSE`.
