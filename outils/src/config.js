/* =============================================================
   CONFIGURATION COMPTAPRO — paiements
   -------------------------------------------------------------
   montant : montant TVAC à payer directement (en euros), ou null
             pour ne pas demander de paiement à cette étape.
   lien    : lien de paiement en ligne (Bancontact / carte) créé
             chez Mollie, Stripe ou votre banque. Laissez "" si vous
             n'en avez pas : le client paie alors par virement en
             scannant le QR code avec son application bancaire.
   ============================================================= */
window.COMPTAPRO = {
  beneficiaire: "SRL COMPTAPRO",
  iban: "BE24 2100 1066 8638",

  paiement: {
    domiciliation: {
      montant: 421.00,
      libelle: "Domiciliation : caution de 300 € + premier mois (100 € HTVA + 21 % TVA = 121 €)",
      lien: "https://payment-links.mollie.com/payment/6BnT3eNzbjEQ27DLYqfZW"
    },
    consultation: {
      montant: 60.50,
      libelle: "Consultation de 30 minutes (50 € HTVA + 21 % TVA)",
      lien: "https://payment-links.mollie.com/payment/zejU5WDJDmVwfxY9JgVtG"
    },
    creation: {
      montant: 3025.00,
      libelle: "Création d'entreprise (2 500 € HTVA + 21 % TVA)",
      lien: "https://payment-links.mollie.com/payment/uyQdatBf3EcDyDvruxQwE"
    },
    societe: {
      montant: 350.90,
      libelle: "Comptabilité sociétés : abonnement mensuel (290 € HTVA + 21 % TVA)",
      lien: "https://payment-links.mollie.com/payment/iRfoNhBR2vS9sNKRwxqL6"
    },
    independant: {
      montant: 205.70,
      libelle: "Comptabilité indépendants : abonnement mensuel (170 € HTVA + 21 % TVA)",
      lien: "https://payment-links.mollie.com/payment/tWU3zxy2vsWSnYU8tEZDe"
    }
  }
};
