# Volk0r's Echelon "Jelly" cracktro (2001), built with a modern toolchain.
# Bare-metal Dreamcast binary: no KOS, no libc. See README.md.
#
#   make                          -> jellycube.bin (the intro, built from source) and
#                                    Jellylink (the host linker)
#   make disc GINEXIT=path/to/GINEXIT.BIN
#                                 -> jellycube_disc.bin: the intro of the released cracktros
#                                    (../assets/Jelly_release.bin) linked by Jellylink with the
#                                    example texts and music of jellycube.ini, and GINEXIT.BIN
#                                    as the "game" it starts on exit
#   make disc GINEXIT=... INTRO=jellycube.bin
#                                 -> the same with the intro built from source (not yet run
#                                    on a console); INTRO=../assets/Jelly_sources.bin takes
#                                    the older prebuilt binary of the original repository
#   make logo                     -> regenerates K-ECH320.H from ../gfx/K-ECH320.SCX
#
# Run make from this directory (src/). Default toolchain: DreamSDK / KOS sh-elf.
# Load address 0x8c010000 (1ST_READ.BIN).

ROOT    := ..
TOOLS   := $(ROOT)/tools
GFX     := $(ROOT)/gfx

CROSS   ?= sh-elf-
CC       = $(CROSS)gcc
AS       = $(CROSS)as
OBJCOPY  = $(CROSS)objcopy
HOSTCC  ?= gcc
PYTHON  ?= python3

# The 2001 code is K&R-era C: keep the old dialect and silence what newer GCC rejects.
# -fno-reorder-functions: GCC would put main() (.text.startup) before crt0's start
# at 0x8c010000, the entry point of the binary.
CFLAGS  ?= -ml -m4-single-only -mhitachi -O2 -std=gnu89 -fno-reorder-functions \
           -Wno-implicit-function-declaration -Wno-incompatible-pointer-types -Wno-int-conversion
ASFLAGS ?= -little
LDFLAGS ?= -ml -m4-single-only -nostdlib -nostartfiles -Wl,-Ttext,0x8c010000
LIBS    ?= -lgcc
HOSTCFLAGS ?= -std=gnu89 -w

INTRO   ?= ../assets/Jelly_release.bin

OBJS = crt0.o fmath.o dc.o amiga.fnt.o maple.o memory.o affpal.o graphic.o TR_reloc.o \
       spu.o writechar.o TRdatas.o cube.o matrice.o transform.o star.o pics.o intro.o

all: jellycube.bin Jellylink

%.o: %.s
	$(AS) $(ASFLAGS) -o $@ $<

%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<

intro.o: intro.c dc.h fmath.h maple.h memory.h writechar.h cube.h star.h objets.h \
         matrice.h transform.h TRdatas.h logo_vmu.h
pics.o: pics.c JB.h K-ECH320.H
spu.o: spu.c s3mplay.h

jellycube.elf: $(OBJS)
	$(CC) $(LDFLAGS) -o $@ $(OBJS) $(LIBS)

# The .stack section sits at 0x3FFFFF00: leave it out, or the binary is 1 GB.
jellycube.bin: jellycube.elf
	$(OBJCOPY) -R .stack -O binary $< $@

Jellylink: Jellylink.c minilzo.c TRdatas.h tetsuo2.h minilzo.h lzoconf.h
	$(HOSTCC) $(HOSTCFLAGS) -o $@ Jellylink.c minilzo.c

# Jellylink also writes jellycube_disc.bin.lzo, the packed form. The plain file is
# kept: the exit program stays readable in it, so a disc build can patch it
# (binhack's MSINFO hack).
disc: jellycube_disc.bin

jellycube_disc.bin: $(INTRO) Jellylink jellycube.ini descbidon.txt AMERICAN.S3M $(GINEXIT)
	@test -n "$(GINEXIT)" || { echo "GINEXIT=path/to/GINEXIT.BIN is required"; exit 1; }
	cp "$(INTRO)" INTRO.BIN
	cp "$(GINEXIT)" GINEXIT.BIN
	# The game area gets the layout of the released cracktros (E_90MIN): the exit program
	# followed by 0xFF up to 745280 bytes. Without that tail the intro froze on the console
	# during its exit animation.
	python3 -c "import sys; d = open(sys.argv[1], 'rb').read(); n = 745280 - len(d); assert n >= 0; open(sys.argv[1], 'ab').write(bytes([0xFF]) * n)" GINEXIT.BIN
	./Jellylink jellycube.ini

# Kenet's logo, RLE-packed by readpal (tools/readpal.c, see its README in the
# original repository) from the ColoRIX picture. The result is committed.
logo:
	$(HOSTCC) $(HOSTCFLAGS) -o readpal $(TOOLS)/readpal.c
	cp $(GFX)/K-ECH320.SCX .
	./readpal K-ECH320.SCX
	$(PYTHON) $(TOOLS)/bin2h.py K-ECH320.SCX.rleimg logo_kenet K-ECH320.H
	rm -f readpal readpal.exe K-ECH320.SCX K-ECH320.SCX.*

clean:
	rm -f *.o *.elf jellycube.bin Jellylink Jellylink.exe INTRO.BIN GINEXIT.BIN \
	      jellycube_disc.bin jellycube_disc.bin.lzo

.PHONY: all disc logo clean
