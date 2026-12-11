<?php
/* =====================================================================
   COMPTAPRO – réception des formulaires du site (hébergement OVH)
   ---------------------------------------------------------------------
   - Envoie chaque demande à ComptaPro (DESTINATAIRE) avec toutes les
     données saisies et, pour la domiciliation, le contrat signé en PDF.
   - Envoie au client un court e-mail « Nous avons bien reçu votre
     demande » (avec son contrat signé en pièce jointe pour la domiciliation).
   Aucune donnée n'est enregistrée sur le serveur.
   ===================================================================== */

const DESTINATAIRE = 'info@comptapro.be';
const EXPEDITEUR   = 'info@comptapro.be';   // adresse du domaine comptapro.be
const NOM_EXP      = 'ComptaPro';
const PDF_MAX      = 5 * 1024 * 1024;       // 5 Mo
date_default_timezone_set('Europe/Brussels');

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function fin($code, $msg) { http_response_code($code); echo json_encode(['ok' => $code === 200, 'message' => $msg]); exit; }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') fin(405, 'Méthode non autorisée');

/* Uniquement depuis le site lui-même */
$origine = $_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? '');
$hoteOrigine = strtolower((string)parse_url($origine, PHP_URL_HOST));
$hoteSite    = strtolower(preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''));
if ($origine !== '' && $hoteOrigine !== $hoteSite && !preg_match('/^(www\.)?comptapro\.be$/', $hoteOrigine)) fin(403, 'Origine refusée');

/* Piège à robots : champ invisible qui doit rester vide */
if (!empty($_POST['adresse_web'])) fin(200, 'OK');

$formulaires = [
  'rendez-vous'   => ['titre' => 'Demande de rendez-vous',          'client' => 'demande de rendez-vous'],
  'inscription'   => ['titre' => "Formulaire d'intégration et de commande", 'client' => 'commande de services'],
  'domiciliation' => ['titre' => 'Convention de domiciliation signée', 'client' => 'convention de domiciliation'],
];
$form = $_POST['form-name'] ?? '';
if (!isset($formulaires[$form])) fin(400, 'Formulaire inconnu');

function propre($v, $max = 2000) {
  if (is_array($v)) $v = implode(', ', $v);
  $v = trim(str_replace("\0", '', (string)$v));
  return mb_substr($v, 0, $max, 'UTF-8');
}
function entete($v) { return trim(preg_replace('/[\r\n]+/', ' ', $v)); }
function sujet($s) { return '=?UTF-8?B?' . base64_encode($s) . '?='; }

$email = filter_var(propre($_POST['email'] ?? '', 254), FILTER_VALIDATE_EMAIL);
if (!$email) fin(400, 'Adresse e-mail invalide');
$email = entete($email);

$prenom  = entete(propre($_POST['prenom'] ?? '', 100));
$nom     = entete(propre($_POST['nom'] ?? '', 100));
$societe = entete(propre($_POST['societe'] ?? '', 150));
$client  = trim("$prenom $nom") ?: ($societe ?: '');

/* Récapitulatif de toutes les données saisies (champs techniques exclus) */
$exclus = ['form-name', 'adresse_web', 'g-recaptcha-response'];
$lignes = [];
foreach ($_POST as $k => $v) {
  if (in_array($k, $exclus, true)) continue;
  $v = propre($v);
  if ($v === '') continue;
  $lignes[] = str_pad(str_replace('_', ' ', propre($k, 60)), 28) . ' : ' . $v;
}
$recap = implode("\n", $lignes);

/* Contrat signé (domiciliation) */
$pdf = null;
if ($form === 'domiciliation' && isset($_FILES['contrat_pdf']) && $_FILES['contrat_pdf']['error'] === UPLOAD_ERR_OK) {
  $f = $_FILES['contrat_pdf'];
  $contenu = file_get_contents($f['tmp_name']);
  if ($f['size'] <= PDF_MAX && substr($contenu, 0, 5) === '%PDF-') {
    $nomPdf = preg_replace('/[^\w.-]+/', '_', basename($f['name'])) ?: 'Convention_domiciliation.pdf';
    if (!preg_match('/\.pdf$/i', $nomPdf)) $nomPdf .= '.pdf';
    $pdf = ['nom' => $nomPdf, 'data' => $contenu];
  }
}

function envoyer($a, $objet, $texte, $repondreA, $pdf = null) {
  $limite = 'cp_' . bin2hex(random_bytes(12));
  $h  = 'From: ' . sujet(NOM_EXP) . ' <' . EXPEDITEUR . ">\r\n";
  $h .= 'Reply-To: ' . $repondreA . "\r\n";
  $h .= "MIME-Version: 1.0\r\n";
  if ($pdf) {
    $h .= "Content-Type: multipart/mixed; boundary=\"$limite\"\r\n";
    $corps  = "--$limite\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n";
    $corps .= chunk_split(base64_encode($texte)) . "\r\n";
    $corps .= "--$limite\r\nContent-Type: application/pdf; name=\"{$pdf['nom']}\"\r\nContent-Transfer-Encoding: base64\r\n";
    $corps .= "Content-Disposition: attachment; filename=\"{$pdf['nom']}\"\r\n\r\n";
    $corps .= chunk_split(base64_encode($pdf['data'])) . "\r\n--$limite--";
  } else {
    $h .= "Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n";
    $corps = chunk_split(base64_encode($texte));
  }
  return mail($a, sujet($objet), $corps, $h, '-f' . EXPEDITEUR);
}

$f = $formulaires[$form];
$date = date('d/m/Y H:i');

/* 1) E-mail à ComptaPro */
$objetInterne = $f['titre'] . ' – ' . ($societe ?: $client);
$texteInterne = $f['titre'] . " reçue via comptapro.be le $date\n\n$recap\n\n"
  . ($form === 'domiciliation' ? ($pdf ? "Le contrat signé est joint à cet e-mail.\n" : "ATTENTION : le contrat PDF n'a pas été reçu.\n") : '')
  . "Répondre à cet e-mail écrit directement au client.\n";
if (!envoyer(DESTINATAIRE, $objetInterne, $texteInterne, $email, $pdf)) fin(500, "L'envoi a échoué");

/* 2) Confirmation au client (texte fixe, sans reprise des données sensibles) */
$texteClient = "Bonjour" . ($client !== "" ? " $client" : "") . ",\n\n"
  . "Nous vous confirmons la bonne réception de votre {$f['client']}, envoyée le $date via notre site.\n"
  . ($form === 'domiciliation' && $pdf ? "Vous trouverez en pièce jointe une copie de votre convention signée.\n" : '')
  . "Notre équipe l'examine et reviendra vers vous par e-mail dans les meilleurs délais.\n\n"
  . "Pour toute question, il vous suffit de répondre à cet e-mail.\n\n"
  . "Bien cordialement,\n\nL'équipe ComptaPro\nRue de la Laiterie 142 B, boîte 20 – 1080 Bruxelles\n" . DESTINATAIRE . "\nhttps://comptapro.be\n";
envoyer($email, 'ComptaPro – Nous avons bien reçu votre ' . $f['client'], $texteClient, DESTINATAIRE, $form === 'domiciliation' ? $pdf : null);

fin(200, 'OK');
