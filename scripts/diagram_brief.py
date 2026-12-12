"""Assemble a scientific diagram prompt from verified facts. Never render or change pixels."""
from pathlib import Path
import argparse
import json
import math

from diagram_palette import plan
from diagram_audit import resolution

INDEX = Path(__file__).resolve().parents[1] / 'references' / 'diagram-patterns.json'


def clean(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Expected text for ' + field)
    return value.strip()


def build(spec, index=None):
    db = index if index is not None else json.loads(INDEX.read_text(encoding='utf8'))
    key = spec['pattern']
    pattern = db['patterns'][key]
    kind = pattern['kind']
    nodes = spec['nodes']
    if not isinstance(nodes, dict) or not nodes:
        raise ValueError('Use a dictionary of physical objects or stages')
    for k, v in nodes.items():
        clean(k, 'node id')
        clean(v, k)
    edges = spec.get('edges', [])
    if not isinstance(edges, list) or (kind != 'science' and not edges):
        raise ValueError('List the directed edges of a workflow')
    path = []
    pairs = set()
    connected = set()
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 3:
            raise ValueError('An edge has [source, destination, instruction]')
        a, b, meaning = edge
        if a not in nodes or b not in nodes:
            raise ValueError('Unresolved endpoint ' + str(edge))
        desc = clean(meaning, 'edge meaning')
        token = (a, b, desc)
        if token in pairs:
            raise ValueError('Repeated edge ' + str(edge))
        pairs.add(token)
        connected.update((a, b))
        path.append(f'{a} -> {b} ({desc})')
    if kind == 'flow' and connected != set(nodes):
        raise ValueError('Unconnected stage. Put context in the composition instead.')
    if key in ('loop', 'hybrid'):
        graph = {n: set() for n in nodes}
        for a, b, _ in pairs:
            graph[a].add(b)
        for k in graph:
            for a in graph:
                if k in graph[a]:
                    graph[a].update(graph[k])
        if not any(a in graph[a] for a in graph):
            raise ValueError('This pattern requires an explicit return. Select another pattern for an open path.')
    labels = spec['labels']
    if not isinstance(labels, list):
        raise ValueError('Labels must be a list, possibly empty')
    labels = [clean(x, 'label') for x in labels]
    roles = spec.get('accents', [])
    if not isinstance(roles, list) or len(set(roles)) != len(roles):
        raise ValueError('List each accent role once')
    if spec.get('colors') and spec.get('palette_id'):
        raise ValueError('Use colors or palette_id, not both')
    if not roles and (spec.get('colors') or spec.get('palette_id')):
        raise ValueError('Name the accent roles')
    pal = None
    if roles:
        pal = plan('flowchart' if kind == 'flow' else 'schematic', roles,
                   colors=spec.get('colors'), palette_id=spec.get('palette_id'))
    hues = ', '.join(f'{k}: {v["source_color"]}' for k, v in pal['roles'].items()) if pal else 'neutral ink only'
    ratio = spec.get('aspect', [2, 1])
    if not isinstance(ratio, list) or len(ratio) != 2 or not all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in ratio):
        raise ValueError('Supply two positive lengths for aspect')
    width = spec.get('width_mm', 85)
    if type(width) not in (int, float) or not math.isfinite(width) or width <= 0:
        raise ValueError('width_mm must be positive')
    size = [width, width * ratio[1] / ratio[0]]
    dpi = spec.get('dpi', 600)
    target = resolution((0, 0), size, dpi)['required_px']
    pieces = [
        f'Original scientific journal illustration. One coherent figure, aspect {ratio[0]}:{ratio[1]}, pure white ground. Readable at {width} mm width.',
        clean(spec['scene'], 'scene'),
        pattern['design'],
        'Object inventory (IDs are private instructions). ' + ' | '.join(k + ' = ' + v for k, v in nodes.items()),
        'Directed connections. ' + (' | '.join(path) if path else 'None.'),
        'Use only the specified connections. One compact solid arrowhead at each destination. No arrowheads on label leaders.',
        'Neutral charcoal strokes, precise contours, white unboxed space. Accent roles: ' + hues + '. Restrict color to these roles. Let arrows and objects carry the meaning.',
        'Preserve flat linework for abstract components. Use thin square outlines only where necessary. No UI styling, oversized headings, colored background panels, logos, captions, invented measurements or decorative arrows.',
        ('Use Times New Roman for Latin and digits, SimSun for Chinese. Set exactly these visible text strings, once per occurrence, upright, regular weight and close to their objects: ' + json.dumps(labels, ensure_ascii=False)) if labels else 'No visible lettering.',
        'Return a single PNG at the highest available native detail. Aim for at least %d by %d native pixels.' % tuple(target)
    ]
    return dict(pattern=key, kind=kind, prompt='\n'.join(pieces), palette=pal, required_px=target, mm=size,
                dpi=dpi, labels=labels, edges=edges, review=pattern['review'],
                precedents=[dict(id=k, **db['sources'][k]) for k in pattern['ids']])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec', type=Path)
    args = p.parse_args()
    try:
        result = build(json.loads(args.spec.read_text(encoding='utf-8-sig')))
    except (ValueError, KeyError, TypeError) as e:
        p.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))
