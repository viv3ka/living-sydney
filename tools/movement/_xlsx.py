"""A reader for .xlsx workbooks in the standard library alone, so that the count scripts need nothing installed.

`sheets(path)` gives the names of a workbook's sheets in order; `rows(path, sheet)` yields each row of one sheet as a list,
with None in an empty cell, strings as text, numbers as floats (or ints where whole), and booleans as bools. Dates stay the
numbers Excel keeps them as: `excel_date` turns one into a `datetime` (the 1900 system, which is what these files use).
"""
import re
import zipfile
from datetime import datetime, timedelta
from xml.etree.ElementTree import iterparse

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
PKG = '{http://schemas.openxmlformats.org/package/2006/relationships}'


def _col(ref):
    """'C12' -> 2"""
    n = 0
    for ch in re.match(r'[A-Z]+', ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _strings(z):
    if 'xl/sharedStrings.xml' not in z.namelist():
        return []
    out = []
    for ev, el in iterparse(z.open('xl/sharedStrings.xml')):
        if el.tag == NS + 'si':
            out.append(''.join(t.text or '' for t in el.iter(NS + 't')))
            el.clear()
    return out


def _targets(z):
    """sheet name -> its part in the zip"""
    rels = {}
    for ev, el in iterparse(z.open('xl/_rels/workbook.xml.rels')):
        if el.tag == PKG + 'Relationship':
            t = el.get('Target')
            rels[el.get('Id')] = t.lstrip('/') if t.startswith('/') else 'xl/' + t
    out = {}
    for ev, el in iterparse(z.open('xl/workbook.xml')):
        if el.tag == NS + 'sheet':
            out[el.get('name')] = rels[el.get(REL + 'id')]
    return out


def sheets(path):
    with zipfile.ZipFile(path) as z:
        return list(_targets(z))


def rows(path, sheet=None):
    with zipfile.ZipFile(path) as z:
        targets = _targets(z)
        part = targets[sheet] if sheet is not None else next(iter(targets.values()))
        strings = _strings(z)
        for ev, el in iterparse(z.open(part)):
            if el.tag != NS + 'row':
                continue
            row = []
            for c in el.iter(NS + 'c'):
                i = _col(c.get('r')) if c.get('r') else len(row)
                while len(row) < i:
                    row.append(None)
                t, v = c.get('t'), c.find(NS + 'v')
                if t == 'inlineStr':
                    val = ''.join(x.text or '' for x in c.iter(NS + 't'))
                elif v is None or v.text is None:
                    val = None
                elif t == 's':
                    val = strings[int(v.text)]
                elif t in ('str', 'e'):
                    val = v.text
                elif t == 'b':
                    val = v.text == '1'
                else:
                    f = float(v.text)
                    val = int(f) if f.is_integer() else f
                row.append(val)
            el.clear()
            yield row


def excel_date(x):
    """An Excel serial day (1900 system) as a naive datetime, to the second."""
    return datetime(1899, 12, 30) + timedelta(seconds=round(float(x) * 86400))
