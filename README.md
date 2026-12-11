# Jellycube Cracktro (Echelon, Dreamcast)

The "Jelly" cracktro written in 2001 by **Volk0r** for the console cracking group **Echelon**,
with its jelly cube, as seen on their Dreamcast releases (90 Minutes, Bomberman Online, Rez...).
This repository builds it on its own, with the example texts of its sources.

The original sources come from the `jelly` folder of the
[DreamCastIntros](https://github.com/miniupnp/DreamCastIntros) repository. This is a bare-metal
program: no KallistiOS, no libc, linked directly at `0x8c010000`.

## How it works

The intro is not run alone: `Jellylink`, a host tool, links it with a text file, an S3M module, a
scroll text and the game's boot file, then LZO-packs the result. When the intro is left, it starts
the game.

`jellycube.ini` keeps the example inputs of the sources: `descbidon.txt` ("Game Name (c) Company
name"), the "Brand new intro !!!" scroll text and `AMERICAN.S3M`. The "game" is an exit program
given at build time, such as GinExit, which returns to a Ginsu disc menu, or to the Dreamcast menu
when there is none.

`make disc` pads that program with 0xFF up to 745280 bytes, the layout of the released cracktros
(90 Minutes). Without that tail the intro froze on a real console during its exit animation, with
the music still playing; with it, it starts the exit program as the released ones do.


## What changed for a modern toolchain

The original repository ships the intro prebuilt (`Jelly.bin`, kept as `assets/Jelly_sources.bin`)
and its sources could not be built again. Now they can, and the linker works on a 64-bit host:

- `Jellylink` wrote its `TR_datas` struct of pointers with `fwrite`: built for a 64-bit host, every
  pointer took 8 bytes and the intro read garbage (artifacts, then a reset instead of the game). On
  the host side `TRdatas.h` now has fixed 32-bit fields, and `Jellylink.c` stores the addresses it
  computes as 32-bit values; the Dreamcast side keeps the original struct.
- `K-ECH320.H` (Kenet's logo, `logo_kenet`) was missing: it is made again from
  `gfx/K-ECH320.SCX` with the original `readpal` tool (`make logo`). The result is byte for byte
  the logo inside the prebuilt binary.
- `TRdatas.c`: the Echelon logo text was a multi-line string literal, which only GCC 2 accepted.
  It is now one literal per line, the same string (also checked against the prebuilt binary).
- `maple.s`: `shll r4,r5,16` is rejected by modern gas, now `mov r4,r5` / `shll16 r5`.
- The few files used from the `myintros` and `lzo` folders (`dc.*`, `fmath.*`, `minilzo.*`,
  `lzoconf.h`, `tetsuo2.h`) are copied into `src/`, and their `#include`s made local.
- `src/Makefile` is new: gnu89 dialect, `-fno-reorder-functions` (otherwise GCC puts `main()`
  before crt0's `start` at the load address), `Jellylink` built by the host compiler, and the
  `.stack` section left out of the binary (it sits at `0x3FFFFF00`).
- The host tools (`bin2c.c`, `bmp2vmulcd.c`, `seek.c`, `readpal.c`, `bin2h.py`) are in
  `tools/`.

`assets/Jelly_release.bin` is the intro of the released cracktros (cut from 90 Minutes, October
2001), a later version than `Jelly_sources.bin` and known to run on the console. `make disc` links
it by default; the intro built from source has not been run on a console yet.

## Build

Using [DreamSDK](https://www.dreamsdk.org/) (or any `sh-elf` toolchain and a host `gcc`), from the
project root:

```bash
./build.sh
./build.sh disc GINEXIT=path/to/GINEXIT.BIN
./build.sh disc GINEXIT=path/to/GINEXIT.BIN INTRO=jellycube.bin
```

The first command makes `src/jellycube.bin` and `src/Jellylink`, the second
`src/jellycube_disc.bin` (and its packed form, `jellycube_disc.bin.lzo`) with the released intro,
the third the same with the intro built from source. `./clean.sh` removes the build outputs.
Relative `GINEXIT` and `INTRO` paths are relative to `src/`.

## Disc

`cd_root/` holds the files of the selfboot disc: `IP.BIN` (bootstrap loading an unscrambled
`00JELLY.BIN`, with the Echelon license screen logo). The disc also gets a copy of `LICENSE`
and `00JELLY.BIN`, which is `jellycube_disc.bin` (released intro) patched by binhack for the
disc's MSINFO.

## Credits

- **Volk0r** (Echelon): code
- **JiBe**, **Kenet** (Echelon): graphics
- **rez**: design, music
- **Megan Potter**: AICA S3M player (credited as Dan Potter in the original notice)
- **Markus F.X.J. Oberhumer**: miniLZO

## License

Public domain (see `LICENSE`), except the S3M player (`LICENSE.s3mplay`) and miniLZO (GPL, see
`src/minilzo.c`).
