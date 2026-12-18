#!/usr/bin/env python3
"""Génère le site statique ComptaPro dans ./dist (prêt pour Netlify).
Base visuelle, couleurs et photos : reprises du site WordPress existant."""
import json, shutil, pathlib, posixpath

ROOT = pathlib.Path(__file__).parent
DIST = ROOT / "dist"
LOCAL_IMG = ROOT / "src" / "images"
SITE = "https://comptapro.be"
EMAIL = "info@comptapro.be"
ADDRESS_1 = "Rue de la Laiterie 142 B BTE 20"
ADDRESS_2 = "1080 Bruxelles"
BCE = "BE 0467.072.024"
AGENDA_ICS = ""  # lien .ics de l'agenda Outlook info@comptapro.be publié en « disponibilités uniquement »

# Photos et animations du site actuel. Si le fichier existe dans source/src/images/,
# la copie locale est utilisée ; sinon l'adresse actuelle.
WP = "https://comptaprobe.wordpress.com/wp-content/uploads/"
CP = "https://comptapro.be/wp-content/uploads/"
IMAGES = {
    "logo": WP + "2026/03/gemini_generated_image_yh99bhyh99bhyh99-e1773416711305.png",
    "hero": CP + "2026/05/ezgif.com-video-to-gif-converter.gif",
    "svc_compta": "https://images.unsplash.com/photo-1762558978967-709b17a00415?fm=jpg&q=75&w=1400&h=900&fit=crop&crop=faces,center&ixlib=rb-4.1.0",
    "svc_fisca": "https://images.unsplash.com/photo-1775163024488-e88e4a71179f?fm=jpg&q=75&w=1400&h=900&fit=crop&crop=faces,center&ixlib=rb-4.1.0",
    "svc_conseil": "https://images.unsplash.com/photo-1780733066519-df99b3123d30?fm=jpg&q=75&w=1400&h=900&fit=crop&crop=faces,center&ixlib=rb-4.1.0",
    "svc_creation": "https://images.unsplash.com/photo-1758518731462-d091b0b4ed0d?fm=jpg&q=75&w=1400&h=900&fit=crop&crop=faces,center&ixlib=rb-4.1.0",
    "boites": CP + "2026/05/ChatGPT-Image-5-mai-2026-12_10_51.png",
    "temo_intro": WP + "2026/04/smiley-girl-using-her-laptop-keyboard.jpg",
    "p_pierre": WP + "2026/04/close-up-portrait-young-man-man-laughs-sly-smile.jpg",
    "p_sophie": WP + "2026/04/capture-decran-2026-04-03-171125.png",
    "p_antoine": WP + "2026/04/portrait-serious-man-wearing-wireless-earphone-looking-camera.jpg",
    "p_lucie": WP + "2026/04/capture-decran-2026-04-03-171154.png",
    "bureau": WP + "2026/04/capture-decran-2026-04-03-180019.png",
    "contact_anim": WP + "2026/04/untitled-design-2.gif",
    "l_itaa": WP + "2026/04/itaa_logo_baselinebottom__cmyk.jpg",
    "l_moniteur": WP + "2026/04/belgisch_staatsblad-moniteur_belge_cover_2.png",
    "l_bce": WP + "2026/04/583828-038-25-bce-nace-bel-2025-a85398-large-1743001265.jpg",
    "l_intervat": WP + "2026/04/intervat.jpg",
    "l_horus": WP + "2026/04/horus-logo-carre-1.png",
    "l_zoom": WP + "2026/04/zoom-scaled-1.png",
    "favicon": CP + "2024/09/cropped-251126_LOGO-e1764198697268-270x270.webp",
}

ICON_DIR = ROOT / "node_modules/lucide-static/icons"
def icon(name, cls="ico"):
    import re as _re
    svg = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
    svg = _re.sub(r"<!--.*?-->", "", svg, flags=_re.S).strip()
    svg = _re.sub(r'class="[^"]*"', f'class="{cls}" aria-hidden="true" focusable="false"', svg, count=1)
    return " ".join(svg.split())

LOCAL = {"logo": "logo.png", "hero": "hero-poster.jpg", "boites": "boites.webp", "temo_intro": "temoignage-intro.webp",
         "p_pierre": "pierre.webp", "p_sophie": "sophie.webp", "p_antoine": "antoine.webp", "p_lucie": "lucie.webp",
         "bureau": "bureau.webp", "contact_anim": "contact-poster.jpg", "l_itaa": "itaa.webp", "l_moniteur": "moniteur.webp",
         "l_bce": "bce.webp", "l_intervat": "intervat.webp", "l_horus": "horus.webp", "l_zoom": "zoom.webp", "favicon": "favicon.png"}

def video(name, poster):
    return (f'<video autoplay muted loop playsinline preload="metadata" poster="images/{poster}" aria-hidden="true">'
            f'<source src="images/{name}" type="video/mp4"></video>')

def img(key):
    if key in LOCAL and (LOCAL_IMG / LOCAL[key]).exists():
        return f"images/{LOCAL[key]}"
    url = IMAGES[key]
    name = posixpath.basename(url.split("?")[0])
    if (LOCAL_IMG / name).exists():
        return f"images/{name}"
    return url

MAIN_NAV = [("index", "Accueil"), ("nos-services", "Nos services"), ("domiciliation", "Domiciliation"), ("tarifs", "Tarifs"), ("temoignages", "Témoignages"), ("contact", "Contact")]
ALL_NAV = MAIN_NAV + [("localisation", "Localisation"), ("liens-utiles", "Liens utiles")]
RDV = '#form-rdv" data-open-modal="form-rdv'
CONSULT = 'tarifs.html#form-consultation'

def href(slug):
    return "index.html" if slug == "index" else f"{slug}.html"

def header(active):
    def links(items):
        return "".join(f'<a href="{href(s)}"{" aria-current=\"page\"" if s == active else ""}>{l}</a>' for s, l in items)
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<div class="utility"><div class="wrap">
  <span class="u-left">{icon("badge-check", "ico ico-sm")}Cabinet d'expertise comptable et fiscale agréé ITAA à Bruxelles</span>
  <span class="u-links">
    <a href="localisation.html">{icon("map-pin", "ico ico-sm")}Localisation</a>
    <a href="liens-utiles.html" class="u-hide-xs">Liens utiles</a>
    <a href="mailto:{EMAIL}">{icon("mail", "ico ico-sm")}{EMAIL}</a>
  </span>
</div></div>
<header class="site-header"><div class="wrap">
  <a class="logo" href="index.html"><img src="{img('logo')}" alt="ComptaPro, expert-comptable à Bruxelles" width="150"></a>
  <nav class="menu" aria-label="Navigation principale">{links(MAIN_NAV)}</nav>
  <a class="btn btn-teal btn-sm header-cta" href="{RDV}">Prendre rendez-vous</a>
  <button class="burger" type="button" aria-expanded="false" aria-controls="mobile-nav" aria-label="Ouvrir le menu">{icon("menu")}</button>
  <nav class="mobile-nav" id="mobile-nav" aria-label="Menu mobile">{links(ALL_NAV)}<a class="btn btn-teal" href="{RDV}">Prendre rendez-vous</a></nav>
</div></header>"""

CTA_BAND = f"""<section class="cta-band"><div class="wrap">
  <div><h2>Parlons de votre dossier</h2><p>Rencontrez un expert-comptable au bureau de Bruxelles ou en vidéoconférence. Des conseils clairs, sur la base de chiffres corrects.</p></div>
  <div class="btn-row"><a class="btn btn-light" href="{RDV}">Prendre rendez-vous</a><a class="btn btn-outline-white" href="{CONSULT}">Réserver une consultation</a></div>
