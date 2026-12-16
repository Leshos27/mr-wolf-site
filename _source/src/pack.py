"""Pack the built site into release/mrwolfservice-site.zip for upload through the hosting file manager.
Run from the repository root after build.py:  python3 _source/src/pack.py"""
import glob, os, zipfile

OUT = 'release/mrwolfservice-site.zip'
os.makedirs('release', exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('*.html')) + ['form.php', '.htaccess', 'robots.txt', 'sitemap.xml']:
        z.write(f, f)
    z.write('form-config.example.php', 'form-config.php')
    for root, _, names in os.walk('assets'):
        for n in sorted(names):
            p = os.path.join(root, n)
            z.write(p, p)
print('packed', OUT, os.path.getsize(OUT) // 1024, 'KB')
