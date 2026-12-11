"""Prépare le site pour l'hébergement OVH (Apache) à partir de dist/ :
ovh/www/  = contenu à déposer dans le dossier www par FileZilla.
Lancer après build.py :  python3 build.py && python3 make_ovh.py"""
import shutil, zipfile
from pathlib import Path

ROOT = Path(__file__).parent
DIST, OUT = ROOT / "dist", ROOT / "ovh"
WWW = OUT / "www"

HTACCESS = r"""# ComptaPro – configuration Apache (hébergement OVH)
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html

<FilesMatch "\.(php|phtml|phar|bat|sh|sql|bak|toml)$">
  Require all denied
</FilesMatch>
# Seul script autorisé : réception des formulaires du site
<Files "envoi.php">
  Require all granted
</Files>
<FilesMatch "^(_redirects|_headers|LISEZ-MOI\.txt|htaccess\.txt)$">
  Require all denied
</FilesMatch>
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set X-Frame-Options "DENY"
  Header always set Strict-Transport-Security "max-age=31536000"
</IfModule>

RewriteEngine On
RewriteCond %{SERVER_PORT} ^80$
RewriteRule ^(.*)$ https://comptapro.be/$1 [R=301,L]
RewriteCond %{HTTP_HOST} ^www\.comptapro\.be(:[0-9]+)?$ [NC]
RewriteRule ^(.*)$ https://comptapro.be/$1 [R=301,L]

# Anciennes adresses (WordPress / Netlify) -> nouvelles pages
RewriteRule ^domiciliation-services(/.*)?$ /domiciliation [R=301,L]
RewriteRule ^contact-2(/.*)?$ /contact [R=301,L]
RewriteRule ^localisation-2(/.*)?$ /localisation [R=301,L]
RewriteRule ^page-daccueil(/.*)?$ / [R=301,L]
RewriteRule ^privee(-2)?(\.html)?(/.*)?$ / [R=301,L]
RewriteRule ^confidentialite(\.html)?/?$ / [R=301,L]
RewriteRule ^(inscription|consultation)(\.html)?/?$ /tarifs [R=301,L]
RewriteRule ^wp-admin(/.*)?$ / [R=301,L]
RewriteRule ^wp-login\.php$ / [R=301,L]

# Adresses sans .html (ex. /tarifs -> tarifs.html)
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_FILENAME}.html -f
RewriteRule ^(.+?)/?$ $1.html [L]
"""

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(DIST, WWW, ignore=shutil.ignore_patterns("netlify.toml", "_redirects", "_headers"))
shutil.copy(ROOT / "src" / "envoi.php", WWW / "envoi.php")
(WWW / ".htaccess").write_text(HTACCESS, encoding="utf-8")
(OUT / "htaccess.txt").write_text(HTACCESS, encoding="utf-8")

zp = ROOT / "COMPTAPRO_OVH.zip"
zp.unlink(missing_ok=True)
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(OUT))
print("OK", zp, sum(1 for _ in WWW.rglob("*") if _.is_file()), "fichiers")
