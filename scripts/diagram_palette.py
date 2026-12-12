"""Select source-backed colors by process role or physical identity on white."""
import argparse
import json
from matplotlib.colors import to_hex, to_rgba
from palette_selection import _contrast, _rgb, select_palette


def mix(a, b, fraction):
    x, y = _rgb([a, b])
    return to_hex(x * (1 - fraction) + y * fraction).upper()


def contrast(a, b):
    return float(_contrast(_rgb([a]), b)[0])


def plan(mode, objects, *, colors=None, palette_id=None):
    if mode not in ('flowchart', 'schematic') or not objects or any(not k.strip() for k in objects):
        raise ValueError('Choose a diagram type and provide unique nonblank identities')
    flow = mode == 'flowchart'
    source = select_palette('schematic', role='categorical', objects=objects,
                            mark='line' if flow else 'fill', colors=colors, palette_id=palette_id)
    ink, white = '#192635', '#FFFFFF'
    roles = {}
    for name, base in source['object_colors'].items():
        if to_rgba(base)[-1] != 1:
            raise ValueError('Assign opaque identities before deriving material shading')
        fill = mix(base, white, .86) if flow else base
        edge = base
        for step in range(1, 11):
            if contrast(edge, white) >= 3 and (not flow or contrast(edge, fill) >= 3):
                break
            edge = mix(base, ink, step/10)
        label = max(['#000000', white, ink], key=lambda c: contrast(c, fill))
        if contrast(ink, fill) >= 4.5:
            label = ink
        role = dict(source_color=base, fill=fill, outline=edge, label=label,
                    label_contrast=round(contrast(label, fill), 2))
        if flow:
            role.update(port=edge)
        else:
            role.update(optional_highlight=mix(base, white, .26), optional_shadow=mix(base, ink, .21))
        roles[name] = role
    return dict(mode=mode, source=source, roles=roles, background=white,
                connections={'forward': ink, 'return': 'use sending port and separate lane'} if flow
                else {'vector': ink, 'leader': '#55606B', 'field': 'choose independent quantitative normalization'},
                derived='Only source_color is a palette entry. Other colors are design derivatives on white.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['flowchart', 'schematic'])
    p.add_argument('--objects', nargs='+', required=True)
    exclusive = p.add_mutually_exclusive_group()
    exclusive.add_argument('--colors', nargs='+')
    exclusive.add_argument('--palette-id')
    print(json.dumps(plan(**vars(p.parse_args())), indent=2, ensure_ascii=False))
