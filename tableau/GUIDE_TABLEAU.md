# Guide Tableau Public — UCI Online Retail Dashboard
## Portfolio Data Analyst — Jules Deremy

---

## 0. Installation (2 min)

1. Va sur [public.tableau.com](https://public.tableau.com)
2. **Télécharger Tableau Public** → version Mac → installe normalement
3. Crée un compte gratuit (nécessaire pour publier)

---

## 1. Connexion aux données (1 min)

1. Lance Tableau Public Desktop
2. Dans le panneau gauche : **Fichier texte**
3. Sélectionne `ecommerce_tableau.csv`
4. Tableau détecte automatiquement les types — vérifie :
   - `InvoiceDate` → **Date & Heure** (horloge bleue)
   - `Revenue`, `Quantity`, `UnitPrice` → **Nombre décimal** (# vert)
   - `YearMonth`, `Country`, `Description`, `CustomerID` → **Texte** (Abc bleu)
5. Clique sur **Feuille 1** en bas pour commencer

---

## 2. Structure du dashboard — 5 feuilles + 1 dashboard

### Feuille 1 — KPI Cards (Texte)
**Titre :** `Revenue Overview`

Crée 4 feuilles séparées de type **Texte** — chacune affiche une valeur :

| Feuille | Calcul | Nom mesure |
|---------|--------|------------|
| KPI Revenue Net | `SUM([Revenue])` | Revenue Net |
| KPI Nb Commandes | `COUNTD([Invoice No])` | Commandes |
| KPI Panier Moyen | `SUM([Revenue]) / COUNTD([Invoice No])` | Panier Moyen |
| KPI Taux Retour | `SUM(IF [Is Return] THEN ABS([Revenue]) END) / SUM(IF NOT [Is Return] THEN [Revenue] END)` | Taux Retour |

> Pour chaque feuille : glisse la mesure calculée sur **Texte** dans la carte Repères.
> Format : Police 28px bold, couleur `#0D9488`.

---

### Feuille 2 — Revenue mensuel (Graphique en barres + ligne)
**Titre :** `Monthly Revenue`

1. **Colonnes** : `YearMonth` (discret)
2. **Lignes** : `SUM(Revenue)`
3. Filtre : `Is Return = False`
4. **Repères** : type **Barre**
5. Couleur : `#0D9488`, opacité 85%
6. Ajouter une **Ligne de tendance** : Analyse → Ligne de tendance → Linéaire

---

### Feuille 3 — Top 10 produits (Barres horizontales)
**Titre :** `Top 10 Products`

1. **Lignes** : `Description`
2. **Colonnes** : `SUM(Revenue)`
3. Filtre : `Is Return = False`
4. Tri : `SUM(Revenue)` décroissant
5. Filtre **Top N** sur `Description` : Top 10 par `SUM(Revenue)`
6. **Repères** : type **Barre**
7. Palette couleur dégradé : `#CCFBF1` → `#0D9488`

---

### Feuille 4 — Carte géographique
**Titre :** `Revenue by Country`

1. Double-clique sur `Country` → Tableau génère automatiquement une carte
2. **Couleur** : `SUM(Revenue)` — palette séquentielle teal
3. **Info-bulle** : `Country`, `SUM(Revenue)`, `COUNTD(Invoice No)`
4. Exclure les valeurs nulles si besoin

---

### Feuille 5 — Heatmap heure × jour
**Titre :** `Order Heatmap`

1. **Colonnes** : `Hour` (discret)
2. **Lignes** : `Day Of Week` (discret)
3. **Repères** : type **Carré**
4. **Couleur** : `COUNTD([Invoice No])`
5. Palette : `#F8FAFC` (blanc) → `#0D9488` (teal foncé)
6. Ordre manuel des lignes : Monday → Sunday (clic droit sur l'axe → Trier)

---

## 3. Champs calculés — Copie-colle dans Tableau

**Menu : Analyse → Créer un champ calculé**

```
// Revenue net (ventes uniquement)
Revenue Ventes
= IF [Is Return] = FALSE THEN [Revenue] END

// Revenue retours
Revenue Retours
= IF [Is Return] = TRUE THEN ABS([Revenue]) END

// Taux de retour
Taux Retour %
= SUM([Revenue Retours]) / SUM([Revenue Ventes])

// Panier moyen (par commande)
Panier Moyen
= SUM([Revenue Ventes]) / COUNTD([Invoice No])

// Indicateur weekend
Is Weekend
= [Day Of Week] = "Saturday" OR [Day Of Week] = "Sunday"
```

---

## 4. Assemblage du Dashboard (10 min)

1. Clique **Dashboard** → **Nouveau dashboard**
2. Taille : **Fixe — 1200 × 800 px**
3. Glisse les feuilles selon cette disposition :

```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│ KPI Revenue │ KPI Cmdes   │ KPI Panier  │ KPI Retour  │  ← ligne 1 (hauteur 120px)
├─────────────┴─────────────┼─────────────┴─────────────┤
│                           │                           │
│     Monthly Revenue       │       Top 10 Products     │  ← ligne 2 (hauteur 300px)
│                           │                           │
├───────────────────────────┼───────────────────────────┤
│                           │                           │
│     Revenue by Country    │     Order Heatmap         │  ← ligne 3 (hauteur 300px)
│                           │                           │
└───────────────────────────┴───────────────────────────┘
```

4. Ajoute un **Titre** en haut : `E-Commerce Analytics — UCI Online Retail (2010–2011)`
   Police : 16px bold, couleur `#1E293B`
5. Fond du dashboard : `#F8FAFC`

---

## 5. Filtres interactifs (Slicers)

1. Sur la feuille **Monthly Revenue** : clic droit sur `Quarter` → **Afficher le filtre**
2. Sur n'importe quelle feuille : clic droit sur `Country` → **Afficher le filtre**
3. Dans le dashboard : clic droit sur les filtres → **Appliquer aux feuilles → Toutes les feuilles**

---

## 6. Publication et embed dans le portfolio

### Publier sur Tableau Public
1. **Fichier → Enregistrer dans Tableau Public**
2. Connecte-toi à ton compte
3. Nomme le workbook : `UCI Online Retail — E-Commerce Analytics`
4. Une fois publié, ton dashboard est accessible sur `public.tableau.com/app/profile/ton-profil`

### Récupérer le code embed
1. Sur la page Tableau Public de ton dashboard
2. Icône **Partager** (en bas à droite) → **Code d'intégration**
3. Copie le `<script>` et la `<div>` générés

### Intégrer dans ecommerce.astro
Remplace le bloc `.powerbi-placeholder` par le code ci-dessous
(en remplaçant `YOUR_TABLEAU_URL` par ton URL) :

```astro
<div class="chart-wrapper" style="min-height: 620px;">
  <div class="tableauPlaceholder" style="width:100%; height:620px;">
    <noscript>
      <a href="YOUR_TABLEAU_URL">
        <img src="YOUR_TABLEAU_STATIC_IMAGE" alt="E-Commerce Analytics Dashboard" />
      </a>
    </noscript>
    <object class="tableauViz" style="width:100%;height:620px;display:none;">
      <param name="host_url" value="https%3A%2F%2Fpublic.tableau.com%2F" />
      <param name="embed_code_version" value="3" />
      <param name="name" value="TON_WORKBOOK_NAME/TON_DASHBOARD_NAME" />
      <param name="tabs" value="no" />
      <param name="toolbar" value="yes" />
      <param name="animate_transition" value="yes" />
    </object>
  </div>
  <script src="https://public.tableau.com/javascripts/api/viz_v1.js"></script>
</div>
```

> ✅ Tableau Public est gratuit et le dashboard reste public indéfiniment.

---

## 7. Checklist avant de partager

- [ ] Les 5 feuilles affichent des données cohérentes (Revenue ~£9.6M, ~19 781 commandes)
- [ ] La palette teal `#0D9488` est appliquée sur tous les visuels
- [ ] Les filtres Quarter et Country fonctionnent sur tout le dashboard
- [ ] Le workbook est publié sur Tableau Public
- [ ] L'URL est copiée dans ecommerce.astro
- [ ] Le portfolio est rebuild (`npm run build`) et redéployé sur GitHub Pages
