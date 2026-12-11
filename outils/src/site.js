(function () {
  "use strict";

  /* Menu mobile */
  var burger = document.querySelector(".burger");
  var mnav = document.getElementById("mobile-nav");
  if (burger && mnav) {
    burger.addEventListener("click", function () {
      var open = mnav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      burger.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && mnav.classList.contains("open")) { mnav.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); burger.focus(); }
    });
  }


  /* Fenêtre (pop-up) : data-open-modal="id" */
  var lastFocus = null;
  function openModal(id) {
    var m = document.getElementById(id);
    if (!m) return;
    lastFocus = document.activeElement;
    m.hidden = false;
    document.body.classList.add("modal-open");
    var first = m.querySelector("input, select, textarea, button");
    if (first) setTimeout(function () { first.focus(); }, 30);
    if (location.hash !== "#" + id) history.replaceState(null, "", "#" + id);
  }
  function closeModal(m) {
    m.hidden = true;
    document.body.classList.remove("modal-open");
    history.replaceState(null, "", location.pathname + location.search);
    if (lastFocus) lastFocus.focus();
  }
  function preset(m, spec) {
    if (!spec) return;
    var i = spec.indexOf("="), name = spec.slice(0, i), value = spec.slice(i + 1);
    var radio = m.querySelector('input[type=radio][name="' + name + '"][value="' + value + '"]');
    var el = radio || m.querySelector('[name="' + name + '"]');
    if (!el) return;
    if (radio) radio.checked = true; else el.value = value;
    el.dispatchEvent(new Event("change", { bubbles: true }));
  }
  document.querySelectorAll("[data-open-modal]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.preventDefault();
      if (mnav) { mnav.classList.remove("open"); if (burger) burger.setAttribute("aria-expanded", "false"); }
      var m = document.getElementById(b.getAttribute("data-open-modal"));
      if (m) { var svc = m.querySelector('input[name="service"]'); if (svc) svc.value = ""; preset(m, b.getAttribute("data-preset")); }
      openModal(b.getAttribute("data-open-modal"));
    });
  });
  document.querySelectorAll(".modal").forEach(function (m) {
    m.querySelectorAll("[data-close-modal]").forEach(function (c) { c.addEventListener("click", function () { closeModal(m); }); });
    m.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { closeModal(m); return; }
      if (e.key !== "Tab") return;
      var f = Array.prototype.filter.call(m.querySelectorAll("a[href], button:not([disabled]), input:not([type=hidden]):not([disabled]), select, textarea, canvas[tabindex], [tabindex='0']"),
        function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
  });
  function fromHash() { if (location.hash && /^#[\w-]+$/.test(location.hash) && document.querySelector(location.hash + ".modal")) openModal(location.hash.slice(1)); }
  fromHash();
  window.addEventListener("hashchange", fromHash);

  /* Carte Google Maps chargée à la demande (pas de cookies sans action du visiteur) */
  document.querySelectorAll("[data-load-map]").forEach(function (b) {
    b.addEventListener("click", function () {
      var box = b.closest(".map-box");
      box.innerHTML = '<iframe title="Carte : Rue de la Laiterie 142, 1080 Bruxelles" src="' + b.getAttribute("data-load-map") +
        '" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>';
    });
  });

  /* Apparition douce des blocs au défilement */
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var targets = document.querySelectorAll(".svc-card, .why-item, .process li, .price-teaser a, .quote, .plan, .split .txt, .trust-strip div, .loc-photo, .link-card");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    targets.forEach(function (t, i) {
      t.classList.add("reveal");
      t.style.transitionDelay = (i % 4) * 70 + "ms";
      io.observe(t);
    });
  }

  /* Total TTC du service choisi */
  function euro(n) { return n.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " €"; }
  document.querySelectorAll("[data-total]").forEach(function (out) {
    var form = out.closest("form");
    form.addEventListener("change", function () {
      var c = form.querySelector("input[data-price]:checked");
      out.textContent = euro(c ? Number(c.getAttribute("data-price")) : 0);
    });
  });

  /* Rendez-vous : à partir d'aujourd'hui, du lundi au vendredi */
  var now = new Date();
  var todayIso = now.getFullYear() + "-" + ("0" + (now.getMonth() + 1)).slice(-2) + "-" + ("0" + now.getDate()).slice(-2);
  document.querySelectorAll("input[data-workday]").forEach(function (d) { d.min = todayIso; });
  function workdayOk(v) {
    if (!v || v < todayIso) return false;
    var day = new Date(v + "T12:00:00").getDay();
    return day !== 0 && day !== 6;
  }

  /* Champs conditionnels : data-show-when="nomDuChamp=valeur" */
  function refreshConditionals(form) {
    form.querySelectorAll("[data-show-when]").forEach(function (block) {
      var rule = block.getAttribute("data-show-when").split("=");
      var field = form.querySelector('[name="' + rule[0] + '"]:checked') || form.querySelector('select[name="' + rule[0] + '"]');
      var value = field ? field.value : "";
      var wanted = rule[1].split("|");
      var visible = wanted.indexOf(value) !== -1;
      block.classList.toggle("hidden", !visible);
    });
  }

  /* Validation en français, avant l'envoi à Netlify */
  function validate(form) {
    var ok = true;
    form.querySelectorAll(".field, .check").forEach(function (f) { f.classList.remove("invalid"); });
    form.querySelectorAll("[required]").forEach(function (input) {
      if (input.closest(".hidden")) return;
      var wrap = input.closest(".field") || input.closest(".check");
      var valid = input.type === "checkbox" ? input.checked : input.value.trim() !== "";
      if (valid && input.type === "email") valid = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(input.value.trim());
      if (valid && input.type === "radio") valid = !!form.querySelector('input[name="' + input.name + '"]:checked');
      if (valid && input.hasAttribute("data-workday")) valid = workdayOk(input.value);
      if (!valid) {
        ok = false;
        if (wrap) wrap.classList.add("invalid");
        else {
          var group = input.closest("fieldset");
          if (group) group.querySelector(".err") && (group.querySelector(".err").style.display = "block");
        }
      }
    });
    return ok;
  }

  document.querySelectorAll("form[data-netlify]").forEach(function (form) {
    form.setAttribute("novalidate", "");
    refreshConditionals(form);
    form.addEventListener("change", function () { refreshConditionals(form); });
    ["input", "change"].forEach(function (ev) {
      form.addEventListener(ev, function (e) {
        var w = e.target.closest && (e.target.closest(".field") || e.target.closest(".check"));
        if (w) w.classList.remove("invalid");
      });
    });
    if (form.hasAttribute("data-contrat")) return; /* géré par contrat.js */
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var alert = form.querySelector(".form-alert");
      if (!validate(form)) {
        if (alert) { alert.classList.add("show"); alert.focus(); }
        var first = form.querySelector(".invalid input, .invalid select, .invalid textarea");
        if (first) first.focus();
        return;
      }
      if (alert) alert.classList.remove("show");
      /* Clé de paiement : fixe (data-pay) ou selon la formule choisie */
      var cle = form.getAttribute("data-pay");
      if (cle === "formule") { var f = form.querySelector('input[name="formule"]:checked'); cle = f ? f.value : ""; }
      var refInput = form.querySelector('[name="reference_paiement"]');
      var ref = window.CPPaiement ? window.CPPaiement.communicationStructuree() : "";
      if (refInput) refInput.value = ref;

      /* Les champs masqués ne sont pas envoyés (pas de données inutiles) */
      var body = new URLSearchParams();
      new FormData(form).forEach(function (v, k) {
        var el = form.querySelector('[name="' + k + '"]');
        if (el && el.closest(".hidden") && k !== "form-name" && k !== "adresse_web") return;
        body.append(k, v);
      });
      var btn = form.querySelector('button[type="submit"]');
      var label = btn ? btn.textContent : "";
      if (btn) { btn.disabled = true; btn.textContent = "Envoi en cours…"; }

      fetch("/envoi.php", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body.toString() })
        .then(function (r) { if (!r.ok) throw new Error(r.status); })
        .then(function () {
          var box = form.parentElement.querySelector(".form-result") || document.getElementById("paiement");
          if (box && window.CPPaiement) {
            form.classList.add("hidden");
            window.CPPaiement.render(box, { cle: cle, reference: ref, titre: form.getAttribute("data-ok") || "Demande envoyée", texte: form.getAttribute("data-ok-text") });
          } else {
            var dest = form.getAttribute("action");
            setTimeout(function () { window.location.href = dest; }, 1500);
          }
        })
        .catch(function () {
          if (btn) { btn.disabled = false; btn.textContent = label; }
          if (alert) {
            alert.innerHTML = 'L\'envoi n\'a pas abouti. Vérifiez votre connexion et réessayez, ou écrivez-nous à <a href="mailto:info@comptapro.be">info@comptapro.be</a>.';
            alert.classList.add("show");
          }
        });
    });
  });

})();
