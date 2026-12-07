import zipfile, re, io
from xml.etree import ElementTree as ET
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', 'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def col(ref):
    n = 0
    for ch in re.match(r'[A-Z]+', ref).group(0): n = n * 26 + ord(ch) - 64
    return n - 1
def sheets(src):
    z = zipfile.ZipFile(src if not isinstance(src, bytes) else io.BytesIO(src))
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    out = {}
    for s in wb.find('m:sheets', NS):
        tgt = rels[s.get('{%s}id' % NS['r'])]
        path = 'xl/' + tgt.lstrip('/').replace('xl/', '') if not tgt.startswith('/xl/') else tgt[1:]
        out[s.get('name')] = (z, path, ss)
    return out
def rows(sheet):
    z, path, ss = sheet
    for _, el in ET.iterparse(io.BytesIO(z.read(path))):
        if el.tag != '{%s}row' % NS['m']: continue
        r = {}
        for c in el.findall('m:c', NS):
            t = c.get('t'); v = c.find('m:v', NS)
            if t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter('{%s}t' % NS['m']))
            elif v is None: continue
            elif t == 's': val = ss[int(v.text)]
            elif t in ('str', 'b', 'e'): val = v.text
            else:
                try: val = float(v.text)
                except ValueError: val = v.text
            r[col(c.get('r'))] = val
        el.clear()
        if r:
            n = max(r) + 1
            yield [r.get(i) for i in range(n)]
