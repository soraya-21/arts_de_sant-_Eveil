// Améliorations progressives : le site fonctionne aussi sans JavaScript.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);

  /* Fenêtre « Support » (sans JavaScript, le bouton ouvre directement la messagerie). */
  const support = $("support-open"), dialog = $("support-dialog");
  if (support && dialog?.showModal) {
    support.addEventListener("click", ev => { ev.preventDefault(); dialog.showModal(); });
  }

  const form = $("registration");
  if (!form) return;

  /* Publication de l'e-mail : la question n'a de sens que si une adresse est saisie. */
  const email = form.elements.email;
  const radios = form.querySelectorAll('[name="email_public"]');
  const syncEmail = () => {
    const rempli = !!email.value.trim();
    for (const r of radios) { r.required = rempli; r.disabled = !rempli; if (!rempli) r.checked = false; }
  };
  email.addEventListener("input", syncEmail);
  syncEmail();

  /* Photo : vérification et aperçu (le recadrage est fait par le serveur). */
  const fichier = $("id_photo"), apercu = $("portrait-preview"), image = $("portrait-image"), statut = $("portrait-status");
  let url = "";
  const reinitialiser = () => {
    if (url) URL.revokeObjectURL(url);
    url = ""; fichier.value = ""; image.removeAttribute("src"); apercu.hidden = true; statut.textContent = "";
  };
  $("portrait-remove").addEventListener("click", reinitialiser);
  fichier.addEventListener("change", () => {
    const f = fichier.files[0];
    if (url) URL.revokeObjectURL(url);
    url = ""; apercu.hidden = true; statut.textContent = "";
    if (!f) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(f.type) || f.size > 10 * 1024 * 1024) {
      fichier.value = "";
      statut.textContent = "Choisissez une image JPEG, PNG ou WebP de moins de 10 Mo.";
      return;
    }
    url = URL.createObjectURL(f);
    image.onload = () => { apercu.hidden = false; statut.textContent = "Votre portrait est prêt."; };
    image.onerror = () => { reinitialiser(); statut.textContent = "Cette image ne peut pas être lue. Choisissez une autre photo."; };
    image.src = url;
  });

  /* Évite les doubles envois. */
  form.addEventListener("submit", () => {
    const bouton = $("send");
    setTimeout(() => { bouton.disabled = true; bouton.textContent = "Enregistrement en cours…"; }, 0);
  });
})();
