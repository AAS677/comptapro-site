/* Disponibilités de l'agenda Outlook (info@comptapro.be)
   Netlify relaie l'agenda publié en « disponibilités uniquement » sous /agenda.ics.
   Les créneaux qui chevauchent une plage occupée sont grisés.
   Si l'agenda n'est pas disponible, tous les créneaux restent proposés
   (la demande est de toute façon confirmée par e-mail). */
(function () {
  "use strict";
  var loading = null;
  var DAYS = { SU: 0, MO: 1, TU: 2, WE: 3, TH: 4, FR: 5, SA: 6 };

  function load() {
    if (!loading) {
      loading = fetch("/agenda.ics", { cache: "no-store" })
        .then(function (r) { return r.ok ? r.text() : ""; })
        .then(function (t) { return t.indexOf("BEGIN:VCALENDAR") === -1 ? [] : parse(t); })
        .catch(function () { return []; });
    }
    return loading;
  }

  /* Date ICS -> Date JS. Heure sans « Z » : heure locale (Bruxelles). */
  function toDate(raw) {
    var allDay = /VALUE=DATE(?!-)/.test(raw);
    var v = raw.slice(raw.lastIndexOf(":") + 1).trim();
    var y = +v.slice(0, 4), mo = +v.slice(4, 6) - 1, d = +v.slice(6, 8);
    if (allDay || v.length === 8) return { date: new Date(y, mo, d), allDay: true };
    var h = +v.slice(9, 11), mi = +v.slice(11, 13);
    if (v.charAt(v.length - 1) === "Z") return { date: new Date(Date.UTC(y, mo, d, h, mi)), allDay: false };
    return { date: new Date(y, mo, d, h, mi), allDay: false };
  }

  function parse(text) {
    var lines = text.replace(/\r?\n[ \t]/g, "").split(/\r?\n/);
    var events = [], ev = null;
    lines.forEach(function (l) {
      if (l === "BEGIN:VEVENT") ev = { exdates: [] };
      else if (l === "END:VEVENT") { if (ev && ev.start && !ev.free && !ev.cancelled) events.push(ev); ev = null; }
      else if (ev) {
        var key = l.split(/[;:]/)[0];
        if (key === "DTSTART") ev.start = toDate(l);
        else if (key === "DTEND") ev.end = toDate(l);
        else if (key === "RRULE") ev.rrule = l.slice(6);
        else if (key === "EXDATE") l.slice(l.lastIndexOf(":") + 1).split(",").forEach(function (x) { ev.exdates.push(toDate(":" + x).date.toDateString()); });
        else if (key === "TRANSP" && /TRANSPARENT/.test(l)) ev.free = true;
        else if (key === "STATUS" && /CANCELLED/.test(l)) ev.cancelled = true;
      }
    });
    events.forEach(function (e) {
      if (!e.end) e.end = { date: new Date(e.start.date.getTime() + (e.start.allDay ? 864e5 : 0)), allDay: e.start.allDay };
      e.duration = e.end.date - e.start.date;
    });
    return events;
  }

  function ruleOf(r) {
    var o = {};
    r.split(";").forEach(function (p) { var kv = p.split("="); o[kv[0]] = kv[1]; });
    return o;
  }

  /* Plages occupées d'une journée donnée : [[début, fin], ...] */
  function busyOn(events, day) {
    var out = [], dayStart = new Date(day.getFullYear(), day.getMonth(), day.getDate());
    var dayEnd = new Date(dayStart.getTime() + 864e5);
    events.forEach(function (e) {
      var s = e.start.date;
      if (!e.rrule) {
        if (s < dayEnd && e.end.date > dayStart) out.push([s, e.end.date]);
        return;
      }
      var r = ruleOf(e.rrule), freq = r.FREQ, interval = +(r.INTERVAL || 1);
      var first = new Date(s.getFullYear(), s.getMonth(), s.getDate());
      if (dayStart < first) return;
      if (r.UNTIL && dayStart > toDate(":" + r.UNTIL).date) return;
      if (e.exdates.indexOf(dayStart.toDateString()) !== -1) return;
      var diffDays = Math.round((dayStart - first) / 864e5), match = false;
      if (freq === "DAILY") match = diffDays % interval === 0;
      else if (freq === "WEEKLY") {
        var days = r.BYDAY ? r.BYDAY.split(",").map(function (x) { return DAYS[x.slice(-2)]; }) : [s.getDay()];
        var weeks = Math.floor((diffDays + first.getDay()) / 7) - Math.floor(first.getDay() / 7);
        match = days.indexOf(dayStart.getDay()) !== -1 && weeks % interval === 0;
      } else if (freq === "MONTHLY" && !r.BYDAY) match = dayStart.getDate() === s.getDate();
      if (r.COUNT && freq === "DAILY" && diffDays / interval >= +r.COUNT) match = false;
      if (!match) return;
      var occ = e.start.allDay ? dayStart : new Date(dayStart.getFullYear(), dayStart.getMonth(), dayStart.getDate(), s.getHours(), s.getMinutes());
      out.push([occ, new Date(occ.getTime() + e.duration)]);
    });
    return out;
  }

  function apply(form, events) {
    var dateInput = form.querySelector('input[name="date_rdv"]');
    var box = form.querySelector(".slots[data-duration]");
    if (!dateInput || !box) return;
    var msg = form.querySelector(".slots-msg");
    var radios = box.querySelectorAll('input[name="heure_rdv"]');
    var v = dateInput.value, free = 0;
    var dur = +box.getAttribute("data-duration") * 6e4, now = new Date();
    var busy = v ? busyOn(events, new Date(v + "T12:00:00")) : [];
    radios.forEach(function (r) {
      var start = v ? new Date(v + "T" + r.value + ":00") : null;
      var end = start ? new Date(start.getTime() + dur) : null;
      var taken = !!start && (start < now || busy.some(function (b) { return start < b[1] && end > b[0]; }));
      r.disabled = taken;
      r.closest(".slot").classList.toggle("is-taken", taken);
      if (taken && r.checked) r.checked = false;
      if (!taken) free++;
    });
    if (msg) msg.hidden = !v || free > 0;
  }

  document.querySelectorAll('input[name="date_rdv"]').forEach(function (d) {
    var form = d.closest("form");
    function refresh() { load().then(function (ev) { apply(form, ev); }); }
    d.addEventListener("change", refresh);
    d.addEventListener("input", refresh);
  });
  /* Pré-chargement discret à l'ouverture d'une fenêtre de réservation */
  document.querySelectorAll('[data-open-modal="form-rdv"], [data-open-modal="form-consultation"]').forEach(function (b) {
    b.addEventListener("click", load);
  });
})();
