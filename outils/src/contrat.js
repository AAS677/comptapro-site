/* Contrat en ligne : étapes, aperçu du contrat rempli, signature, PDF signé. */
(function () {
  "use strict";
  var form = document.querySelector("form[data-contrat]");
  if (!form) return;
  var C = window.CONTRAT_DOMICILIATION;
  var steps = Array.prototype.slice.call(form.querySelectorAll("[data-step]"));
  var progress = document.querySelectorAll(".progress li");
  var current = 0;

  /* ---------------- Valeurs du formulaire ---------------- */
  function val(name) {
    var el = form.querySelector('[name="' + name + '"]:checked') || form.querySelector('[name="' + name + '"]');
    if (!el) return "";
    if ((el.type === "radio" || el.type === "checkbox") && !el.checked) return "";
    return (el.value || "").trim();
  }
  function today() {
    var d = new Date();
    return ("0" + d.getDate()).slice(-2) + "/" + ("0" + (d.getMonth() + 1)).slice(-2) + "/" + d.getFullYear();
  }
  function frDate(iso) {
    if (!iso) return "";
    var p = iso.split("-");
    return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso;
  }
  function firstOfNextMonth(iso) {
    var d = iso ? new Date(iso + "T00:00:00") : new Date();
    var n = new Date(d.getFullYear(), d.getMonth() + 1, 1);
    return ("0" + n.getDate()).slice(-2) + "/" + ("0" + (n.getMonth() + 1)).slice(-2) + "/" + n.getFullYear();
  }
  function data() {
    var adresseSiege = val("adresse_siege");
    return {
      societe: val("societe"), adresse_siege: adresseSiege, tva: val("numero_entreprise") || "en cours d'attribution",
      prenom: val("prenom"), nom: val("nom"), fonction: "Administrateur",
      siege_exploitation: val("siege_exploitation"), date_effet: frDate(val("date_effet")),
      date_signature: today(), date_premier_virement: firstOfNextMonth(val("date_effet")),
      adresse_privee: val("adresse_privee"),
      justificatif_adresse: Array.prototype.map.call(form.querySelectorAll('input[name="justificatif_adresse"]:checked'), function (c) { return c.value; }).join(" ; ") || "—",
      email: val("email"), telephone: val("telephone"), tel_fixe: val("tel_fixe") || "—",
      ubo: val("ubo"), comptable_nom: val("comptable_nom") || "—", comptable_adresse: val("comptable_adresse") || "—",
      banque_nom: val("banque_nom") || "—", banque_adresse: val("banque_adresse") || "—", banque_compte: val("banque_compte") || "—",
      banque_contact: val("banque_contact") || "—", banque_contact_email: val("banque_contact_email") || "—", ubo_txt: val("ubo") || "—",
      notaire_nom: val("notaire_nom") || "—", notaire_adresse: val("notaire_adresse") || "—",
      activite: val("activite"),
      mandataires: val("mandataires") || "Aucune", adresse_factures: val("adresse_factures") || "Identique au siège social."
    };
  }
  function fill(text, d) {
    return text.replace(/\{\{(\w+)\}\}/g, function (_, k) { return d[k] ? d[k] : "………………"; });
  }

  /* ---------------- Aperçu HTML du contrat ---------------- */
  function esc(s) { var x = document.createElement("div"); x.textContent = s; return x.innerHTML; }
  function renderPreview() {
    var d = data();
    var out = '<h3 class="c-title">' + C.titre + '</h3><p class="c-sub">' + C.sousTitre + "</p>";
    var inList = false;
    C.blocs.forEach(function (b) {
      if (b.t !== "li" && inList) { out += "</ul>"; inList = false; }
      if (b.t === "li") { if (!inList) { out += "<ul>"; inList = true; } out += "<li>" + esc(fill(b.x, d)) + "</li>"; }
      else if (b.t === "h") out += "<h4>" + esc(b.x) + "</h4>";
      else if (b.t === "title") out += '<h4 class="c-annexe">' + esc(b.x) + "</h4>";
      else if (b.t === "u") out += '<p class="c-u">' + esc(b.x) + "</p>";
      else if (b.t === "b") out += "<p><strong>" + esc(fill(b.x, d)) + "</strong></p>";
      else if (b.t === "p") out += "<p>" + esc(fill(b.x, d)) + "</p>";
      else if (b.t === "table") {
        out += '<table class="c-table"><tbody>' + b.rows.map(function (r) {
          return "<tr><td>" + esc(r[0]) + "</td><td>" + esc(r[1]) + "</td><td>" + esc(r[2]) + "</td></tr>";
        }).join("") + "</tbody></table>";
      }
      else if (b.t === "sign" || b.t === "signClient") out += '<p class="c-sign">[ Signature du Client à l\'étape suivante ]</p>';
    });
    if (inList) out += "</ul>";
    document.getElementById("contrat-texte").innerHTML = out;
  }

  /* ---------------- Navigation par étapes ---------------- */
  function validateStep(i) {
    var ok = true;
    var step = steps[i];
    step.querySelectorAll(".field, .check").forEach(function (f) { f.classList.remove("invalid"); });
    step.querySelectorAll("[required]").forEach(function (input) {
      if (input.closest(".hidden")) return;
      var wrap = input.closest(".field") || input.closest(".check");
      var good;
      if (input.type === "checkbox") good = input.checked;
      else if (input.type === "radio") good = !!form.querySelector('input[name="' + input.name + '"]:checked');
      else good = input.value.trim() !== "";
      if (good && input.type === "email") good = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(input.value.trim());
      if (good && input.dataset.match) good = input.value.trim().toLowerCase().replace(/\s+/g, " ") === input.dataset.match;
      if (!good) { ok = false; if (wrap) wrap.classList.add("invalid"); }
    });
    if (step.contains(pad.canvas) && !pad.signed) { ok = false; document.getElementById("sig-field").classList.add("invalid"); }
    var alert = step.querySelector(".form-alert");
    if (alert) alert.classList.toggle("show", !ok);
    if (!ok) {
      var first = step.querySelector(".invalid input, .invalid select, .invalid textarea, .invalid canvas");
      if (first) first.focus();
    }
    return ok;
  }
  function show(i) {
    steps.forEach(function (s, k) { s.classList.toggle("hidden", k !== i); });
    progress.forEach(function (li, k) {
      li.classList.toggle("done", k < i);
      if (k === i) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    current = i;
    if (i === 1) renderPreview();
    if (i === 2) pad.resize();
    var mb = form.closest(".modal-body");
    if (mb) mb.scrollTo({ top: 0, behavior: "smooth" }); else form.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  form.querySelectorAll("[data-next]").forEach(function (b) {
    b.addEventListener("click", function () { if (validateStep(current)) show(current + 1); });
  });
  form.querySelectorAll("[data-prev]").forEach(function (b) {
    b.addEventListener("click", function () { show(current - 1); });
  });

  /* ---------------- Signature ---------------- */
  var pad = (function () {
    var canvas = document.getElementById("signature");
    var ctx = canvas.getContext("2d");
    var drawing = false, last = null, api = { canvas: canvas, signed: false };
    function pos(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    api.resize = function () {
      var ratio = Math.max(window.devicePixelRatio || 1, 1);
      var w = canvas.offsetWidth, h = canvas.offsetHeight;
      if (!w) return;
      canvas.width = w * ratio; canvas.height = h * ratio;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      ctx.lineWidth = 2.4; ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.strokeStyle = "#071a3a";
      api.signed = false;
    };
    api.clear = function () { ctx.clearRect(0, 0, canvas.width, canvas.height); api.signed = false; };
    canvas.addEventListener("pointerdown", function (e) { drawing = true; last = pos(e); canvas.setPointerCapture(e.pointerId); e.preventDefault(); });
    canvas.addEventListener("pointermove", function (e) {
      if (!drawing) return;
      var p = pos(e);
      ctx.beginPath(); ctx.moveTo(last.x, last.y); ctx.lineTo(p.x, p.y); ctx.stroke();
      last = p; api.signed = true;
      document.getElementById("sig-field").classList.remove("invalid");
    });
    ["pointerup", "pointercancel", "pointerleave"].forEach(function (t) { canvas.addEventListener(t, function () { drawing = false; }); });
    document.getElementById("sig-clear").addEventListener("click", api.clear);
    return api;
  })();

  /* ---------------- PDF signé ---------------- */
  function buildPdf() {
    var jsPDF = window.jspdf.jsPDF;
    var doc = new jsPDF({ unit: "mm", format: "a4" });
    var d = data();
    var sig = pad.canvas.toDataURL("image/png");
    var W = 210, M = 20, y = 0, maxW = W - 2 * M;
    var stamp = new Date().toLocaleString("fr-BE");

    function newPage() { doc.addPage(); y = M; }
    function need(h) { if (y + h > 280) newPage(); }
    function text(t, size, style, gap) {
      doc.setFont("helvetica", style || "normal"); doc.setFontSize(size || 10);
      var lines = doc.splitTextToSize(t, maxW);
      var lh = (size || 10) * 0.45;
      lines.forEach(function (l) { need(lh); doc.text(l, M, y); y += lh; });
      y += gap === undefined ? 2.2 : gap;
    }
    function signBlock(clientOnly) {
      need(46);
      var h = 42, half = maxW / 2;
      doc.setDrawColor(0); doc.setLineWidth(0.2);
      if (!clientOnly) {
        doc.rect(M, y, half, h); doc.rect(M + half, y, half, h);
        doc.setFont("helvetica", "normal"); doc.setFontSize(9.5);
        doc.text("Pour COMPTAPRO", M + 3, y + 6);
        doc.text("Signature :", M + 3, y + 12);
        doc.text("Nom : BEN KOUIDER DRISS", M + 3, y + 32);
        doc.text("Fonction : Administrateur", M + 3, y + 38);
      }
      var x = clientOnly ? M : M + half;
      if (clientOnly) doc.rect(M, y, half, h);
      doc.setFont("helvetica", "normal"); doc.setFontSize(9.5);
      doc.text("Pour le Client", x + 3, y + 6);
      doc.text("Signature :", x + 3, y + 12);
      doc.addImage(sig, "PNG", x + 22, y + 9, 55, 18, "signature", "FAST");
      doc.text("Nom : " + d.prenom + " " + d.nom, x + 3, y + 32);
      doc.text("Fonction : " + d.fonction, x + 3, y + 38);
      y += h + 3;
      doc.setFontSize(8.5); doc.setTextColor(80);
      doc.text("Signé électroniquement le " + stamp, M, y);
      doc.setTextColor(0);
      y += 7;
    }

    y = M + 4;
    doc.setFont("helvetica", "bold"); doc.setFontSize(16);
    doc.text(C.titre, W / 2, y, { align: "center" }); y += 6;
    doc.setFontSize(10); doc.text(C.sousTitre, W / 2, y, { align: "center" }); y += 10;

    var listMode = false;
    C.blocs.forEach(function (b) {
      if (b.t === "pb") { newPage(); return; }
      if (b.t === "title") { y += 2; doc.setFont("helvetica", "bold"); doc.setFontSize(12);
        doc.splitTextToSize(b.x, maxW).forEach(function (l) { need(6); doc.text(l, W / 2, y, { align: "center" }); y += 5.5; }); y += 4; return; }
      if (b.t === "h") { y += 2; need(14); text(b.x, 11, "bold", 1.5); return; }
      if (b.t === "u") { y += 1; text(b.x, 10, "bold", 1.5); return; }
      if (b.t === "b") { text(fill(b.x, d), 10, "bold"); return; }
      if (b.t === "p") { text(fill(b.x, d), 10, "normal"); return; }
      if (b.t === "li") {
        doc.setFont("helvetica", "normal"); doc.setFontSize(10);
        var lines = doc.splitTextToSize(fill(b.x, d), maxW - 7);
        lines.forEach(function (l, k) { need(4.5); if (k === 0) doc.text("•", M + 2, y); doc.text(l, M + 7, y); y += 4.5; });
        y += 1.2; return;
      }
      if (b.t === "table") {
        doc.setFontSize(8.5);
        var cw = [42, 92, 36];
        b.rows.forEach(function (r) {
          var cells = r.map(function (c, k) { return doc.splitTextToSize(c, cw[k] - 3); });
          var h = Math.max.apply(null, cells.map(function (c) { return c.length; })) * 3.8 + 2.2;
          need(h);
          var x = M;
          cells.forEach(function (c, k) {
            doc.rect(x, y, cw[k], h);
            doc.setFont("helvetica", k === 0 ? "bold" : "normal");
            doc.text(c, x + 1.5, y + 4);
            x += cw[k];
          });
          y += h;
        });
        y += 4; return;
      }
      if (b.t === "sign") { y += 3; signBlock(false); return; }
      if (b.t === "signClient") { y += 3; signBlock(true); return; }
    });

    var n = doc.getNumberOfPages();
    for (var i = 1; i <= n; i++) {
      doc.setPage(i); doc.setFont("helvetica", "normal"); doc.setFontSize(8); doc.setTextColor(110);
      doc.text("Convention de domiciliation COMPTAPRO — " + d.societe + " — Page " + i + " sur " + n, W / 2, 290, { align: "center" });
      doc.setTextColor(0);
    }
    return doc.output("blob");
  }

  /* ---------------- Envoi ---------------- */
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!validateStep(current)) return;
    var btn = form.querySelector('button[type="submit"]');
    btn.disabled = true; btn.textContent = "Envoi en cours…";

    var ref = window.CPPaiement.communicationStructuree();
    form.querySelector('[name="reference_paiement"]').value = ref;
    form.querySelector('[name="date_signature"]').value = new Date().toISOString();

    var blob, nomPdf = "Convention_domiciliation_" + (val("societe") || "client").replace(/[^\w-]+/g, "_") + ".pdf";
    try { blob = buildPdf(); } catch (err) { blob = null; }
    var fd = new FormData(form);
    fd.delete("contrat_pdf");
    if (blob) fd.append("contrat_pdf", new File([blob], nomPdf, { type: "application/pdf" }));
    var pdfUrl = blob ? URL.createObjectURL(blob) : null;

    fetch("/envoi.php", { method: "POST", body: fd })
      .then(function (r) { if (!r.ok) throw new Error(r.status); })
      .then(function () {
        form.classList.add("hidden");
        (form.closest(".modal-body") || document).querySelector(".progress").classList.add("all-done");
        window.CPPaiement.render(document.getElementById("paiement"), {
          cle: "domiciliation", reference: ref, titre: "Contrat signé et envoyé", pdfUrl: pdfUrl, pdfNom: nomPdf
        });
      })
      .catch(function () {
        btn.disabled = false; btn.textContent = "Signer et envoyer le contrat";
        var a = steps[current].querySelector(".form-alert");
        a.innerHTML = "L'envoi n'a pas abouti. Vérifiez votre connexion et réessayez. Si le problème persiste, " +
          (pdfUrl ? '<a href="' + pdfUrl + '" download="' + nomPdf + '">téléchargez votre contrat signé</a> et ' : "") +
          'envoyez-le à <a href="mailto:info@comptapro.be">info@comptapro.be</a>.';
        a.classList.add("show");
      });
  });
})();
