# Собирает ../index.html и ../og.html-превью из исходников
import base64
r=lambda p:open(p,encoding='utf-8').read()
f=base64.b64encode(open('manrope.woff2','rb').read()).decode()
open('../index.html','w',encoding='utf-8').write(r('page.html').replace('@@FONT@@',f).replace('@@SCENE@@',r('scene.svg').strip()))
open('og-ready.html','w',encoding='utf-8').write(r('og.html').replace('@@SCENE@@',r('scene.svg')))

# 3D-картинки встраиваются в страницу, чтобы не зависеть от отдельных загрузок
import re, base64, pathlib
out = pathlib.Path('../index.html')
out.write_text(re.sub(r'src="(img/[\w-]+\.webp)"', lambda m: 'src="data:image/webp;base64,' + base64.b64encode(pathlib.Path(m[1]).read_bytes()).decode() + '"', out.read_text()))
