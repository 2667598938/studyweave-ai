from pathlib import Path
import fitz
from docx import Document
from PIL import Image, ImageDraw
p=Path(__file__).resolve().parents[1]/'fixtures'
p.mkdir(exist_ok=True)
d=fitz.open();page=d.new_page();page.insert_text((72,90),'Binary tree traversal',fontsize=18);page.insert_text((72,130),'Inorder: left, root, right.');d.save(p/'native.pdf');d.close()
im=Image.new('RGB',(640,300),'white');dr=ImageDraw.Draw(im);dr.text((40,80),'Inorder: left, root, right.',fill='black');im.save(p/'scan.png')
d=fitz.open();page=d.new_page();page.insert_image(fitz.Rect(30,40,550,280),filename=str(p/'scan.png'));d.save(p/'scanned.pdf');d.close()
d=Document();d.add_heading('二叉树遍历',0);d.add_heading('中序遍历',1);d.add_paragraph('左子树、根、右子树。');t=d.add_table(rows=2,cols=2);t.cell(0,0).text='类型';t.cell(0,1).text='顺序';t.cell(1,0).text='中序';t.cell(1,1).text='LNR';d.add_paragraph('遍历完成。');d.save(p/'lesson.docx')
(p/'lesson.md').write_text('# 数学与算法\n\n公式：$|x|$。\n\n```python\ndef walk(node):\n    return node\n```\n',encoding='utf8')
(p/'lesson.html').write_text('<html><body><h1>树</h1><script>secret()</script><p>中序遍历</p><table><tr><th>类型</th><th>顺序</th></tr><tr><td>中序</td><td>LNR</td></tr></table><pre>if x:\n    pass</pre><img src="https://invalid.example/img.png"></body></html>',encoding='utf8')
