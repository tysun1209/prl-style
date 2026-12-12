"""Describe image layout against the curated cohort. No aesthetic pass/fail or image edits."""
from pathlib import Path
import argparse
import json

import numpy as np
from PIL import Image


def measure(path):
    with Image.open(path) as a:
        if 'A' in a.getbands() or 'transparency' in a.info:
            a = a.convert('RGBA')
            bg = Image.new('RGB', a.size, 'white')
            bg.paste(a, mask=a.getchannel('A'))
            a = bg
        pix = np.asarray(a.convert('RGB'))
        minimum = pix.min(2)
        height, width = minimum.shape
        weight = 255 - minimum
        weight[weight <= 10] = 0
        u, v = weight.sum(0), weight.sum(1)
        if not u.sum():
            raise ValueError('No visible marks under this white-background model')

        def span(w):
            c = w.cumsum() / w.sum()
            left, right = np.searchsorted(c, [.005, .995])
            return (right - left + 1) / len(w)

        return dict(white=(minimum >= 245).mean(),
                    cx=((np.arange(width) + .5) @ u) / (width * u.sum()),
                    cy=((np.arange(height) + .5) @ v) / (height * v.sum()),
                    chroma=(pix.max(2) - minimum >= 45).mean(),
                    span_x=span(u), span_y=span(v))


def compare(path, kind):
    db = Path(__file__).resolve().parents[1] / 'references' / 'diagram-patterns.json'
    ref = json.loads(db.read_text(encoding='utf8'))['metrics'][kind]
    p = {k: round(100 * float(v), 1) for k, v in measure(path).items()}
    outside = [k for k, v in p.items() if v < ref['summary'][k][0] or v > ref['summary'][k][2]]
    return dict(percent=p, comparison_group=kind, reference_quartiles_pct=ref, outside_iqr=outside,
                note='Review at final size. Content, cropping and labels affect these measurements. Differences are not errors.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('image', type=Path)
    ap.add_argument('--kind', choices=['science', 'flow', 'both', 'all'], required=True)
    args = ap.parse_args()
    print(json.dumps(compare(args.image, args.kind), indent=2))
