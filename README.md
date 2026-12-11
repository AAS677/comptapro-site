# Site comptapro.be

- `site/` : le site tel qu'il est publié (contenu du dossier `cptapro` sur l'hébergement OVH).
- `outils/` : générateur (build.py, make_ovh.py) et sources (CSS, JS, envoi.php).

Chaque modification de `site/` sur la branche `main` est publiée automatiquement sur OVH
(GitHub Actions, onglet « Actions »). La publication ajoute et remplace des fichiers, elle n'en supprime jamais.

Secrets requis (Settings > Secrets and variables > Actions) : `SFTP_HOST`, `SFTP_USER`, `SFTP_PASSWORD`.
