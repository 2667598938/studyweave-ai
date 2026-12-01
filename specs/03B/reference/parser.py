"""Local fixture reference only. Not a hardened upload parser. No OCR/network/LLM/execution."""
import hashlib, json, re, zipfile
from pathlib import Path
import fitz
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from PIL import Image

def sha(b): return hashlib.sha256(b).hexdigest()
def grid(rows):
    if not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows): raise ValueError('IRREGULAR_TABLE')
    return {'rows':len(rows),'cols':len(rows[0]),'cells':[{'row':i,'col':j,'rowspan':1,'colspan':1,'text':v} for i,r in enumerate(rows) for j,v in enumerate(r)]}
def validate_grid(g):
    if not (1<=g['rows']<=1000 and 1<=g['cols']<=1000 and g['rows']*g['cols']<=100000): raise ValueError('TABLE_LIMIT')
    seen=set()
    for c in g['cells']:
        if min(c['row'],c['col'])<0 or min(c['rowspan'],c['colspan'])<1 or c['row']+c['rowspan']>g['rows'] or c['col']+c['colspan']>g['cols']: raise ValueError('CELL_BOUNDS')
        for i in range(c['row'],c['row']+c['rowspan']):
            for j in range(c['col'],c['col']+c['colspan']):
                if (i,j) in seen: raise ValueError('CELL_OVERLAP')
                seen.add((i,j))
    if len(seen)!=g['rows']*g['cols']: raise ValueError('CELL_GAP')
    return True

