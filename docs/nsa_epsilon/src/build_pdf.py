import re, html, pathlib, markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

from matplotlib import get_data_path
font_dir=pathlib.Path(get_data_path())/'fonts'/'ttf'
pdfmetrics.registerFont(TTFont('D',str(font_dir/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DB',str(font_dir/'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='D',boldItalic='DB')

base=pathlib.Path(__file__).resolve().parents[1]
src=(base/'README.md').read_text()
store=[]
def esc(s): return html.escape(s)

def parse_group(s,i):
 if i>=len(s): return '',i
 if s[i]=='{':
  depth=1; j=i+1
  while j<len(s) and depth:
   if s[j]=='{': depth+=1
   elif s[j]=='}': depth-=1
   j+=1
  return s[i+1:j-1],j
 if s[i]=='\\':
  m=re.match(r'\\[A-Za-z]+|\\.',s[i:])
  return m.group(0),i+len(m.group(0))
 return s[i],i+1

cmd={'mu':'μ','varepsilon':'ε','epsilon':'ε','Delta':'Δ','tau':'τ','nu':'ν','leq':'≤','le':'≤','geq':'≥','in':'∈','leftarrow':'←','neg':'¬','approx':'≈','min':'min','max':'max','qquad':'    ',';':' ',' ':' ',',':' ', 'left':'','right':'','Big':'','big':''}
def conv(s):
 out=''; i=0
 while i<len(s):
  c=s[i]
  if c=='\\':
   m=re.match(r'\\([A-Za-z]+|.)',s[i:])
   name=m.group(1); i+=len(m.group(0))
   if name in ('tfrac','frac'):
    a,i=parse_group(s,i); b,i=parse_group(s,i)
    out+=conv(a)+'/'+conv(b)
   elif name in cmd: out+=cmd[name]
   else: raise ValueError(name)
  elif c in '_^':
   g,i=parse_group(s,i+1)
   tag='sub' if c=='_' else 'super'
   out+=f'<{tag}>{conv(g)}</{tag}>'
  elif c in '{}': i+=1
  else:
   out+=esc(c); i+=1
 return out

def keep(m,display=False):
 store.append((m.group(1),display))
 return f'MATHX{len(store)-1}X'

lines=src.split('\n')
body='\n'.join(lines[5:]).split('\n## 12. Yeniden üretim')[0]
body=re.sub(r'(?m)^> \*\*Durum:.*\n(?:>.*\n)*', '', body)
body=re.sub(r'(?m)^!\[[^\]]*\]\([^)]+\)[ \t]*\n?', '', body)
body=re.sub(r'\$\$(.+?)\$\$',lambda m:'\n\n'+keep(m,True)+'\n\n',body,flags=re.S)
body=re.sub(r'\$(.+?)\$',keep,body)
doc=BeautifulSoup(markdown.markdown(body,extensions=['tables','sane_lists']),'html.parser')

def inline(n):
 if isinstance(n,NavigableString): return esc(str(n))
 inner=''.join(inline(c) for c in n.children)
 if n.name in ('strong','b'): return '<b>'+inner+'</b>'
 if n.name in ('em','i'): return inner
 if n.name=='code': return '<font color="#334155">'+inner+'</font>'
 if n.name=='br': return '<br/>'
 if n.name=='p': return inner
 if n.name in ('ul','ol'): return ''
 return inner

def restore(s):
 return re.sub(r'MATHX(\d+)X',lambda m:conv(store[int(m.group(1))][0]),s)

navy=colors.HexColor('#0b1a33')
body_style=ParagraphStyle('body',fontName='D',fontSize=9,leading=13.5,textColor=colors.HexColor('#1e293b'),spaceAfter=6)
h1=ParagraphStyle('h1',parent=body_style,fontName='DB',fontSize=21,leading=27,textColor=navy,spaceAfter=8)
h2=ParagraphStyle('h2',parent=body_style,fontName='DB',fontSize=12.5,leading=17,textColor=navy,spaceBefore=11,spaceAfter=6,keepWithNext=True)
sub=ParagraphStyle('sub',parent=body_style,fontSize=10.5,leading=15)
meta=ParagraphStyle('meta',parent=body_style,fontSize=8.5,textColor=colors.HexColor('#64748b'))
math=ParagraphStyle('math',parent=body_style,fontSize=9.5,leading=17,alignment=1,spaceBefore=3,spaceAfter=7)
cell=ParagraphStyle('cell',parent=body_style,fontSize=7.5,leading=10.5,spaceAfter=0)
head=ParagraphStyle('head',parent=cell,fontName='DB',textColor=colors.white)
bullet=ParagraphStyle('bullet',parent=body_style,leftIndent=12,bulletIndent=0,spaceAfter=4)
quote=ParagraphStyle('quote',parent=body_style,leftIndent=10,textColor=navy,backColor=colors.HexColor('#f5f0e6'),borderPadding=5,spaceBefore=4,spaceAfter=10)

def P(n,style=body_style,**kw):
 return Paragraph(restore(inline(n)),style,**kw)

W=A4[0]-36*mm
story=[Paragraph('X-NACHLASS · AKRM · KAVRAMSAL ÖNERİ v0.2',meta),Paragraph(esc(lines[0][2:]),h1),
 Paragraph(esc(lines[2].strip('*')),sub),Paragraph(esc(lines[4].replace('*','')),meta),
 HRFlowable(width='100%',thickness=1.5,color=colors.HexColor('#b8892e'),spaceAfter=3)]

def add(container):
 for n in container.children:
  if not isinstance(n,Tag): continue
  if n.name=='h2': story.append(P(n,h2))
  elif n.name=='p':
   t=n.get_text().strip()
   m=re.fullmatch(r'MATHX(\d+)X',t)
   if m and store[int(m.group(1))][1]:
    formula=conv(store[int(m.group(1))][0])
    parts=formula.split(',    ')
    for part in parts: story.append(Paragraph(part,math))
   else: story.append(P(n))
  elif n.name in ('ul','ol'):
   for k,li in enumerate(n.find_all('li',recursive=False),1):
    story.append(P(li,bullet,bulletText=f'{k}.' if n.name=='ol' else '•'))
  elif n.name=='hr': continue
  elif n.name=='blockquote':
   for q in n.find_all('p'): story.append(P(q,quote))
  elif n.name=='table':
   rows=n.find_all('tr')
   data=[[P(c,head if i==0 else cell) for c in row.find_all(['th','td'])] for i,row in enumerate(rows)]
   cols=len(data[0])
   if rows[0].get_text('|',strip=True).startswith('#|'):
    widths=[.045,.355,.16,.105,.085,.25]
   elif cols==6: widths=[.25,.11,.16,.16,.16,.16]
   else: widths=[1/cols]*cols
   t=Table(data,colWidths=[W*x for x in widths],repeatRows=1,hAlign='LEFT')
   t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f5f9')]),
    ('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#cbd5e1')),
    ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
   story.extend([Spacer(1,3),t,Spacer(1,8)])
  else: raise ValueError(n.name)
add(doc)
def footer(c,d):
 c.saveState(); c.setFont('D',7); c.setFillColor(colors.HexColor('#64748b'))
 c.drawString(18*mm,12*mm,'NSA-ε · Mühürlenemez İddia · v0.2')
 c.drawRightString(A4[0]-18*mm,12*mm,str(d.page)); c.restoreState()
out=base/'NSA_epsilon_tanim_notu_v02.pdf'
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=17*mm,bottomMargin=20*mm,
 title='NSA-ε · Mühürlenemez İddia v0.2',author='Av. Enes Akın').build(story,onFirstPage=footer,onLaterPages=footer)
print(out)
