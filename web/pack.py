import subprocess, os, json, zipfile
# Bambu Studio settings for the print files that the page makes, from the projects of make_project.py. 1: one filament, 2: two filaments
cfg=lambda f: json.loads(zipfile.ZipFile(f).read('Metadata/project_settings.config'))
json.dump({1:cfg('print/test-print/latch-test.3mf'),2:cfg('print/style-A/dual-pi4-case-125mm-full-bay.3mf')},open('web/print.json','w'),separators=(',',':'))
subprocess.run(['web/node_modules/.bin/esbuild','web/app.js','--bundle','--minify','--outfile=web/out.js','--log-level=error'],check=True)
t,js=open('web/tpl2.html').read(),open('web/out.js').read().replace('</script','<\\/script')
os.makedirs('docs',exist_ok=True)
for f,base in (('viewer.html','docs/shapes/'),('docs/index.html','shapes/')): open(f,'w').write(t.replace('__BASE__',base).replace('__JS__',js))   # local copy, GitHub Pages site. base: where the shapes are, seen from the page
print((len(t)+len(js))//1024,'KB')
