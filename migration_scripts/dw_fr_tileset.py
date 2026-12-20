#!/usr/bin/env python3
"""
Convierte tilesets exportados con AdvanceMap desde un hack de FireRed
(.dib de 24 bits + .pal + .bvd) al formato de pokeemerald-expansion.

FireRed:  primario 640 tiles / 640 metatiles / 7 paletas
Emerald:  primario 512 tiles / 512 metatiles / 6 paletas

Solucion: el primario de Emerald recibe los primeros 512 tiles/metatiles y
las paletas 0-5. Lo que sobra del primario FR (tiles y metatiles 512-639 y la
paleta 6) se coloca AL INICIO de cada secundario de Emerald. Asi los indices
de tile, de metatile y de paleta quedan identicos a los de FireRed, y los
.map exportados de AdvanceMap se pueden usar sin remapear bloques.

Uso:
  dw_fr_tileset.py primary   <carpeta_fr> <Tileset.dib> <dir_salida_emerald>
  dw_fr_tileset.py secondary <carpeta_fr_primario> <carpeta_fr_secundario> \
                   <TilesetN> <dir_salida_emerald> [paletas_relleno_dir]

La carpeta del primario debe tener Tileset0.dib/.pal/.bvd y Pal0..Pal6.pal.
La del secundario TilesetN.dib/.pal/.bvd y opcionalmente Pal7..Pal12.pal.
"""
import os, struct, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GBAGFX = os.path.join(REPO, 'tools', 'gbagfx', 'gbagfx')

ns = {}
exec(open(os.path.join(REPO, 'migration_scripts', 'frlg_metatile_behavior_converter.py')).read()
     .replace('if __name__ == "__main__":', 'if False:'), ns)
FB, EB, F2E = ns['FRLG_BEHAVIORS'], ns['EMERALD_BEHAVIORS'], ns['FRLG_TO_EMERALD']

unknown_behaviors = {}


def read_pal(path):
    p = open(path, 'rb').read()
    return [tuple(p[j * 4:j * 4 + 3]) for j in range(16)]


