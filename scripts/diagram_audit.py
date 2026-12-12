"""Check a real PowerPoint slide against the scene, independent PNG landmarks and rendered pixels."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import math

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from lxml.etree import tostring


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolution(pixels, size, dpi=600):
    if not isinstance(dpi, int) or isinstance(dpi, bool) or not 36 <= dpi <= 2400:
        raise ValueError('dpi must be an integer from 36 to 2400')
    if len(size) != 2 or not all(math.isfinite(x) and x > 0 for x in size):
        raise ValueError('positive physical size in mm required')
    required = [math.ceil(x*dpi/25.4-1e-8) for x in size]
    effective = [px*25.4/mm for px, mm in zip(pixels, size)]
    return dict(pixels=list(pixels), target_mm=list(size), target_dpi=dpi, required_px=required,
                dpi_xy=[round(x, 3) for x in effective], effective_dpi=round(min(effective), 3),
                passed=all(px >= need for px, need in zip(pixels, required)))


def raster_checks(objects, base, dpi):
    result = {}
    for o in objects:
        if o['kind'] == 'raster':
            with Image.open(base/o['path']) as im:
                result[o['id']] = resolution(im.size, o['box'][2:], dpi)
    return result


def check_page(page, size, dpi, output):
    """Render only slide 1. Verify page dimensions, vectors and placed PDF images."""
    physical = [x*25.4/72 for x in (page.rect.width, page.rect.height)]
    match = all(abs(a-b) <= .04 for a,b in zip(physical,size))
    placed = []
    for item in page.get_image_info():
        a,b,c,d,_,_ = item['transform']
        placed.append(resolution([item['width'], item['height']],
                                 [math.hypot(a,b)*25.4/72,math.hypot(c,d)*25.4/72],dpi))
    vectors = len(page.get_drawings())
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    pix.save(str(output))
    with Image.open(output) as im:
        report = resolution(im.size, size, dpi)
        report.update(metadata_dpi=list(im.info.get('dpi', ())), page_size_match=match,
                      vector_paths=vectors, placed_rasters=placed)
    report['passed'] = bool(match and vectors and report['passed'] and
                            all(x['passed'] for x in placed))
    return report


def walk_shapes(shapes, parent=None):
    for position, sh in enumerate(shapes):
        yield sh, parent, position
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk_shapes(sh.shapes, sh.name)


def signature(shape):
    # Group children are checked individually. Ignore generated PowerPoint index numbers.
    out = {}
    for key, query in [
        ('transform','./p:spPr/a:xfrm|./p:grpSpPr/a:xfrm'),
        ('geometry','./p:spPr/a:prstGeom|./p:spPr/a:custGeom'),
        ('line_and_arrows','./p:spPr/a:ln'),
        ('fill','./p:spPr/a:solidFill|./p:spPr/a:noFill'),
        ('text_and_style','./p:txBody')]:
        nodes = shape._element.xpath(query)
        out[key] = tuple(tostring(n, method='c14n', exclusive=True) for n in nodes)
    out['meaning'] = shape._element.xpath('.//p:cNvPr')[0].get('descr','')
    out['kind'] = shape.shape_type
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        out['image'] = shape.image.sha1
    return out


def points(obj):
    if obj['kind']=='connector':
        return np.array([obj['start'], obj['end']])
    if obj['kind']=='path':
        return np.array([p for c in obj['commands'] for p in zip(c[1::2],c[2::2])])
    x,y,w,h = obj['box']
    return np.array([[x,y],[x+w,y+h]])


def bounds(p):
    return np.r_[p.min(0), p.max(0)]


def region(a,b,area):
    x,y,u,v = np.rint(area).astype(int).tolist()
    x,y,u,v = max(0,x-6),max(0,y-6),min(a.width,u+6),min(a.height,v+6)
    if x>=u or y>=v:
        raise ValueError('Empty reference region')
    left,right = [np.asarray(im.crop((x,y,u,v)),dtype=float) for im in (a,b)]
    # Compare on ink as well as white space. Neighbouring objects can share a crop.
    def ink(im):
        return (255-im.min(axis=2))/255
    def center(w):
        return np.array([np.dot(np.arange(len(t)),t)/w.sum() for t in (w.sum(0),w.sum(1))])
    m,n = ink(left),ink(right)
    shift = None if min(m.sum(),n.sum())<1 else round(float(np.linalg.norm(center(m)-center(n))),2)
    mask = np.maximum(m,n)>.12
    error = round(float(np.abs(left-right)[mask].mean()/255),4) if mask.any() else None
    review = shift is None or shift>max(3,.09*min(u-x,v-y)) or error is None or error>.26
    return dict(roi_px=[x,y,u,v],centroid_shift_px=shift,ink_rgb_mae=error,review=review)


def landmark(obj, ref, scale, pixels):
    p = points(obj)*scale
    issues = []
    if 'edge_px' in ref:
        if obj['kind'] not in ('connector','path'):
            raise ValueError('edge_px requires a connection')
        ends = np.asarray(ref['edge_px'],dtype=float)
        if ends.shape!=(2,2) or not np.all(np.isfinite(ends)) or (ends<0).any() or (ends>pixels).any():
            raise ValueError('Invalid source endpoints')
        area = bounds(ends)
        if np.max(abs(ends-p[[0,-1]])) > max(3,.005*min(pixels)):
            issues.append('source_endpoints')
        for key in ('arrow_end','arrow_start','from','to'):
            if ref.get(key,False)!=obj.get(key,False):
                issues.append('source_'+key)
    elif 'box_px' in ref:
        area = np.asarray(ref['box_px'],dtype=float)
        if (area.shape!=(4,) or not np.isfinite(area).all() or (area[:2]<0).any()
                or (area[2:]>pixels).any() or (area[:2]>=area[2:]).any()):
            raise ValueError('box_px must be [left,top,right,bottom] inside the PNG')
        if obj['kind']=='text':
            if ref.get('text')!=obj['text']:
                issues.append('source_text')
            if np.max(abs((bounds(p)-area).reshape(2,2).mean(0)))>max(5,.02*min(pixels)):
                issues.append('source_text_position')
        elif np.max(abs(bounds(p)-area))>max(4,.006*min(pixels)):
            issues.append('source_bounds')
    else:
        raise ValueError('Expected box_px or edge_px')
    return area, issues


def compare(scene, source, expected, pptx, rendered=None, landmarks=None):
    from schematic_to_pptx import walk
    refs = {}
    if landmarks:
        ref = json.loads(Path(landmarks).read_text(encoding='utf8'))
        if ref['source_sha256']!=digest(source) or not ref['objects']:
            raise ValueError('Landmarks need matching source hash and independent objects')
        refs = ref['objects']
    actual = Presentation(pptx)
    found = list(walk_shapes(actual.slides[0].shapes))
    shapes = {sh.name:(sh,parent,pos) for sh,parent,pos in found}
    ids = Counter(sh.name for sh,_,_ in found)
    wanted = {o['id']:o for o in walk(scene['objects'])}
    if set(refs)-set(wanted) or any(wanted[k]['kind']=='group' for k in refs):
        raise ValueError('Landmarks must identify scene leaves')
    failures = ['duplicate:'+k for k,n in ids.items() if n>1]
    failures += ['extra:'+k for k in shapes if k not in wanted]
    if actual.slide_width!=expected.slide_width or actual.slide_height!=expected.slide_height:
        failures.append('canvas_size')
    if len(actual.slides)<2 or not any(sh.shape_type==MSO_SHAPE_TYPE.PICTURE and
            hashlib.sha256(sh.image.blob).hexdigest()==digest(source) for sh in actual.slides[1].shapes):
        failures.append('reference_slide')
    with Image.open(source) as im:
        a=im.convert('RGB')
    b=None
    if rendered:
        with Image.open(rendered) as im:
            if abs(im.width/im.height/(a.width/a.height)-1)>.01:
                raise ValueError('Rendered aspect ratio mismatch')
            b=im.convert('RGB').resize(a.size,Image.Resampling.LANCZOS)
    scale=np.array(a.size)/[scene['width_mm'],scene['height_mm']]
    rows=[]
    for ex,par,pos in walk_shapes(expected.slides[0].shapes):
        key=ex.name
        o=wanted[key]
        errors=[]
        if key not in shapes:
            errors.append('missing')
        else:
            shape,parent,order=shapes[key]
            lhs,rhs=signature(ex),signature(shape)
            errors.extend(field for field in lhs if lhs[field]!=rhs.get(field))
            if (parent,order)!=(par,pos):
                errors.append('parent_or_layer')
        row=dict(id=key,kind=o['kind'],errors=errors,source_landmark=key in refs)
        if o['kind']!='group':
            if key in refs:
                area,issues=landmark(o,refs[key],scale,a.size)
                errors.extend(issues)
            else:
                area=bounds(points(o)*scale)
            if b is not None:
                row['pixels']=region(a,b,area)
        if errors:
            failures.append(key)
        rows.append(row)
    review=[r['id'] for r in rows if r.get('pixels',{}).get('review')]
    return dict(source_sha256=digest(source),pptx_sha256=digest(pptx),
        render_sha256=digest(rendered) if rendered else None,
        landmark_sha256=digest(landmarks) if landmarks else None,
        structural_and_landmark_pass=not failures, failures=failures,
        landmarks=len(refs), pixel_regions=sum('pixels' in r for r in rows), flagged_regions=review,
        status='failed' if failures else 'unrendered' if b is None else 'visual_review_required',
        objects=rows,limitations='Shared regions can include neighbors. Only supplied landmarks check independent object identity. Inspect semantics, text and appearance.')


if __name__=='__main__':
    from schematic_to_pptx import validate_scene, make_presentation
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scene',type=Path,nargs='?')
    ap.add_argument('pptx',type=Path,nargs='?')
    ap.add_argument('--native',type=Path)
    ap.add_argument('--mm',nargs=2,type=float)
    ap.add_argument('--dpi',type=int,default=600)
    ap.add_argument('--rendered',type=Path)
    ap.add_argument('--landmarks',type=Path)
    args=ap.parse_args()
    if args.native:
        if not args.mm:
            ap.error('--native requires --mm WIDTH HEIGHT')
        with Image.open(args.native) as im:
            if im.format != 'PNG':
                ap.error('Native file must be a PNG')
            result=resolution(im.size,args.mm,args.dpi)
        print(json.dumps(result,indent=2))
        raise SystemExit(0 if result['passed'] else 1)
    if not args.scene or not args.pptx:
        ap.error('Specify SCENE PPTX or --native PNG --mm WIDTH HEIGHT')
    scene=json.loads(args.scene.read_text(encoding='utf8'))
    source=validate_scene(scene,args.scene.parent)
    expected=make_presentation(scene,source,args.scene.parent)
    report=compare(scene,source,expected,args.pptx,args.rendered,args.landmarks)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(0 if report['structural_and_landmark_pass'] else 1)