</div></section>"""

def footer(cta):
    return f"""{CTA_BAND if cta else ""}<footer class="site-footer"><div class="wrap">
    <div class="footer-cols">
      <div class="f-brand">
        <img src="{img('logo')}" alt="ComptaPro">
        <p>Comptabilité, fiscalité, création d'entreprise et domiciliation pour les indépendants, professions libérales et PME.</p>
        <div class="f-badges"><span>Agréé ITAA</span><span>Logiciel Horus</span><span>Secret professionnel</span></div>
      </div>
      <div><h3>Services</h3><ul>
        <li><a href="nos-services.html#comptabilite">Gestion comptable</a></li>
        <li><a href="nos-services.html#fiscalite">Fiscalité</a></li>
        <li><a href="nos-services.html#conseil">Conseil et accompagnement</a></li>
        <li><a href="nos-services.html#creation">Constitution d'entreprise</a></li>
        <li><a href="domiciliation.html">Domiciliation</a></li>
      </ul></div>
      <div><h3>Le cabinet</h3><ul>
        <li><a href="tarifs.html">Tarifs</a></li>
        <li><a href="temoignages.html">Témoignages</a></li>
        <li><a href="localisation.html">Localisation</a></li>
        <li><a href="liens-utiles.html">Liens utiles</a></li>
      </ul></div>
      <div><h3>Bureau de Bruxelles</h3><ul class="f-contact">
        <li>{icon("map-pin")}<span>{ADDRESS_1}<br>{ADDRESS_2}</span></li>
        <li>{icon("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>{icon("calendar")}<span>Uniquement sur rendez-vous</span></li>
      </ul></div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 SRL COMPTAPRO. N° d'entreprise {BCE}. RPM Bruxelles.</span>
    </div>
  </div></footer>"""

JSONLD = json.dumps({
    "@context": "https://schema.org", "@type": "AccountingService", "name": "ComptaPro",
    "url": SITE, "email": EMAIL,
    "address": {"@type": "PostalAddress", "streetAddress": "Rue de la Laiterie 142 B, boîte 20",
                "postalCode": "1080", "addressLocality": "Bruxelles", "addressCountry": "BE"},
}, ensure_ascii=False)

def page(slug, title, description, body, active=None, noindex=False, cta=True, home=False, scripts=(), ld_extra=""):
    robots = '<meta name="robots" content="noindex, nofollow">' if noindex else ""
    canonical = SITE + "/" if slug == "index" else f"{SITE}/{slug}"
    full = title if home else f"{title} - COMPTAPRO"
    ld = (f'<script type="application/ld+json">{JSONLD}</script>' if home else "") + ld_extra
    html = f"""<!doctype html>
<html lang="fr-BE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{description}">
{robots}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="COMPTAPRO">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/images/logo.png">
<meta property="og:locale" content="fr_BE">
<link rel="icon" href="{img('favicon')}">
<link rel="preload" href="fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{ld}
</head>
<body>
{header(active)}
<main id="contenu">
{body}
</main>
{RDV_MODAL}
{footer(cta)}
<script src="config.js"></script>
{"".join(f'<script src="{x}"></script>' for x in ("vendor/qrcode.js", "paiement.js", "agenda.js") + tuple(x for x in scripts if x not in ("vendor/qrcode.js", "paiement.js", "agenda.js")))}
<script src="site.js"></script>
</body>
</html>
"""
    (DIST / f"{slug}.html").write_text(html, encoding="utf-8")

def banner(h1, p="", crumb=None, compact=False, image=None):
    sub = f"<p>{p}</p>" if p else ""
    crumb = crumb or h1
    pic = f'<div class="banner-pic"><img src="{image}" alt="" onerror="this.onerror=null;this.src=\'images/hero-poster.jpg\'"></div>' if image else ""
    cls = "page-banner" + (" compact" if compact else "") + (" with-pic" if image else "")
    return f'<div class="{cls}"><div class="wrap"><div class="banner-text"><p class="crumbs"><a href="index.html">Accueil</a> / {crumb}</p><h1>{h1}</h1>{sub}</div>{pic}</div></div>'

def faq(items):
    html = "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items)
    import re as _re
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _re.sub("<[^>]+>", "", a)}} for q, a in items]}, ensure_ascii=False)
    return f'<div class="faq">{html}</div>', f'<script type="application/ld+json">{ld}</script>'

# ---------------------------------------------------------------- formulaires
def form_open(name, action, label, extra=""):
    return f"""<form class="form-card" name="{name}" method="POST" action="{action}" data-netlify="true" netlify-honeypot="adresse_web" aria-label="{label}"{extra}>
  <input type="hidden" name="form-name" value="{name}">
  <p class="hidden"><label>Ne pas remplir : <input name="adresse_web" tabindex="-1" autocomplete="off"></label></p>
  <div class="form-alert" role="alert" tabindex="-1">Certains champs obligatoires sont manquants ou incorrects. Ils sont indiqués en rouge.</div>"""

def field(name, label, kind="text", required=False, full=False, hint="", auto="", placeholder=""):
    req = ' <span class="req">*</span>' if required else ' <span class="opt">(facultatif)</span>'
    r = " required" if required else ""
    ac = f' autocomplete="{auto}"' if auto else ""
    ph = f' placeholder="{placeholder}"' if placeholder else ""
    h = f'<span class="hint">{hint}</span>' if hint else ""
    ctl = (f'<textarea id="f-{name}" name="{name}"{r}{ph}></textarea>' if kind == "textarea"
           else f'<input id="f-{name}" type="{kind}" name="{name}"{r}{ac}{ph}>')
    return f'<div class="field{" full" if full else ""}"><label for="f-{name}">{label}{req}</label>{ctl}{h}<span class="err">Ce champ est obligatoire.</span></div>'

def select(name, label, options, required=False, full=False, keys=None, hint=""):
    req = ' <span class="req">*</span>' if required else ' <span class="opt">(facultatif)</span>'
    r = " required" if required else ""
    opts = '<option value="">Choisir…</option>' + "".join(
        f'<option{f" data-key=\"{keys[i]}\"" if keys else ""}>{o}</option>' for i, o in enumerate(options))
    h = f'<span class="hint">{hint}</span>' if hint else ""
    return f'<div class="field{" full" if full else ""}"><label for="f-{name}">{label}{req}</label><select id="f-{name}" name="{name}"{r}>{opts}</select>{h}<span class="err">Merci de choisir une option.</span></div>'

def consent():
    return ""

def modal(mid, title, intro, body):
    return f"""<div class="modal" id="{mid}" role="dialog" aria-modal="true" aria-labelledby="{mid}-title" hidden>
  <div class="modal-backdrop" data-close-modal></div>
  <div class="modal-panel">
    <div class="modal-head">
      <div><h2 id="{mid}-title">{title}</h2><p>{intro}</p></div>
      <button type="button" class="modal-close" data-close-modal aria-label="Fermer">{icon("x")}</button>
    </div>
    <div class="modal-body">{body}<div class="pay-wrap hidden form-result" aria-live="polite"></div></div>
  </div>
</div>"""

def name_pair(label, req=True):
    r = " required" if req else ""
    star = ' <span class="req">*</span>' if req else ""
    return f"""<div class="field full"><span class="label">{label}{star}</span><div class="fields">
<div class="field"><input type="text" name="prenom" placeholder="Prénom" aria-label="Prénom" autocomplete="given-name"{r}><span class="err">Ce champ est obligatoire.</span></div>
<div class="field"><input type="text" name="nom" placeholder="Nom de famille" aria-label="Nom de famille" autocomplete="family-name"{r}><span class="err">Ce champ est obligatoire.</span></div>
</div></div>"""

def slots(label, times, duration=60):
    chips = "".join(f'<label class="slot"><input type="radio" name="heure_rdv" value="{t}" required><span>{t}</span></label>' for t in times)
    return f"""<div class="field full"><label for="f-date_rdv">{label} <span class="req">*</span></label>
<div class="slot-picker">
  <div class="field"><input id="f-date_rdv" type="date" name="date_rdv" required data-workday><span class="hint">Du lundi au vendredi</span><span class="err">Choisissez un jour ouvrable à partir d'aujourd'hui.</span></div>
  <div class="field"><div class="slots" role="group" aria-label="Heure du rendez-vous" data-duration="{duration}">{chips}</div><p class="slots-msg hint" hidden>Aucun créneau libre ce jour-là. Choisissez une autre date.</p><span class="hint">Heure de Bruxelles. Les créneaux grisés sont déjà pris.</span><span class="err">Choisissez une heure.</span></div>
</div></div>"""

def coords(tel_required=False):
    return f"""<fieldset><legend>Vos coordonnées</legend><div class="fields">
{field("prenom", "Prénom", required=True, auto="given-name")}
{field("nom", "Nom", required=True, auto="family-name")}
{field("email", "E-mail", "email", required=True, auto="email")}
{field("telephone", "Téléphone", "tel", required=tel_required, auto="tel")}
</div></fieldset>"""

def jotform(form_id, title):
    return (f'<iframe id="JotFormIFrame-{form_id}" class="jotform-frame" title="{title}" loading="lazy" '
            f'allow="geolocation; microphone; camera; fullscreen; payment" src="https://form.jotform.com/{form_id}" '
            f'style="min-width:100%;max-width:100%;height:900px;border:none;" scrolling="no"></iframe>'
            f'<script>window.addEventListener("load",function(){{if(window.jotformEmbedHandler)window.jotformEmbedHandler("iframe[id=\'JotFormIFrame-{form_id}\']","https://form.jotform.com/");}});</script>')

def rdv_modal():
    f = form_open("rendez-vous", "/merci.html", "Prendre un rendez-vous", ' data-ok="Demande de rendez-vous envoyée" data-ok-text="Un lien de connexion Microsoft Teams vous sera transmis par e-mail après confirmation de votre rendez-vous."') + f"""
<input type="hidden" name="service">
<div class="fields">
{name_pair("Nom")}
{field("email", "Email", "email", required=True, auto="email", placeholder="exemple@exemple.com")}
{field("societe", "Nom de votre société si existante ou de votre projet", full=True, auto="organization")}
{field("numero_tva", "Numéro de T.V.A. si existante de votre société", full=True)}
{field("objet", "Objet de la demande de consultation, SVP", "textarea", required=True, full=True)}
</div>
<div class="info-box" style="margin:20px 0 0">Nous vous communiquerons nos disponibilités par e-mail pour fixer la date et l'heure de votre rendez-vous.</div>
<div class="form-submit" style="margin-top:24px"><button class="btn btn-teal" type="submit">Envoyer</button></div>
</form>"""
    return modal("form-rdv", "Prendre un rendez-vous", "Les rendez-vous se déroulent en visioconférence via Microsoft Teams. Un lien de connexion vous sera transmis par e-mail après confirmation de votre rendez-vous.", f)

def build():
    global RDV_MODAL
    RDV_MODAL = rdv_modal()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for f in ["style.css", "site.js", "config.js"]:
        shutil.copy(ROOT / "src" / f, DIST / f)
    (DIST / "fonts").mkdir()
    for w in ["400", "500", "600", "700"]:
        shutil.copy(ROOT / f"node_modules/@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-{w}-normal.woff2", DIST / "fonts")
    (DIST / "vendor").mkdir()
    shutil.copy(ROOT / "node_modules/jspdf/dist/jspdf.umd.min.js", DIST / "vendor/jspdf.umd.min.js")
    shutil.copy(ROOT / "node_modules/qrcode-generator/qrcode.js", DIST / "vendor/qrcode.js")
    for f in ["paiement.js", "contrat.js", "contrat-domiciliation.js", "agenda.js"]:
        shutil.copy(ROOT / "src" / f, DIST / f)
    if LOCAL_IMG.exists() and any(LOCAL_IMG.iterdir()):
        shutil.copytree(LOCAL_IMG, DIST / "images")

    # ================================================================ ACCUEIL
    def quote(text, name, key):
        return f'<figure class="quote"><blockquote><p>« {text} »</p></blockquote><figcaption><img src="{img(key)}" alt="" loading="lazy">{name}</figcaption></figure>'
    def card(anchor, kicker, title, text, key):
        return f'<a class="svc-card" href="nos-services.html#{anchor}"><img src="{img(key)}" alt="" loading="lazy"><div><span class="kicker">{kicker}</span><h3>{title}</h3><p>{text}</p><span class="text-link">En savoir plus {icon("arrow-right")}</span></div></a>'
    def why(ic, title, text):
        return f'<div class="why-item"><span class="ico-wrap">{icon(ic)}</span><h3>{title}</h3><p>{text}</p></div>'
    def teaser(anchor, title, frm, amt, unit):
        f = '<span class="from">à partir de</span>' if frm else '<span class="from">&nbsp;</span>'
        return f'<a href="{anchor}"><h3>{title}</h3>{f}<span class="amt">{amt} <small>{unit}</small></span><span class="text-link">Voir le détail {icon("arrow-right")}</span></a>'
    page("index", "ComptaPro | Expert-comptable et fiscaliste agréé ITAA à Bruxelles",
         "Expert-comptable et fiscaliste agréé ITAA à Bruxelles : comptabilité, fiscalité, création d'entreprise et domiciliation pour indépendants, sociétés et PME.",
         f"""<section class="hero">
  {video("hero.mp4", "hero-poster.jpg")}
  <div class="hero-content">
    <span class="badge">{icon("badge-check", "ico ico-sm")}Expert-comptable &amp; fiscaliste agréé ITAA</span>
    <h1>Votre expert-comptable à Bruxelles&nbsp;: un seul interlocuteur, des prix annoncés d'avance.</h1>
    <p>ComptaPro accompagne les indépendants, sociétés, professions libérales et PME avec une comptabilité rigoureuse, des conseils fiscaux clairs et un suivi moderne, réactif et personnalisé.</p>
    <div class="btn-row">
      <a class="btn btn-teal" href="{RDV}">Prendre rendez-vous</a>
      <a class="btn btn-outline-white" href="tarifs.html">Découvrir nos tarifs</a>
    </div>
    <div class="hero-proof">
      <span>{icon("shield-check")}Secret professionnel</span>
      <span>{icon("signature")}Contrat signé en ligne</span>
      <span>{icon("map-pin")}Bureau à Bruxelles</span>
    </div>
  </div>
</section>

<section class="trust-strip" aria-label="Nos garanties"><div class="wrap">
  <div>{icon("badge-check")}<p style="margin:0"><strong>Agréé ITAA</strong><span>Expert-comptable et conseiller fiscal</span></p></div>
  <div>{icon("user-round")}<p style="margin:0"><strong>Un conseiller dédié</strong><span>Un seul interlocuteur pour votre dossier</span></p></div>
  <div>{icon("euro")}<p style="margin:0"><strong>Tarifs publiés</strong><span>Prix annoncés avant de commencer</span></p></div>
  <div>{icon("lock")}<p style="margin:0"><strong>Données protégées</strong><span>Secret professionnel et RGPD</span></p></div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section-title"><p class="eyebrow">Nos services</p><h2>Tout ce dont votre entreprise a besoin, au même endroit</h2><p>De la tenue de votre comptabilité à la création de votre société, un seul interlocuteur.</p></div>
  <div class="svc-grid">
    {card("comptabilite", "Expertise", "Gestion comptable", "Encodage, bilans, comptes de résultats et reporting.", "svc_compta")}
    {card("fiscalite", "Optimisation", "Fiscalité", "TVA, ISoc, IPP et assistance lors des contrôles.", "svc_fisca")}
    {card("conseil", "Stratégie", "Conseil et accompagnement", "Plans financiers, gestion et relation bancaire.", "svc_conseil")}
    {card("creation", "Lancement", "Constitution d'entreprise", "Forme juridique, plan financier, guichet d'entreprise.", "svc_creation")}
  </div>
</div></section>

<section class="section white"><div class="wrap why">
  <div>
    <p class="eyebrow" style="color:var(--teal);font-weight:600;margin-bottom:10px">Pourquoi ComptaPro</p>
    <h2>Un cabinet de proximité, avec des méthodes d'aujourd'hui</h2>
    <p class="lead">Notre priorité : vous fournir des conseils clairs sur la base de chiffres corrects, avec une approche entièrement sur mesure.</p>
    <a class="text-link" href="nos-services.html">Découvrir nos services {icon("arrow-right")}</a>
  </div>
  <div class="why-list">
    {why("user-round", "Un conseiller dédié", "Un interlocuteur unique qui connaît votre dossier et votre secteur.")}
    {why("file-text", "Des prix clairs", "Forfaits publiés, confirmés par écrit dans votre lettre de mission.")}
    {why("scale", "Rigueur et déontologie", "Agréés ITAA, nous sommes tenus au secret professionnel.")}
    {why("signature", "Démarches en ligne", "Contrats, signature et paiement en ligne, rendez-vous en vidéoconférence.")}
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section-title"><p class="eyebrow">Comment ça marche</p><h2>Devenir client, en trois étapes</h2></div>
  <ol class="process">
    <li><h3>Premier contact</h3><p>Prenez rendez-vous au bureau ou réservez une consultation de 30 minutes en vidéoconférence.</p></li>
    <li><h3>Lettre de mission</h3><p>Nous vous proposons un forfait adapté, confirmé dans une lettre de mission à signer en ligne.</p></li>
    <li><h3>Suivi de votre dossier</h3><p>Votre conseiller prend en charge votre comptabilité et vos obligations fiscales.</p></li>
  </ol>
</div></section>

<section class="dom-band">
  <div class="text">
    <h2>Domiciliation d'entreprise à Bruxelles</h2>
    <p>Une adresse professionnelle pour le siège social de votre société, avec un suivi de votre courrier.</p>
    <ul>
      <li>{icon("check")}Contrat rempli et signé en ligne</li>
      <li>{icon("check")}Accompagnement pour le transfert de siège social</li>
      <li>{icon("check")}Salle de réunion disponible pour vos assemblées</li>
    </ul>
    <p class="price-line"><span>100 €</span> / mois HTVA</p>
    <div><a class="btn btn-teal" href="domiciliation.html#convention">Je domicilie ma société</a></div>
  </div>
  <div class="pic" style="background-image:url('{img('boites')}')" role="img" aria-label="Boîtes aux lettres de la domiciliation"></div>
</section>

<section class="section"><div class="wrap">
  <div class="section-title"><p class="eyebrow">Tarifs</p><h2>Des forfaits clairs et transparents</h2><p>Tous les prix sont hors TVA. Les forfaits « à partir de » sont confirmés dans votre lettre de mission.</p></div>
  <div class="price-teaser">
    {teaser("tarifs.html#independants", "Comptabilité indépendants", True, "170 €", "/ mois")}
    {teaser("tarifs.html#societes", "Comptabilité sociétés", True, "290 €", "/ mois")}
    {teaser("domiciliation.html", "Domiciliation", False, "100 €", "/ mois")}
    {teaser("tarifs.html#creation", "Création d'entreprise", False, "2 500 €", "forfait")}
  </div>
</div></section>

<section class="section white"><div class="wrap">
  <div class="section-title"><p class="eyebrow">Témoignages</p><h2>Ils nous font confiance</h2></div>
  <div class="quotes-home">
    {quote("Ce qui fait la différence avec l'équipe de ComptaPro, c'est leur capacité à anticiper nos besoins. Ils ne se contentent pas d'encoder des chiffres, ils nous conseillent de manière proactive pour optimiser nos finances.", "Pierre Dubois", "p_pierre")}
    {quote("Gérer ma société demande de l'énergie. Depuis que j'ai confié cette mission à ComptaPro, je peux me concentrer à 100 % sur mon métier. Ils traduisent le jargon fiscal en mots simples.", "Lucie Girard", "p_lucie")}
  </div>
  <div class="section-foot"><a class="text-link" href="temoignages.html">Lire tous les témoignages {icon("arrow-right")}</a></div>
</div></section>""", active="index", home=True)

    # ================================================================ SERVICES
    def split(anchor, cls, kicker, title, text, items, key, img_first=False):
        lis = "".join(f"<li>{i}</li>" for i in items)
        txt = f'<div class="txt"><span class="kicker">{kicker}</span><h2>{title}</h2><p>{text}</p><ul>{lis}</ul></div>'
        pic = f'<div class="img" style="background-image:url(\'{img(key)}\')" role="img" aria-label="{title}"></div>'
        inner = pic + txt if img_first else txt + pic
        return f'<section class="split {cls}" id="{anchor}">{inner}</section>'
    page("nos-services", "Nos services", "Gestion comptable, fiscalité, conseil et constitution d'entreprise : les services du cabinet ComptaPro à Bruxelles.",
         banner("Nos services", "Chez ComptaPro, notre priorité est de vous fournir des conseils clairs sur la base de chiffres corrects, selon une approche entièrement sur mesure.", compact=True, image="https://images.unsplash.com/photo-1758876201660-103984519266?fm=jpg&q=75&w=1000&h=700&fit=crop&crop=faces,center") +
         split("comptabilite", "white", "Expertise", "Gestion comptable", "Nous assurons la tenue de votre comptabilité de A à Z. De l'encodage de vos factures à l'établissement de vos comptes annuels, nous veillons à la précision de vos chiffres.",
               ["Tenue de comptabilité générale", "Bilans et comptes de résultats", "Reporting et tableaux de bord"], "svc_compta") +
         split("fiscalite", "alt", "Optimisation", "Fiscalité", "Nous vous accompagnons dans toutes vos obligations fiscales pour optimiser votre charge tout en garantissant le strict respect de la législation en vigueur.",
               ["Déclarations TVA et ISoc / IPP", "Optimisation fiscale personnalisée", "Assistance lors de contrôles fiscaux"], "svc_fisca", img_first=True) +
         split("conseil", "teal", "Stratégie", "Conseil et accompagnement", "Plus qu'une simple comptabilité, nous sommes votre partenaire stratégique. Nous vous conseillons à chaque étape pour favoriser votre croissance.",
               ["Plans financiers et prévisionnels", "Conseils en gestion et organisation", "Accompagnement bancaire"], "svc_conseil") +
         split("creation", "navy", "Lancement", "Constitution d'entreprise", "Vous avez un projet ? Nous gérons toutes les démarches administratives et financières pour lancer votre activité sur des bases saines.",
               ["Choix de la forme juridique adaptée", "Établissement du plan financier", "Guichet d'entreprise et TVA"], "svc_creation", img_first=True),
         active="nos-services")

    # ================================================================ DOMICILIATION
    nav = lambda prev, nxt: f"""<div class="step-nav">{'<button type="button" class="btn btn-outline" data-prev>Retour</button>' if prev else '<span></span>'}{nxt}</div>"""
    alert = '<div class="form-alert" role="alert" tabindex="-1">Certains champs obligatoires sont manquants ou incorrects. Ils sont indiqués en rouge.</div>'
    dom_form = form_open("domiciliation", "/merci-domiciliation.html", "Convention de domiciliation", ' enctype="multipart/form-data" data-contrat="domiciliation"').replace(
        '<div class="form-alert" role="alert" tabindex="-1">Certains champs obligatoires sont manquants ou incorrects. Ils sont indiqués en rouge.</div>', "") + f"""
<input type="hidden" name="reference_paiement"><input type="hidden" name="date_signature"><input type="hidden" name="version_contrat" value="260501">
<p class="hidden"><input type="file" name="contrat_pdf" accept="application/pdf"></p>

<div data-step="1">
{alert}
<fieldset><legend>Le Client</legend><div class="fields">
{field("societe", "Dénomination sociale", required=True, auto="organization")}
{field("numero_entreprise", "TVA", placeholder="BE 0xxx.xxx.xxx")}
{field("adresse_siege", "Adresse", required=True, full=True, auto="street-address")}
{field("siege_exploitation", "Siège d'exploitation", required=True, full=True, hint="Le siège d'exploitation ne peut en aucun cas être situé à l'adresse du siège social fournie par COMPTAPRO.")}
{field("date_effet", "Le présent contrat prend effet à la date du", "date", required=True)}
</div></fieldset>
<fieldset><legend>Signataire du contrat (administrateur)</legend><div class="fields">
{field("nom", "Nom", required=True, auto="family-name")}
{field("prenom", "Prénom", required=True, auto="given-name")}
{field("adresse_privee", "Adresse privée", required=True, full=True)}
<div class="field full"><span class="label">Justification de l'adresse privée</span>
  <label class="check" style="margin:6px 0 4px"><input type="checkbox" name="justificatif_adresse" value="Adresse mentionnée dans les statuts"><span>Adresse mentionnée dans les statuts</span></label>
  <label class="check" style="margin:0 0 4px"><input type="checkbox" name="justificatif_adresse" value="Copie recto verso de la carte d'identité"><span>Copie recto verso de la carte d'identité</span></label>
  <label class="check" style="margin:0"><input type="checkbox" name="justificatif_adresse" value="Justificatif (copie facture téléphonique, eau, gaz…)"><span>Justificatif (copie facture téléphonique, eau, gaz…)</span></label>
</div>
{field("email", "Courriel", "email", required=True, auto="email")}
{field("tel_fixe", "Tél. fixe", "tel")}
{field("telephone", "Tél. portable", "tel", required=True, auto="tel")}
</div></fieldset>
<fieldset><legend>Informations nécessaires (annexe 2)</legend><div class="fields">
{field("ubo", "Bénéficiaires effectifs (UBO)", "textarea", full=True, hint="Tous les actionnaires détenant plus de 25 % du capital du Client.")}
{field("comptable_nom", "Comptable : nom")}
{field("comptable_adresse", "Comptable : adresse")}
{field("banque_nom", "Banque : nom")}
{field("banque_adresse", "Banque : adresse")}
{field("banque_compte", "Numéro de compte", full=True)}
{field("banque_contact", "Personne de contact à la banque (si connu)")}
{field("banque_contact_email", "Courriel de la personne de contact", "email")}
{field("notaire_nom", "Notaire : nom")}
{field("notaire_adresse", "Notaire : adresse")}
{field("activite", "Activités de la société", "textarea", required=True, full=True)}
{field("mandataires", "Personnes mandatées : autres personnes susceptibles de recevoir du courrier", "textarea", full=True, hint="Identité (noms, prénoms).")}
{field("adresse_factures", "Adresse d'envoi des factures COMPTAPRO, si différente", full=True)}
</div></fieldset>
<p class="hint">Si le client est une société étrangère, les statuts sont à joindre au contrat.</p>
{nav(False, '<button type="button" class="btn btn-navy" data-next>Continuer vers le contrat</button>')}
</div>

<div data-step="2" class="hidden">
{alert}
<fieldset><legend>Lisez votre contrat</legend>
<p class="hint" style="margin:-6px 0 12px">Vos informations ont été reprises dans le contrat. Retour pour les corriger si nécessaire.</p>
<div id="contrat-texte" class="contrat-box" tabindex="0" aria-label="Texte de la convention de domiciliation"></div>
</fieldset>
{nav(True, '<button type="button" class="btn btn-navy" data-next>Continuer vers la signature</button>')}
</div>

<div data-step="3" class="hidden">
{alert}
<fieldset><legend>Signature</legend>
<p class="hint" style="margin:-6px 0 14px">Signez dans le cadre avec la souris ou le doigt. En signant, vous acceptez la convention et ses annexes. Votre signature est apposée sur la convention, l'annexe 1 et l'ordre de virement permanent.</p>
<div class="field" id="sig-field">
  <canvas id="signature" class="sig-pad" aria-label="Zone de signature" tabindex="0"></canvas>
  <span class="err">Merci de signer dans le cadre.</span>
  <div><button type="button" class="link-btn" id="sig-clear">Effacer la signature</button></div>
</div>
<p class="hint">Fait à Bruxelles, à la date de ce jour. Un exemplaire PDF du contrat signé vous est remis à l'étape suivante.</p>
</fieldset>
<div class="step-nav"><button type="button" class="btn btn-outline" data-prev>Retour</button><button class="btn btn-navy" type="submit">Signer et envoyer le contrat</button></div>
</div>
</form>"""
    page("domiciliation", "Domiciliation & Services", "Domiciliation d'entreprise à Bruxelles : 100 € HTVA par mois, courrier ouvert et signalé, accompagnement pour le transfert de siège.",
         banner("Domiciliation d'entreprise à Bruxelles", crumb="Domiciliation", p="Donnez à votre société une adresse professionnelle de qualité et simplifiez votre gestion au quotidien. Avec ComptaPro, profitez d'un service de domiciliation complet, conçu pour les entrepreneurs qui veulent aller droit à l'essentiel.") +
         f"""<div class="overlap"><div class="offer">
  <div class="offer-head"><h2>Solution clé en main</h2><div class="amount">100 € <span>/mois (HTVA)</span></div><p>+ 300 € de caution remboursable (payable une seule fois)</p></div>
  <div class="offer-body">
    <div class="two-cols">
      <div class="col-in"><span class="tag tag-teal">✓ Inclus dans le prix</span><ul class="ticks">
        <li>Adresse stratégique pour renforcer votre image</li><li>Gestion complète de votre courrier et recommandés</li>
        <li>Accompagnement pour le transfert de siège social</li><li>Conformité avec les obligations légales</li></ul></div>
      <div class="col-plus"><span class="tag tag-gold">+ En supplément</span><ul class="ticks plus">
        <li>Conseils experts pour votre développement</li><li>Tenue de votre comptabilité</li></ul></div>
    </div>
    <div class="callout">
      <h3>Un suivi de courrier proactif et exclusif</h3>
      <p>Contrairement aux services de domiciliation classiques qui se contentent de réceptionner vos lettres, <strong>nous allons plus loin</strong>. Dès réception de votre courrier, notre équipe l'ouvre et le consulte pour vous. Si un document important ou urgent nécessite votre attention immédiate (échéance fiscale, lettre recommandée officielle…), <strong>vous êtes prévenu en avance</strong>. Vous gagnez un temps précieux.</p>
      <img src="{img('boites')}" alt="Boîtes aux lettres de la domiciliation" loading="lazy">
    </div>
    <div class="center" style="margin-top:28px;padding-top:24px;border-top:1px solid #eee">
      <p style="font-style:italic;color:var(--muted)">Concentrez-vous sur votre croissance, on s'occupe du reste.</p>
      <a class="btn btn-navy" href="#convention" data-open-modal="convention" style="text-transform:uppercase;font-size:18px;padding:18px 40px">Je domicilie ma société</a>
      <div class="howto"><strong>Déroulement de votre inscription :</strong><ol>
        <li>Remplissez et signez votre convention en ligne, ci-dessous.</li>
        <li>Réglez <strong>421 €</strong> (300 € de caution + 121 € TVAC pour le premier mois), directement après la signature.</li>
        <li>Nous validons votre dossier : votre adresse est prête à l'emploi.</li></ol></div>
    </div>
  </div>
</div></div>

<section class="steps-band"><h2>Une activation 100 % digitale</h2><ol class="steps">
  <li><span class="n">1</span><h3>Formulaire et signature</h3><p>Complétez vos coordonnées et signez numériquement votre contrat.</p></li>
  <li><span class="n">2</span><h3>Paiement immédiat</h3><p>Réglez votre premier mois et la garantie de 300 € en scannant le QR code avec votre application bancaire.</p></li>
  <li><span class="n">3</span><h3>Validation rapide</h3><p>Nous validons le document et votre adresse est prête à l'emploi.</p></li>
</ol></section>

<section class="section center" style="padding:64px 0"><div class="wrap">
  <h2 style="font-size:30px">Prêt à domicilier votre société ?</h2>
  <p style="color:var(--muted);max-width:620px;margin:0 auto 24px">Remplissez et signez votre convention en ligne en quelques minutes. Le paiement s'affiche directement après la signature.</p>
  <a class="btn btn-teal" href="#convention" data-open-modal="convention">Je domicilie ma société</a>
</div></section>

<div class="modal" id="convention" role="dialog" aria-modal="true" aria-labelledby="conv-title" hidden>
  <div class="modal-backdrop" data-close-modal></div>
  <div class="modal-panel">
    <div class="modal-head">
      <div><h2 id="conv-title">Convention de domiciliation</h2><p>Remplissez, lisez et signez votre contrat en ligne. Les champs marqués d'un <span class="req">*</span> sont obligatoires.</p></div>
      <button type="button" class="modal-close" data-close-modal aria-label="Fermer">{icon("x")}</button>
    </div>
    <div class="modal-body">
      <ol class="progress"><li aria-current="step"><span>1</span>Vos informations</li><li><span>2</span>Lecture du contrat</li><li><span>3</span>Signature</li><li><span>4</span>Paiement</li></ol>
      <noscript><div class="info-box">La signature en ligne nécessite JavaScript. Vous pouvez aussi demander le contrat par e-mail à info@comptapro.be.</div></noscript>
      {dom_form}
      <div id="paiement" class="pay-wrap hidden" aria-live="polite"></div>
    </div>
  </div>
</div>""", active="domiciliation", cta=False,
         scripts=("vendor/jspdf.umd.min.js", "vendor/qrcode.js", "paiement.js", "contrat-domiciliation.js", "contrat.js"))

    # ================================================================ TARIFS
    def plan(pid, title, amount, unit, sub, items, actions, highlight=False):
        lis = "".join(f"<li>{i}</li>" for i in items)
        return f"""<article class="plan{' highlight' if highlight else ''}" id="{pid}">
  <div class="plan-head"><h2>{title}</h2><div class="amount">{amount} <span>{unit}</span></div><small>{sub}</small></div>
  <div class="plan-body"><ul>{lis}</ul>{actions}</div></article>"""
    def rdv(service):
        return f'<a class="btn btn-outline btn-block" href="#form-rdv" data-open-modal="form-rdv" data-preset="service={service}">{icon("calendar", "ico ico-sm")}Prendre rendez-vous</a>'
    def integ(service, label, cls):
        return f'<a class="btn {cls} btn-block" href="#form-integration" data-open-modal="form-integration" data-preset="formule={service}">{label}</a>'

    ins_form = form_open("inscription", "/merci-inscription.html", "Formulaire d'intégration et de commande de services", ' data-pay="formule" data-ok="Commande envoyée"') + f"""
<input type="hidden" name="reference_paiement">
<fieldset><legend>Informations du client</legend><div class="fields">
{field("societe", "Nom de l'entreprise ou du projet", required=True, full=True, auto="organization")}
{select("forme_juridique", "Forme juridique", ["SRL", "SA", "Indépendant", "En cours de création", "ASBL", "Autre"], required=True)}
{field("numero_entreprise", "Numéro d'entreprise / TVA (si applicable)")}
{name_pair("Prénom et nom du dirigeant")}
{field("email", "Adresse e-mail", "email", required=True, auto="email", placeholder="exemple@exemple.com")}
{field("telephone", "Numéro de téléphone", "tel", required=True, auto="tel")}
<div class="field full"><span class="label">Adresse de facturation <span class="req">*</span></span><div class="fields">
<div class="field full"><input type="text" name="fact_rue" placeholder="Numéro et rue" aria-label="Numéro et rue" autocomplete="address-line1" required><span class="err">Ce champ est obligatoire.</span></div>
<div class="field full"><input type="text" name="fact_complement" placeholder="Complément d'adresse" aria-label="Complément d'adresse" autocomplete="address-line2"></div>
<div class="field"><input type="text" name="fact_ville" placeholder="Ville" aria-label="Ville" autocomplete="address-level2" required><span class="err">Ce champ est obligatoire.</span></div>
<div class="field"><input type="text" name="fact_region" placeholder="Département / Région" aria-label="Département / Région" autocomplete="address-level1"></div>
<div class="field"><input type="text" name="fact_cp" placeholder="Code postal" aria-label="Code postal" autocomplete="postal-code" required><span class="err">Ce champ est obligatoire.</span></div>
</div></div>
</div></fieldset>
<fieldset><legend>Choix du service</legend>
<div class="field"><span class="label">Quel service souhaitez-vous souscrire ? <span class="req">*</span></span>
<div class="products">
  <label class="product"><input type="radio" name="formule" value="societe" data-price="350.90" required><span><b>Comptabilité Sociétés</b><small>Abonnement mensuel pour la gestion comptable des sociétés.</small></span><strong>350,90 €</strong></label>
  <label class="product"><input type="radio" name="formule" value="independant" data-price="205.70"><span><b>Comptabilité Indépendants</b><small>Abonnement mensuel pour la gestion comptable des indépendants.</small></span><strong>205,70 €</strong></label>
  <label class="product"><input type="radio" name="formule" value="creation" data-price="3025.00"><span><b>Création d'entreprise</b><small>Service clé en main pour la création de votre entreprise. Paiement unique.</small></span><strong>3 025,00 €</strong></label>
</div><span class="err">Merci de choisir un service.</span></div>
<p class="total">Total (TTC) <strong data-total>0,00 €</strong></p>
</fieldset>
<div class="form-submit"><button class="btn btn-navy" type="submit">Souscrire et payer</button>
<p>Le paiement s'affiche à l'étape suivante.</p></div>
</form>"""

    cons_form = form_open("consultation", "/merci-consultation.html", "Réserver une consultation", ' data-pay="consultation" data-ok="Consultation réservée" data-ok-text="Nous vous confirmons votre rendez-vous par e-mail, avec le lien de visioconférence."') + f"""
<input type="hidden" name="reference_paiement">
<div class="fields">
{name_pair("Nom du client")}
{field("email", "Adresse email", "email", required=True, auto="email", placeholder="exemple@exemple.com")}
{field("telephone", "Numéro de téléphone", "tel", auto="tel")}
{field("societe", "Nom de votre société ou projet", full=True, auto="organization")}
{field("objet", "Objet de votre consultation", "textarea", required=True, full=True)}
</div>
<div class="products" style="margin:22px 0 4px"><div class="product is-fixed"><span><b>30 minutes</b><small>Consultation de 30 minutes — 50 € HT</small></span><strong>50,00 € HT</strong></div></div>
<p class="total">Total (TTC) <strong>60,50 €</strong></p>
<div class="fields" style="margin-top:18px">{slots("Choisissez votre créneau de rendez-vous", ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "14:00", "14:30", "15:00", "15:30", "16:00", "16:30", "17:00", "17:30"], duration=30)}</div>
<div class="form-submit" style="margin-top:24px"><button class="btn btn-teal" type="submit">Réserver et payer</button>
<p>Le paiement s'affiche à l'étape suivante.</p></div>
</form>"""

    page("tarifs", "Tarifs", "Comptabilité indépendants dès 170 € HTVA/mois, sociétés dès 290 € HTVA/mois, création d'entreprise 2 500 € HTVA, consultation 50 € HTVA.",
         banner("Nos tarifs de comptabilité et création", crumb="Tarifs", p="Des forfaits clairs et transparents pour une gestion simplifiée de votre entreprise.") +
         f"""<div class="plans">
{plan("consultation", "Consultation", "50 €", "HTVA", "30 minutes — vidéoconférence",
      ["Questions comptables et fiscales", "Conseils création d'entreprise", "Orientation statut juridique", "TVA, IPP, ISoc — vos questions", "Lien vidéoconférence envoyé sous 24 h"],
      '<a class="btn btn-teal btn-block" href="#form-consultation" data-open-modal="form-consultation">Réserver une consultation</a>')}
{plan("societes", "Comptabilité sociétés", "290 €", "HTVA /mois", "À partir de",
      ["Conseiller comptable dédié", "Encodage comptable complet", "Déclarations TVA périodiques", "Établissement des comptes annuels", "Déclaration impôt des sociétés (ISoc)", "Dépôt légal à la BNB"],
      rdv("Comptabilité sociétés") + integ("societe", "Confier ma comptabilité", "btn-navy"))}
{plan("independants", "Comptabilité indépendants", "170 €", "HTVA /mois", "À partir de",
      ["Conseiller dédié personnalisé", "Encodage des pièces comptables", "Déclarations TVA", "Déclaration impôt des personnes physiques (IPP)", "Suivi fiscal complet"],
      rdv("Comptabilité indépendants") + integ("independant", "Confier ma comptabilité", "btn-navy"))}
{plan("creation", "Création d'entreprise", "2 500 €", "HTVA", "Forfait unique",
      ["Entretien préalable stratégique", "Conseil au choix des statuts", "Élaboration du plan financier complet", "Frais de notaire inclus dans le forfait", "Réception et dépôt des statuts"],
      rdv("Création d'entreprise") + integ("creation", "Créer mon entreprise", "btn-teal"), highlight=True)}
</div>
<p class="small-note">Les forfaits « à partir de » sont confirmés dans votre lettre de mission, selon le volume de pièces et la complexité du dossier.</p>
<section class="steps-light" id="processus"><h2>Processus d'inscription</h2><div class="grid">
  <div><h3>1. Formulaire en ligne</h3><p>Choisissez votre forfait et complétez vos informations en quelques minutes.</p></div>
  <div><h3>2. Paiement sécurisé</h3><p>Réglez votre forfait directement après l'envoi du formulaire.</p></div>
  <div><h3>3. Lancement</h3><p>Votre dossier est ouvert et votre conseiller prend contact avec vous.</p></div>
</div></section>
{modal("form-integration", "Formulaire d'intégration et de commande de services", "Remplissez vos informations, choisissez votre forfait et procédez au paiement.", ins_form)}
{modal("form-consultation", "Réserver une consultation", "Remplissez le formulaire pour réserver votre consultation comptable en visioconférence.", jotform("263303976239060", "Réserver une consultation"))}""", active="tarifs", scripts=("https://cdn.jotfor.ms/s/umd/latest/for-form-embed-handler.js",))

    # ================================================================ TÉMOIGNAGES
    page("temoignages", "Témoignages", "Ce que les clients de ComptaPro disent de notre accompagnement comptable et fiscal.",
         banner("Ils nous font confiance", "Que vous soyez indépendant, profession libérale, dirigeant de PME ou créateur d'entreprise, nous nous adaptons à votre réalité.", crumb="Témoignages", compact=True) +
         f"""<!-- À VÉRIFIER : ne publier que des témoignages de clients réels, avec leur accord. -->
<div class="wrap">
  <div class="intro">
    <div><h2 style="font-size:34px">La diversité et la fidélité de nos clients</h2><p>La force de ComptaPro repose sur la <strong>diversité et la fidélité de nos clients</strong>. Chaque dossier est suivi par un conseiller qui connaît votre activité.</p></div>
    <div><img src="{img('temo_intro')}" alt="Une cliente de ComptaPro au travail"></div>
  </div>
  <div class="quotes">
    {quote("Ce qui fait la différence avec l'équipe de ComptaPro, c'est leur capacité à anticiper nos besoins. Ils ne se contentent pas d'encoder des chiffres, ils nous conseillent de manière proactive pour optimiser nos finances.", "Pierre Dubois", "p_pierre")}
    {quote("Trouver un comptable compétent est une chose, mais trouver un partenaire à l'écoute et réactif en est une autre. À chaque étape de nos investissements, ils ont su nous guider avec des conseils fiscaux pointus.", "Sophie Laurent", "p_sophie")}
  </div>
  <p class="motto"><strong>Plus qu'une expertise comptable,</strong><br>un véritable <strong>partenaire de votre réussite</strong></p>
  <div class="quotes" style="margin-bottom:80px">
    {quote("Dans notre secteur, nous n'avons pas une minute à perdre. ComptaPro a pris les choses en main avec une efficacité redoutable. Leurs délais sont toujours respectés, même en période de bilan.", "Antoine Moreau", "p_antoine")}
    {quote("Gérer ma société demande de l'énergie. Depuis que j'ai confié cette mission à ComptaPro, je peux me concentrer à 100 % sur mon métier. Ils traduisent le jargon fiscal en mots simples.", "Lucie Girard", "p_lucie")}
  </div>
</div>""", active="temoignages")

    # ================================================================ LOCALISATION
    page("localisation", "Localisation", "Bureau ComptaPro : Rue de la Laiterie 142 B, 1080 Bruxelles. Accès en métro (Beekkant) puis bus 88, arrêt Boechout.",
         banner("Venez nous rencontrer", "Notre bureau vous accueille à Bruxelles, uniquement sur rendez-vous.", crumb="Localisation", compact=True) +
         f"""<section class="section"><div class="wrap">
  <div class="loc-grid">
    <div class="card loc-info">
      <div class="address"><h2>Notre adresse</h2><p>{ADDRESS_1}<br>{ADDRESS_2}</p></div>
      <h2 style="font-size:20px">Transports en commun</h2>
      <ul class="transport">
        <li><span class="ico-box">{icon("map-pin")}</span><div><strong>En métro</strong><p>Ligne 2 ou 6 jusqu'à la station <em>Beekkant</em>, puis bus 88 direction Bockstael jusqu'à l'arrêt <em>Boechout</em>. La rue de la Laiterie est à 5 minutes à pied.</p></div></li>
        <li><span class="ico-box">{icon("clock")}</span><div><strong>En bus</strong><p>Bus 88, arrêt <em>Boechout</em>.</p></div></li>
        <li><span class="ico-box">{icon("calendar")}</span><div><strong>Accueil</strong><p>Uniquement sur rendez-vous.</p></div></li>
      </ul>
      <div class="loc-actions">
        <a class="btn btn-navy" href="{RDV}">Prendre rendez-vous</a>
        <a class="btn btn-outline" href="https://www.google.com/maps/dir/?api=1&destination=Rue+de+la+Laiterie+142,+1080+Bruxelles" target="_blank" rel="noopener">Calculer mon itinéraire</a>
      </div>
    </div>
    <figure class="loc-photo"><img src="{img('bureau')}" alt="Façade du bureau ComptaPro, rue de la Laiterie à Bruxelles"><figcaption>Notre bureau, rue de la Laiterie 142 B</figcaption></figure>
  </div>
  <div class="map-box" id="carte">
    <div class="map-consent">
      <span class="ico-box">{icon("map-pin")}</span>
      <h3>Carte interactive</h3>
      <p>La carte est fournie par Google Maps, qui peut déposer des cookies. Elle ne s'affiche qu'à votre demande.</p>
      <button type="button" class="btn btn-teal" data-load-map="https://www.google.com/maps?q=Rue+de+la+Laiterie+142,+1080+Bruxelles&amp;output=embed">Afficher la carte</button>
    </div>
  </div>
</div></section>""", active="localisation")

    # ================================================================ CONTACT
    page("contact", "Contact", "Contactez ComptaPro, expert-comptable à Bruxelles. Bureau exclusivement sur rendez-vous : info@comptapro.be.",
         banner("Exclusivement sur rendez-vous", "Pour assurer un suivi optimal de vos dossiers, notre bureau reçoit uniquement sur rendez-vous. Écrivez-nous : nous fixons une rencontre avec vous.", crumb="Contact", compact=True) +
         f"""<section class="section"><div class="wrap">
  <div class="contact-box">
    <div class="left">
      <span class="kicker">Nos coordonnées</span>
      <h2 style="font-size:30px">Prenons rendez-vous</h2>
      <p style="color:var(--muted);font-size:17px;margin-bottom:30px">Pour assurer le suivi optimal de vos dossiers, notre bureau reçoit <strong>uniquement sur rendez-vous</strong>. Merci de nous contacter au préalable.</p>
      <div class="mail"><span class="ico-box">{icon("mail")}</span><div><a href="mailto:{EMAIL}">{EMAIL}</a><br><small>Contact privilégié</small></div></div>
      <div class="mail"><span class="ico-box">{icon("map-pin")}</span><div><strong style="color:var(--navy)">{ADDRESS_1}</strong><br><small>{ADDRESS_2}, <a href="localisation.html">plan d'accès</a></small></div></div>
      <div class="btn-row" style="justify-content:flex-start">
        <a class="btn btn-navy" href="mailto:{EMAIL}?subject=Demande%20de%20rendez-vous">Envoyer un mail pour prendre RDV</a>
        <a class="btn btn-outline" href="{RDV}">Réserver en ligne</a>
      </div>
    </div>
    <div class="right">
      {video("contact.mp4", "contact-poster.jpg")}
      <p class="note"><strong>Disponibilité :</strong> nous répondons à vos demandes par e-mail dans les plus brefs délais pour fixer une rencontre.</p>
    </div>
  </div>
</div></section>
""", active="contact", cta=False)

    # ================================================================ LIENS UTILES
    links = [("Institut ITAA", "https://www.itaa.be/fr/accueil/", "l_itaa"),
             ("Moniteur belge", "https://www.ejustice.just.fgov.be/cgi/welcome.pl?language=fr", "l_moniteur"),
             ("Recherche BCE", "https://kbopub.economie.fgov.be/kbopub/zoeknummerform.html?lang=fr", "l_bce"),
             ("Intervat (TVA)", "https://finances.belgium.be/fr/E-services/Intervat", "l_intervat"),
             ("Horus Software", "https://www.horussoftware.be/", "l_horus"),
             ("Réunion Zoom", "https://zoom.us/fr", "l_zoom")]
    lhtml = "".join(f'<a class="link-card" href="{u}" target="_blank" rel="noopener"><img src="{img(k)}" alt=""><span>{t}</span></a>' for t, u, k in links)
    page("liens-utiles", "Liens utiles", "Accès directs vers les plateformes essentielles à la gestion de votre entreprise : ITAA, Moniteur belge, BCE, Intervat.",
         banner("Liens utiles", "Retrouvez ici les accès directs vers les plateformes essentielles à la gestion de votre entreprise.", compact=True) +
         f"""<section class="section"><div class="wrap" style="max-width:960px"><div class="card center">
  <div class="link-grid">{lhtml}</div>
</div></div></section>""", active="liens-utiles")

    # ================================================================ CONFIDENTIALITÉ
    # ================================================================ CONFIRMATIONS
    def thanks(slug, title, text, extra=""):
        page(slug, title, "Votre demande a bien été envoyée.",
             f"""<section class="section"><div class="wrap thanks">
  <div class="ok" aria-hidden="true">✓</div><h1>{title}</h1><p class="lede">{text}</p>{extra}
  <p style="margin-top:28px"><a class="btn btn-teal" href="index.html" target="_top">Retour à l'accueil</a></p>
<script>try {{ if (window.top !== window.self && window.top.location.host === window.location.host) window.top.location.replace(window.location.href); }} catch (e) {{}}</script>
</div></section>""", noindex=True, cta=False)
    thanks("merci", "Message envoyé", f"Merci, nous avons bien reçu votre demande. Nous vous répondons par e-mail dans les plus brefs délais.")
    thanks("merci-inscription", "Demande envoyée", "Merci pour votre confiance. Nous analysons votre demande et revenons vers vous avec votre lettre de mission à signer.")
    thanks("merci-consultation", "Votre consultation est réservée", "Dernière étape : réglez votre consultation pour confirmer le rendez-vous. Vous recevrez ensuite le lien Microsoft Teams par e-mail.",
           """<div class="info-box" style="text-align:left;margin-top:8px"><p style="margin:0 0 4px"><strong>Consultation de 30 minutes</strong></p><p style="margin:0 0 16px">50 € HTVA, soit <strong>60,50 € TVAC</strong>.</p>
<a class="btn btn-teal" id="pay-consult" href="https://payment-links.mollie.com/payment/zejU5WDJDmVwfxY9JgVtG" target="_top" rel="noopener">Payer ma consultation via Bancontact</a></div>
<script>
/* Ouverte dans la fenêtre du site (formulaire Jotform intégré) : afficher la page en entier */
try { if (window.top !== window.self && window.top.location.host === window.location.host) window.top.location.replace(window.location.href); } catch (e) {}
try { var l = window.COMPTAPRO && window.COMPTAPRO.paiement.consultation.lien; if (l) document.getElementById("pay-consult").href = l; } catch (e) {}
</script>""")
    thanks("merci-domiciliation", "Demande de domiciliation envoyée", "Merci. Nous revenons vers vous par e-mail avec votre contrat et les informations de paiement.")
    thanks("merci-paiement", "Merci pour votre paiement", "Nous nous occupons du reste. Vous recevrez très bientôt un e-mail de notre part.",
           f"""<div class="info-box" style="text-align:left;margin-top:8px">Votre paiement n'a pas abouti ou vous l'avez annulé ? Vous pouvez réessayer depuis la page précédente, ou nous écrire à <a href="mailto:{EMAIL}">{EMAIL}</a>.</div>""")
    page("404", "Page introuvable", "Cette page n'existe pas.",
         """<section class="section"><div class="wrap thanks"><h1>Cette page n'existe pas ou a été déplacée</h1>
<p class="lede">Le site a été renouvelé. Retrouvez ce que vous cherchez depuis l'accueil.</p>
<p><a class="btn btn-teal" href="/">Retour à l'accueil</a></p></div></section>""", noindex=True, cta=False)

    # ================================================================ NETLIFY + SEO
    (DIST / "netlify.toml").write_text("""# Configuration Netlify pour comptapro.be
[build]
  publish = "."

# Anciennes adresses WordPress -> nouvelles pages (garde le référencement)
[[redirects]]
  from = "/domiciliation-services/*"
  to = "/domiciliation"
  status = 301
  force = true
[[redirects]]
  from = "/contact-2/*"
  to = "/contact"
  status = 301
  force = true
[[redirects]]
  from = "/localisation-2/*"
  to = "/localisation"
  status = 301
  force = true
[[redirects]]
  from = "/privee-2/*"
  to = "/"
  status = 301
  force = true
[[redirects]]
  from = "/wp-admin/*"
  to = "/"
  status = 301
  force = true
[[redirects]]
  from = "/wp-login.php"
  to = "/"
  status = 301
  force = true

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    Strict-Transport-Security = "max-age=31536000"
""", encoding="utf-8")
    # Formats lus par Netlify Drop (glisser-déposer)
    (DIST / "_redirects").write_text(f"""/domiciliation-services/*  /domiciliation  301!
/contact-2/*  /contact  301!
/localisation-2/*  /localisation  301!
/privee-2/*  /  301!
/privee  /  301!
/privee.html  /  301!
/confidentialite  /  301!
/inscription  /tarifs  301!
/inscription.html  /tarifs  301!
/consultation  /tarifs  301!
/consultation.html  /tarifs  301!
/confidentialite.html  /  301!
/wp-admin/*  /  301!
/wp-login.php  /  301!
{"/agenda.ics  " + AGENDA_ICS + "  200!" if AGENDA_ICS else ""}
/page-daccueil/*  /  301!
""", encoding="utf-8")
    (DIST / "_headers").write_text("""/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Strict-Transport-Security: max-age=31536000
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
""", encoding="utf-8")
    public = ["", "nos-services", "domiciliation", "tarifs", "temoignages", "localisation", "contact", "liens-utiles"]
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in public) + "</urlset>", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nDisallow: /merci\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    # Liste des images à sauvegarder localement
    (ROOT / "images-a-sauvegarder.txt").write_text("\n".join(IMAGES.values()) + "\n", encoding="utf-8")

if __name__ == "__main__":
    build()
    print("OK", len(list(DIST.glob("*.html"))), "pages")