def parse(path):
    path=Path(path); data=path.read_bytes(); digest=sha(data); blocks=[]; warnings=[]
    if len(data)>20_000_000: raise ValueError('SIZE_LIMIT')
    ext=path.suffix.lower()
    def add(kind,loc,payload,review='UNREVIEWED'):
        rec={'ordinal':len(blocks),'kind':kind,'locator':loc,'payload':payload,'review':review}
        rec['hash']=sha(json.dumps(rec,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode());blocks.append(rec)
    if ext=='.pdf':
        if not data.startswith(b'%PDF-'): raise ValueError('MIME_MISMATCH')
        with fitz.open(stream=data,filetype='pdf') as d:
            if d.needs_pass: raise ValueError('ENCRYPTED')
            if len(d)>100: raise ValueError('PAGE_LIMIT')
            for i,page in enumerate(d):
                txt=page.get_text('blocks',sort=True); count=0
                for x0,y0,x1,y1,t,*rest in txt:
                    if rest[-1]!=0 or not t.strip(): continue
                    add('text',{'type':'pdf','page':i,'bbox':[x0,y0,x1,y1],'width':page.cropbox.width,'height':page.cropbox.height,'rotation':page.rotation},{'text':t});count+=1
                if not count:
                    if page.get_images(): add('image',{'type':'pdf','page':i,'bbox':[0,0,page.cropbox.width,page.cropbox.height],'width':page.cropbox.width,'height':page.cropbox.height,'rotation':page.rotation},{'status':'NEEDS_OCR'},'NEEDS_REVIEW')
                    else: warnings.append(f'EMPTY_PAGE:{i}')
                if page.rotation: warnings.append(f'ROTATED_PAGE_REVIEW:{i}')
        warnings.append('PDF_LAYOUT_NOT_VERIFIED')
    elif ext=='.docx':
        if not data.startswith(b'PK'): raise ValueError('MIME_MISMATCH')
        with zipfile.ZipFile(path) as z:
            members=z.infolist()
            if len(members)>1000 or sum(m.file_size for m in members)>50_000_000: raise ValueError('ZIP_LIMIT')
            if any(m.filename.startswith(('/', '\\')) or '..' in m.filename.replace('\\','/').split('/') or m.flag_bits&1 for m in members): raise ValueError('UNSAFE_ZIP')
            if any('vbaproject' in m.filename.lower() for m in members): raise ValueError('MACRO')
            xml=z.read('word/document.xml')
            if b'<!DOCTYPE' in xml or b'<!ENTITY' in xml: raise ValueError('XML_DTD')
            if b'<m:oMath' in xml: warnings.append('OMML_NEEDS_REVIEW')
            if b'<w:drawing' in xml: warnings.append('DRAWING_NEEDS_REVIEW')
        d=Document(path)
        for i,node in enumerate(d.element.body):
            loc={'type':'docx','part':'word/document.xml','body_index':i}
            if node.tag.endswith('}p'):
                para=Paragraph(node,d); t=para.text
                if t: add('heading' if para.style.name.startswith('Heading') else 'text',loc,{'text':t})
            elif node.tag.endswith('}tbl'):
                table=Table(node,d)
                if node.xpath('.//w:gridSpan') or node.xpath('.//w:vMerge'):
                    warnings.append('MERGED_TABLE_NEEDS_REVIEW');continue
                add('table',loc,grid([[c.text for c in r.cells] for r in table.rows]))
            elif not node.tag.endswith('}sectPr'): warnings.append('UNSUPPORTED_DOCX_NODE')
    elif ext=='.md':
        text=data.decode('utf-8'); tokens=MarkdownIt('commonmark').parse(text)
        for i,t in enumerate(tokens):
            if t.type in ('fence','code_block'): add('code',{'type':'markdown','start_line':t.map[0],'end_line':t.map[1]},{'text':t.content,'language':t.info.strip().split()[0] if t.info.strip() else 'unknown'})
            elif t.type=='inline' and t.map: add('heading' if i and tokens[i-1].type=='heading_open' else 'text',{'type':'markdown','start_line':t.map[0],'end_line':t.map[1]},{'text':t.content})
            elif t.type=='html_block': warnings.append('RAW_HTML_SKIPPED')
    elif ext=='.html':
        soup=BeautifulSoup(data.decode('utf-8'),'html.parser')
        for el in soup(['script','style','iframe','form','object','embed']): el.decompose()
        for i,el in enumerate(soup.find_all(['h1','h2','h3','h4','h5','h6','p','pre','table','img'])):
            if el.find_parent(['table','pre','p']): continue
            loc={'type':'html','element_index':i,'tag':el.name}
            if el.name=='table':
                if any(c.get('rowspan','1')!='1' or c.get('colspan','1')!='1' for c in el.find_all(['td','th'])): warnings.append('MERGED_TABLE_NEEDS_REVIEW');continue
                add('table',loc,grid([[c.get_text() for c in r.find_all(['td','th'],recursive=False)] for r in el.find_all('tr')]))
            elif el.name=='img': add('image',loc,{'status':'UNFETCHED_IMAGE'},'NEEDS_REVIEW')
            else: add('code' if el.name=='pre' else 'heading' if re.fullmatch('h[1-6]',el.name) else 'text',loc,{'text':el.get_text(),**({'language':'unknown'} if el.name=='pre' else {})})
    elif ext in ('.png','.jpg','.jpeg'):
        with Image.open(path) as im:
            if im.width*im.height>20_000_000: raise ValueError('PIXEL_LIMIT')
            if im.format not in ('PNG','JPEG'): raise ValueError('MIME_MISMATCH')
            im.verify()
        with Image.open(path) as im: add('image',{'type':'image','width':im.width,'height':im.height,'orientation':int(im.getexif().get(274,1))},{'status':'NEEDS_OCR'},'NEEDS_REVIEW')
    else: raise ValueError('UNSUPPORTED_FORMAT')
    for b in blocks:
        if b['kind']=='table': validate_grid(b['payload'])
    return {'schema_version':'03B-reference-1','source_sha256':digest,'format':ext[1:],'blocks':blocks,'warnings':warnings,'state':'NEEDS_REVIEW'}

def candidate(block,begin,end):
    t=block['payload'].get('text','')
    if not 0<=begin<end<=len(t): raise ValueError('SPAN_OUT_OF_RANGE')
    return {'block_hash':block['hash'],'begin':begin,'end':end,'evidence':t[begin:end]}

def can_handoff(expected,success,critical,epoch,current,reviewed):
    return expected>0 and expected==success and critical==0 and epoch==current and reviewed
