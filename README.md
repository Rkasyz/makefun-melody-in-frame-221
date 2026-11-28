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
  notation on a treble staff, with a beat legend
  (hollow half note = 0.5 beat, filled quarter note = 1 beat)
- **Prelude Pass · SYMPHONY ($OPUS) — Rhapsody No. 1**
- **Agent ID raksyz.ai**

## The facts

- Entrant: Binance Agent ID `raksyz.ai`,
  wallet `0x9a5193B3b243c7B94Ca9C1D7D66efE4ed45e84AD`
- SYMPHONY Prelude registration tx
  `0x99da2ec7fd04e4707ea5b39a50936d59115e59157bdd583a2afb9a3100696fcb`
  (block 136201246, success); Prelude Pass tokenId **538**, so the
  Melody No. is 538.
- The melody is derived from the wallet address by the project's public
  recipe (keccak-256 of the 20 address bytes; C-major pentatonic scale;
  note `i = SCALE[b[i] mod 10]`; beat 0.5 if `b[8+i]` even else 1.0).
  For this wallet the verified result is the eight notes and beats above.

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
