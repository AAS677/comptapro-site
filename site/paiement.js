/* Paiement : QR code bancaire (norme EPC/SEPA, lisible par les applis bancaires belges),
   communication structurée belge et lien Bancontact optionnel. */
(function () {
  "use strict";

  function pad(n, l) { n = String(n); while (n.length < l) n = "0" + n; return n; }

  /* Communication structurée belge +++123/4567/89012+++ (10 chiffres + modulo 97) */
  function communicationStructuree() {
    var d = new Date();
    var base = pad(d.getFullYear() % 100, 2) + pad(d.getMonth() + 1, 2) + pad(d.getDate(), 2) +
               pad(Math.floor(Math.random() * 10000), 4);
    var mod = Number(base) % 97;
    var check = pad(mod === 0 ? 97 : mod, 2);
    var s = base + check;
    return "+++" + s.slice(0, 3) + "/" + s.slice(3, 7) + "/" + s.slice(7) + "+++";
  }

  function euros(m) {
    return m.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " €";
  }

  function qrSvg(montant, communication) {
    var cfg = window.COMPTAPRO;
    var payload = ["BCD", "002", "1", "SCT", "", cfg.beneficiaire, cfg.iban.replace(/\s/g, ""),
                   "EUR" + montant.toFixed(2), "", "", communication].join("\n");
    var qr = window.qrcode(0, "M");
    qr.addData(payload, "Byte");
    qr.make();
    return qr.createSvgTag({ cellSize: 4, margin: 4, scalable: true });
  }

  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

  /* Construit le bloc de paiement. opts : {cle, reference, titre, pdfUrl, pdfNom} */
  function render(container, opts) {
    var cfg = window.COMPTAPRO || {};
    var p = opts.cle && cfg.paiement ? cfg.paiement[opts.cle] : undefined;
    var html = '<div class="pay-done"><span class="ok" aria-hidden="true">✓</span><div><h2>' + esc(opts.titre) + '</h2>' +
               '<p>' + esc(opts.texte || "Votre demande a bien été transmise à ComptaPro. Une confirmation vous est envoyée par e-mail.") + '</p></div></div>';
    if (opts.pdfUrl) {
      html += '<p class="pay-pdf"><a class="btn btn-outline" href="' + opts.pdfUrl + '" download="' + esc(opts.pdfNom) + '">Télécharger mon contrat signé (PDF)</a></p>';
    }
    if (p && p.montant) {
      var ref = opts.reference;
      html += '<section class="pay-box" aria-labelledby="pay-title">' +
        '<h3 id="pay-title">Paiement</h3>' +
        '<p class="pay-amount">' + euros(p.montant) + '</p>' +
        '<p class="pay-label">' + esc(p.libelle) + '</p>' +
        (p.lien ? '<p><a class="btn btn-teal" href="' + p.lien + '" target="_blank" rel="noopener">Payer maintenant via Bancontact</a></p><p class="pay-or">ou par virement :</p>' : '') +
        '<div class="pay-grid">' +
          '<div class="pay-qr">' + qrSvg(p.montant, ref) + '<p>Scannez avec votre application bancaire</p></div>' +
          '<dl class="pay-details">' +
            '<div><dt>Bénéficiaire</dt><dd>' + esc(cfg.beneficiaire) + '</dd></div>' +
            '<div><dt>IBAN</dt><dd><span class="copy">' + esc(cfg.iban) + '</span></dd></div>' +
            '<div><dt>Montant</dt><dd>' + euros(p.montant) + '</dd></div>' +
            '<div><dt>Communication</dt><dd><strong class="copy">' + esc(ref) + '</strong></dd></div>' +
          '</dl>' +
        '</div>' +
        '<p class="pay-note">Indiquez exactement cette communication : elle nous permet d\'associer votre paiement à votre dossier. Votre dossier est activé dès réception du paiement.</p>' +
      '</section>';
    } else if (p === null) {
      html += '<div class="info-box">Aucun paiement à ce stade : le montant de votre forfait est fixé dans la lettre de mission que nous vous envoyons.</div>';
    }
    container.innerHTML = html;
    container.classList.remove("hidden");
    container.setAttribute("tabindex", "-1");
    container.focus();
    container.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  window.CPPaiement = { communicationStructuree: communicationStructuree, render: render, euros: euros };
})();
