import subprocess, os
subprocess.run(['web/node_modules/.bin/esbuild','web/app.js','--bundle','--minify','--outfile=web/out.js','--log-level=error'],check=True)
t=open('web/tpl2.html').read().replace('__JS__',open('web/out.js').read().replace('</script','<\\/script'))
os.makedirs('docs',exist_ok=True)
for f in ('viewer.html','docs/index.html'): open(f,'w').write(t)   # local copy, GitHub Pages site
print(len(t)//1024,'KB')
