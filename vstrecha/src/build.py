"""Собирает ../index.html со встроенными шрифтами: python3 build.py"""
import base64,re
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
o=f'@font-face{{font-family:Tenge;font-weight:200 800;src:url(data:font/woff2;base64,{b64("tenge.woff2")}) format("woff2");unicode-range:U+20B8}}\n'
for fam,name,css,tag,w in(('montserrat-alternates','MA','600.css','600','600'),('onest','Onest','index.css','wght','200 900')):
    for b in re.findall(r'@font-face\s*{.*?}',open(f'f/{fam}/{css}').read(),re.S):
        m=re.search(rf'files/({fam}-(latin|cyrillic|cyrillic-ext)-{tag}-normal\.woff2)',b)
        if m: o+=f'@font-face{{font-family:{name};font-weight:{w};src:url(data:font/woff2;base64,{b64(f"f/{fam}/files/{m[1]}")}) format("woff2");unicode-range:{re.search(r"unicode-range:([^;}]+)",b)[1].strip()}}}\n'
h=open('page.html').read()
h=h.replace('@@FONTS@@',o).replace('@@MARK@@',open('mark.txt').read()).replace('@@IMGS@@','['+','.join('"data:image/webp;base64,'+b64(f'props/{n}.webp')+'"' for n in 'mic pot popcorn dice mat disco buzzer frame guitar burger pizza donut coffee nigiri percent tag'.split())+']');open('../index.html','w').write(h);print(len(h)//1024,'KB')
