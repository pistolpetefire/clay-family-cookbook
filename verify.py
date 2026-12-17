import json, fitz, re, subprocess, collections
meta = json.load(open('build_meta.json'))
doc = fitz.open('Clay-Family-Cookbook.pdf')
print('pages', doc.page_count, 'meta total', meta['total'])
# page text
txt = [doc[i].get_text() for i in range(doc.page_count)]
def norm(s): return re.sub(r'\s+', ' ', s).strip()
# recipe pages: each recipe title present on expected page, and each recipe page contains exactly one recipe
expected = {}
for ch, lst in meta['chapters'].items():
    for title, slug, page in lst: expected[slug] = (title, page)
pages_used = collections.Counter(p for t,p in expected.values())
print('recipes', len(expected), 'dup pages', sum(1 for v in pages_used.values() if v>1))
bad_title = [t for t,p in expected.values() if norm(t)[:25] not in norm(txt[p-1])]
print('title not on page', len(bad_title), bad_title[:5])
# overflow: recipe page followed by a page that is neither recipe nor divider
starts = set(p for t,p in expected.values()) | set(meta['chap_pages'].values()) | set(meta.get('ref_pages', {}).values())
toc_pages = list(range(meta['toc_page'], min(meta['chap_pages'].values())))
print('toc pages', toc_pages)
orphan = [i for i in range(min(meta['chap_pages'].values()), doc.page_count+1) if i not in starts]
print('orphan/overflow pages', orphan)
# TOC links (named destinations)
exp_by_dest = {slug: p for slug,(t,p) in expected.items()}
for i,ch in enumerate(meta['chapters'],1): exp_by_dest[f'ch{i}'] = meta['chap_pages'][ch]
exp_by_dest.update(meta.get('ref_pages', {}))
dests = {}; bad = []
for pno in toc_pages:
    for l in doc[pno-1].get_links():
        d = l.get('nameddest')
        if d: 
            dests[d] = l['page']+1
            if l['page']+1 != exp_by_dest.get(d): bad.append((d, l['page']+1, exp_by_dest.get(d)))
print('toc distinct link targets', len(dests), 'expected', len(exp_by_dest), 'missing', len(set(exp_by_dest)-set(dests)), 'wrong page', len(bad), bad[:5])
# printed TOC numbers: for each recipe, find its title line in TOC text and the number after
toctext = norm(' '.join(txt[p-1] for p in toc_pages))
nb = 0
for p in sorted(starts):
    if any(l.get('nameddest')=='contents' and l['page']+1==meta['toc_page'] for l in doc[p-1].get_links()): nb += 1
print('recipe/divider pages with working Back-to-Contents link', nb, 'of', len(starts))
# TOC printed page numbers check via words
mism = 0; checked = 0
for pno in toc_pages:
    page = doc[pno-1]
    words = page.get_text('words')
    for l in page.get_links():
        d = l.get('nameddest')
        if not d: continue
        r = fitz.Rect(l['from'])
        if r.width < 25: continue
        nums = [w[4] for w in words if fitz.Rect(w[:4]).intersects(r) and re.fullmatch(r'\d+', w[4]) and w[0] > r.x1 - 30]
        if nums:
            checked += 1
            if int(nums[-1]) != exp_by_dest[d]: mism += 1
print('printed TOC page numbers checked', checked, 'mismatches', mism)
toc = doc.get_toc()
lv = collections.Counter(t[0] for t in toc)
print('outline entries', len(toc), dict(lv), toc[:3], toc[-1])
bad_ol = [t for t in toc if t[0]==2 and norm(t[1])[:20] not in norm(txt[t[2]-1])]
print('outline bad', len(bad_ol))
# fonts embedded / tofu check
fonts = set()
for i in range(doc.page_count):
    for f in doc[i].get_fonts(): fonts.add(f[3])
print('fonts', sorted(fonts))
allt = ''.join(txt)
odd = collections.Counter(c for c in allt if ord(c) > 0x2000 and c not in '\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u21a9\u2192')
print('unusual chars', odd.most_common(20))
print('replacement chars', allt.count('\ufffd'))
# metric amounts without a US amount next to them (Kev: "we no speaks grams")
import us_units
nous = us_units.scan()
print('lines with grams/ml but no US amount', len(nous), [(t, l[:60]) for _, t, _, l, _ in nous[:5]])
# same check on what readers see: site data in index.html + every text block on the PDF recipe pages
seen = us_units.rendered()
print('rendered (site + PDF) grams/ml with no US amount', len(seen))
for where, text in seen[:20]: print('  ', where, '|', text[:90])
if nous or seen:
    print('FAIL: metric amounts without US units. Run python3 us_units.py --fix, rebuild, re-run verify.py')
    raise SystemExit(1)
