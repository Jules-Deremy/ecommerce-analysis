# Guide Power BI — UCI Online Retail Dashboard
## Portfolio Data Analyst — Jules Deremy

---

## 1. Import des données (5 min)

### Sur Power BI Service (app.powerbi.com)

1. **Mon espace de travail** → **Nouveau** → **Rapport**
2. Choisir **Coller ou saisir manuellement des données** → passer en **CSV**
3. Importer les 5 fichiers dans cet ordre :
   - `fact_transactions.csv` ← table principale
   - `dim_date.csv`
   - `dim_products.csv`
   - `dim_customers.csv`
   - `dim_countries.csv`

> Astuce : utilise **Obtenir des données → Fichier texte/CSV** pour chaque table.

---

## 2. Modèle de données — Relations à créer

Dans l'onglet **Modèle**, crée ces relations (toutes 1-à-plusieurs) :

| Table "1"      | Clé              | Table "Plusieurs"   | Clé              |
|----------------|------------------|---------------------|------------------|
| dim_date       | DateKey          | fact_transactions   | DateKey          |
| dim_products   | StockCode        | fact_transactions   | StockCode        |
| dim_customers  | CustomerID       | fact_transactions   | CustomerID       |
| dim_countries  | Country          | fact_transactions   | Country          |

---

## 3. Mesures DAX — Copie-colle directement

Crée une **table de mesures vide** (Nouvelle table → `Mesures = {}`), puis ajoute :

```dax
// ── Revenue ──────────────────────────────────────────────────────────────────

Revenue Brut =
CALCULATE(
    SUMX(fact_transactions, fact_transactions[Quantity] * fact_transactions[UnitPrice]),
    NOT(LEFT(fact_transactions[InvoiceNo], 1) = "C"),
    fact_transactions[Quantity] > 0
)

Revenue Net =
SUMX(fact_transactions, fact_transactions[Revenue])

// ── Commandes ─────────────────────────────────────────────────────────────────

Nb Commandes =
CALCULATE(
    DISTINCTCOUNT(fact_transactions[InvoiceNo]),
    NOT(LEFT(fact_transactions[InvoiceNo], 1) = "C")
)

Nb Clients =
DISTINCTCOUNT(fact_transactions[CustomerID])

// ── Panier moyen ──────────────────────────────────────────────────────────────

Panier Moyen =
DIVIDE(
    [Revenue Brut],
    [Nb Commandes]
)

// ── Taux de retour ────────────────────────────────────────────────────────────

Revenue Retours =
CALCULATE(
    SUMX(fact_transactions, fact_transactions[Revenue]),
    LEFT(fact_transactions[InvoiceNo], 1) = "C"
)

Taux Retour % =
DIVIDE(
    ABS([Revenue Retours]),
    [Revenue Brut]
)

// ── Croissance MoM ────────────────────────────────────────────────────────────

Revenue Mois Precedent =
CALCULATE(
    [Revenue Brut],
    DATEADD(dim_date[Date], -1, MONTH)
)

Croissance MoM % =
DIVIDE(
    [Revenue Brut] - [Revenue Mois Precedent],
    [Revenue Mois Precedent]
)
```

---

## 4. Visuels recommandés — Structure du rapport (1 page)

### Ligne 1 — KPI Cards (5 cartes)
| Carte | Mesure | Format |
|-------|--------|--------|
| Revenue Net | `Revenue Net` | £#,##0 |
| Nb Commandes | `Nb Commandes` | #,##0 |
| Panier Moyen | `Panier Moyen` | £#,##0.00 |
| Nb Clients | `Nb Clients` | #,##0 |
| Taux Retour | `Taux Retour %` | 0.0% |

### Ligne 2 — Charts principaux
- **Graphique en courbes** : `dim_date[YearMonth]` en X, `Revenue Brut` en Y → *Évolution mensuelle*
- **Graphique à barres horizontal** : Top 10 `dim_products[Description]` par `Revenue Brut`

### Ligne 3 — Géographie + répartition
- **Carte remplie (choroplèthe)** : `dim_countries[Country]` + `Revenue Brut` comme saturation
- **Graphique en anneau** : Top 5 pays par part de revenue

### Filtres (Slicers)
- `dim_date[Year]` → type **Liste**
- `dim_date[Quarter]` → type **Boutons**
- `dim_countries[Country]` → type **Menu déroulant**

---

## 5. Thème couleurs — Palette teal portfolio

Dans **Affichage → Thème → Personnaliser**, applique :

```json
{
  "name": "Portfolio Teal",
  "dataColors": ["#0D9488","#0F766E","#14B8A6","#5EEAD4","#F59E0B","#EF4444"],
  "background": "#F8FAFC",
  "foreground": "#1E293B",
  "tableAccent": "#0D9488"
}
```

Ou importe ce JSON via **Thème → Parcourir les thèmes**.

---

## 6. Publication et embed dans le portfolio

### Publier
1. **Fichier → Publier sur Power BI**
2. Dans Power BI Service → ouvrir le rapport → **Fichier → Incorporer le rapport → Site web ou portail**
3. Copier le code `<iframe>` généré

### Intégrer dans la page Astro `ecommerce.astro`
Remplace `YOUR_EMBED_URL` dans le code ci-dessous par l'URL obtenue :

```astro
<!-- Section Power BI Dashboard -->
<div class="chart-section">
  <h3>Interactive dashboard — Power BI</h3>
  <p class="chart-desc">
    Revenue, top products, geographic breakdown and return rates —
    all filterable by period and country.
  </p>
  <div class="chart-wrapper">
    <iframe
      title="E-Commerce Analytics — Power BI Dashboard"
      src="YOUR_EMBED_URL"
      height="540"
      allowFullScreen
    ></iframe>
  </div>
</div>
```

> ⚠️ "Publier sur le web" crée un lien **public** — n'utilise pas cette option avec des données confidentielles.

---

## 7. Checklist avant de partager

- [ ] Toutes les relations du modèle sont actives (pas de croix rouge)
- [ ] Les mesures DAX retournent des valeurs cohérentes avec `kpi_summary.csv`
- [ ] Le thème teal est appliqué
- [ ] Le rapport est publié sur Power BI Service
- [ ] Le lien "Publier sur le web" est activé
- [ ] L'iframe est ajoutée dans `ecommerce.astro`
