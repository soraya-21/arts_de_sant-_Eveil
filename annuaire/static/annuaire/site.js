// Améliorations progressives : tout fonctionne aussi sans JavaScript.
(() => {
  "use strict";
  const AUTRE = "__autre";
  const donnees = document.getElementById("donnees-pays");
  const PAYS = donnees ? JSON.parse(donnees.textContent) : {};
  const option = (value, text = value) => Object.assign(document.createElement("option"), { value, textContent: text });

  /* Inscriptions : pays → villes, indicatif téléphonique, « autre ville ». */
  for (const form of document.querySelectorAll("form[data-lieu]")) {
    const pays = form.elements.pays, ville = form.elements.ville, tel = form.elements.telephone;
    const autre = form.elements.ville_autre, autreLabel = autre.closest("[data-autre]");
    let dernierIndicatif = PAYS[pays.value]?.indicatif || "";

    pays.addEventListener("change", () => {
      const p = PAYS[pays.value];
      autreLabel.hidden = true;
      autre.value = "";
      if (!p) {
        ville.replaceChildren(option("", "Choisir d'abord un pays"));
        ville.disabled = true;
        return;
      }
      ville.replaceChildren(option("", "Choisir une ville…"), ...p.villes.map(v => option(v)),
        option(AUTRE, "Autre ville ou commune…"));
      ville.disabled = false;
      const actuel = tel.value.trim();
      if (!actuel || actuel === dernierIndicatif) tel.value = p.indicatif + " ";
      dernierIndicatif = p.indicatif;
      tel.placeholder = p.indicatif + " puis le numéro";
    });
    ville.addEventListener("change", () => {
      autreLabel.hidden = ville.value !== AUTRE;
      if (!autreLabel.hidden) autre.focus();
    });
  }

  /* Répertoire : filtrage en direct, sans recharger la page. */
  const filtres = document.getElementById("filtres");
  if (filtres) {
    const pays = filtres.elements.pays, ville = filtres.elements.ville;
    let requete, minuterie;

    const actualiser = async () => {
      const params = new URLSearchParams();
      for (const [k, v] of new FormData(filtres)) if (v.trim()) params.set(k, v.trim());
      const url = filtres.action + (params.toString() ? "?" + params : "");
      history.replaceState(null, "", url);
      requete?.abort();
      requete = new AbortController();
      try {
        const r = await fetch(url, { signal: requete.signal, headers: { "X-Requested-With": "fetch" } });
        if (!r.ok) throw new Error(r.status);
        document.getElementById("resultats").outerHTML = await r.text();
      } catch (e) {
        if (e.name !== "AbortError") location.href = url;
      }
    };

    pays.addEventListener("change", () => {
      const p = PAYS[pays.value];
      const nom = pays.selectedOptions[0]?.textContent;
      ville.replaceChildren(option("", p ? `Toutes les villes (${nom})` : "Toutes les villes"),
        ...(p ? p.villes.map(v => option(v)) : []));
      ville.disabled = !p;
    });
    filtres.addEventListener("change", e => { if (e.target.name !== "q") actualiser(); });
    filtres.elements.q.addEventListener("input", () => { clearTimeout(minuterie); minuterie = setTimeout(actualiser, 250); });
    filtres.addEventListener("submit", e => { e.preventDefault(); actualiser(); });
  }
})();