def write_jasc(path, colors):
    with open(path, 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n')
        for r, g, b in colors:
            f.write('%d %d %d\n' % (r & 0xF8, g & 0xF8, b & 0xF8))


def read_jasc(path):
    lines = open(path).read().split('\n')[3:19]
    return [tuple(map(int, l.split())) for l in lines]


def dib_tiles(path, palette):
    """Reconstruye los indices 4bpp desde un .dib de 24 bits pintado con 'palette'."""
    b = open(path, 'rb').read()
    off = struct.unpack('<I', b[10:14])[0]
    w, h = struct.unpack('<ii', b[18:26])
    bpp = struct.unpack('<H', b[28:30])[0]
    assert bpp == 24, 'se esperaba un .dib de 24 bits'
    if len(set(palette)) != 16:
        raise SystemExit('la paleta del .dib tiene colores repetidos: indices ambiguos')
    stride = (w * 3 + 3) & ~3
    lut = {(c[2], c[1], c[0]): i for i, c in enumerate(palette)}

    def px(x, y):
        o = off + (h - 1 - y) * stride + x * 3
        return lut[tuple(b[o:o + 3])]

    out = bytearray()
    tw = w // 8
    for t in range(tw * (h // 8)):
        tx, ty = t % tw, t // tw
        for y in range(8):
            for x in range(0, 8, 2):
                out.append(px(tx * 8 + x, ty * 8 + y) | px(tx * 8 + x + 1, ty * 8 + y) << 4)
    return bytes(out)


def read_bvd(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[:4])[0]
    assert len(b) >= 4 + 20 * n, 'bvd truncado'
    mt = list(struct.unpack('<%dH' % (n * 8), b[4:4 + 16 * n]))
    at = list(struct.unpack('<%dI' % n, b[4 + 16 * n:4 + 20 * n]))
    return mt, at


def conv_attr(a):
    beh = a & 0x1FF
    layer = (a >> 29) & 3
    if beh in FB:
        e = EB[F2E[FB[beh]]]
    else:
        unknown_behaviors[beh] = unknown_behaviors.get(beh, 0) + 1
        e = 0
    return e | (layer << 12)


def write_tileset(d, tiles, mt, at, pals):
    os.makedirs(os.path.join(d, 'palettes'), exist_ok=True)
    open(os.path.join(d, 'metatiles.bin'), 'wb').write(struct.pack('<%dH' % len(mt), *mt))
    open(os.path.join(d, 'metatile_attributes.bin'), 'wb').write(
        struct.pack('<%dH' % len(at), *[conv_attr(a) for a in at]))
    for i, p in enumerate(pals):
        write_jasc(os.path.join(d, 'palettes', '%02d.pal' % i), p)
    tmp4 = os.path.join(d, '_tmp.4bpp')
    tmpp = os.path.join(d, '_tmp.gbapal')
    open(tmp4, 'wb').write(tiles)
    gray = b''.join(struct.pack('<H', (v << 10) | (v << 5) | v) for v in [31 - 2 * i for i in range(16)])
    open(tmpp, 'wb').write(gray)
    subprocess.run([GBAGFX, tmp4, os.path.join(d, 'tiles.png'), '-palette', tmpp, '-width', '16'], check=True)
    os.remove(tmp4)
    os.remove(tmpp)
    print('%s: %d tiles, %d metatiles' % (d, len(tiles) // 32, len(mt) // 8))


def load_primary(src):
    pals = [read_pal(os.path.join(src, 'Pal%d.pal' % i)) for i in range(7)]
    tiles = dib_tiles(os.path.join(src, 'Tileset0.dib'), read_pal(os.path.join(src, 'Tileset0.pal')))
    mt, at = read_bvd(os.path.join(src, 'Tileset0.bvd'))
    assert len(tiles) == 640 * 32 and len(mt) == 640 * 8, 'primario FR inesperado'
    return tiles, mt, at, pals


def main():
    mode = sys.argv[1]
    prim = sys.argv[2]
    ptiles, pmt, pat, ppals = load_primary(prim)
    if mode == 'primary':
        out = sys.argv[3]
        pals = ppals[:6] + [ppals[6]] + [ppals[0]] * 9
        write_tileset(out, ptiles[:512 * 32], pmt[:512 * 8], pat[:512], pals)
    elif mode == 'secondary':
        src, name, out = sys.argv[3], sys.argv[4], sys.argv[5]
        filler = sys.argv[6] if len(sys.argv) > 6 else None
        stiles = dib_tiles(os.path.join(src, name + '.dib'), read_pal(os.path.join(src, name + '.pal')))
        smt, sat = read_bvd(os.path.join(src, name + '.bvd'))
        tiles = ptiles[512 * 32:] + stiles
        mt = pmt[512 * 8:] + smt
        at = pat[512:] + sat
        assert len(tiles) <= 512 * 32 and len(mt) <= 512 * 8
        pals = []
        missing = []
        for i in range(16):
            if i < 6:
                pals.append(ppals[i])
            elif i == 6:
                pals.append(ppals[6])
            else:
                f = os.path.join(src, 'Pal%d.pal' % i)
                if os.path.exists(f):
                    pals.append(read_pal(f))
                elif filler and os.path.exists(os.path.join(filler, '%02d.pal' % i)):
                    pals.append(read_jasc(os.path.join(filler, '%02d.pal' % i)))
                    if i <= 12:
                        missing.append(i)
                else:
                    pals.append(ppals[0])
                    if i <= 12:
                        missing.append(i)
        write_tileset(out, tiles, mt, at, pals)
        if missing:
            print('AVISO: faltan Pal%s.pal; se usaron paletas provisionales' % ','.join(map(str, missing)))
    if unknown_behaviors:
        print('comportamientos FR desconocidos (puestos a 0):',
              {hex(k): v for k, v in sorted(unknown_behaviors.items())})


if __name__ == '__main__':
    main()
