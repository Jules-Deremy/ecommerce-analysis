# =============================================================================
# UCI Online Retail — EDA & Nettoyage
# Portfolio Data Analyst — Jules Deremy
# Inseec MSc Data Science Paris | Disponible septembre 2026
# =============================================================================
# Stack : Python · Pandas · Plotly
# Dataset : UCI Online Retail (Kaggle) — 541 909 lignes, 8 colonnes
# =============================================================================

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import warnings
warnings.filterwarnings("ignore")

# ── Palette teal portfolio ────────────────────────────────────────────────────
ACCENT      = "#0D9488"
ACCENT_DARK = "#0F766E"
ACCENT_PALE = "#CCFBF1"
BG          = "#F8FAFC"
TEXT        = "#1E293B"
GRID        = "#E2E8F0"
PALETTE     = [
    "#0D9488", "#0F766E", "#14B8A6", "#5EEAD4",
    "#F59E0B", "#EF4444", "#6366F1", "#EC4899",
]

PLOTLY_LAYOUT = dict(
    paper_bgcolor=BG,
    plot_bgcolor=BG,
    font=dict(family="Inter, sans-serif", color=TEXT, size=13),
    title_font=dict(size=18, color=TEXT, family="Inter, sans-serif"),
    legend=dict(bgcolor=BG, bordercolor=GRID, borderwidth=1),
    margin=dict(t=70, b=50, l=60, r=30),
)

# ── Chemins ───────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR    = os.path.abspath(os.path.join(BASE_DIR, "../../.."))
DATA_PATH   = os.path.join(ROOT_DIR, "data.csv")

# Charts exportés directement dans le projet Astro (portfolio)
ASTRO_DIR   = os.path.join(os.path.expanduser("~"), "Desktop", "projet", "astro")
CHARTS_DIR  = os.path.join(ASTRO_DIR, "public", "charts", "ecommerce")
os.makedirs(CHARTS_DIR, exist_ok=True)


# =============================================================================
# 1. CHARGEMENT
# =============================================================================
print("\n" + "═" * 65)
print("  1. CHARGEMENT DU DATASET")
print("═" * 65)

df_raw = pd.read_csv(DATA_PATH, encoding="latin-1")
print(f"  Lignes chargées : {df_raw.shape[0]:>10,}")
print(f"  Colonnes        : {df_raw.shape[1]:>10}")


# =============================================================================
# 2. NETTOYAGE
# =============================================================================
print("\n" + "═" * 65)
print("  2. NETTOYAGE")
print("═" * 65)

df = df_raw.copy()

# 2.1 — Conversion des types
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["CustomerID"]  = df["CustomerID"].astype("Int64")   # Int64 supporte les NaN
print(f"  ✓ InvoiceDate → datetime | CustomerID → Int64")

# 2.2 — Colonnes dérivées pratiques
df["Year"]    = df["InvoiceDate"].dt.year
df["Month"]   = df["InvoiceDate"].dt.month
df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
df["DayOfWeek"] = df["InvoiceDate"].dt.day_name()
df["Hour"]    = df["InvoiceDate"].dt.hour
print(f"  ✓ Colonnes temporelles ajoutées : Year, Month, YearMonth, DayOfWeek, Hour")

# 2.3 — Isoler les retours (InvoiceNo commence par "C" ou Quantity < 0)
df["IsReturn"] = df["InvoiceNo"].astype(str).str.startswith("C") | (df["Quantity"] < 0)
returns_count  = df["IsReturn"].sum()
print(f"  ✓ Retours identifiés : {returns_count:,} lignes ({returns_count/len(df)*100:.1f}%)")

# 2.4 — Supprimer les lignes avec UnitPrice ≤ 0 (hors retours)
neg_price = (~df["IsReturn"]) & (df["UnitPrice"] <= 0)
df = df[~neg_price]
print(f"  ✓ Lignes UnitPrice ≤ 0 supprimées : {neg_price.sum():,}")

# 2.5 — Supprimer StockCode non-produit (codes spéciaux)
special_codes = ["POST", "D", "M", "BANK CHARGES", "PADS", "DOT", "CRUK"]
df = df[~df["StockCode"].isin(special_codes)]
print(f"  ✓ Codes spéciaux exclus : {special_codes}")

# 2.6 — Valeurs manquantes
missing_desc    = df["Description"].isnull().sum()
missing_cust    = df["CustomerID"].isnull().sum()
df["Description"] = df["Description"].fillna("Unknown")
print(f"  ✓ Description NaN : {missing_desc:,} → remplacés par 'Unknown'")
print(f"  ℹ CustomerID NaN  : {missing_cust:,} (conservés, exclus des analyses clients)")

# 2.7 — Revenue = Quantity × UnitPrice (signé : négatif pour les retours)
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
print(f"  ✓ Colonne Revenue calculée")

# 2.8 — DataFrames dérivés
df_sales    = df[~df["IsReturn"]].copy()   # ventes nettes uniquement
df_returns  = df[df["IsReturn"]].copy()    # retours uniquement
df_clients  = df_sales[df_sales["CustomerID"].notna()].copy()  # avec customer

print(f"\n  Résumé post-nettoyage :")
print(f"    Lignes totales    : {len(df):>10,}")
print(f"    Lignes ventes     : {len(df_sales):>10,}")
print(f"    Lignes retours    : {len(df_returns):>10,}")
print(f"    Lignes avec client: {len(df_clients):>10,}")


# =============================================================================
# 3. KPIs BUSINESS
# =============================================================================
print("\n" + "═" * 65)
print("  3. KPIs BUSINESS")
print("═" * 65)

# ── Revenue total ─────────────────────────────────────────────────────────────
total_revenue   = df_sales["Revenue"].sum()
total_revenue_net = total_revenue + df_returns["Revenue"].sum()   # retours sont négatifs
nb_orders       = df_sales["InvoiceNo"].nunique()
nb_clients      = df_sales["CustomerID"].nunique()
nb_products     = df_sales["StockCode"].nunique()
nb_countries    = df_sales["Country"].nunique()

# ── Panier moyen ──────────────────────────────────────────────────────────────
basket          = df_sales.groupby("InvoiceNo")["Revenue"].sum()
avg_basket      = basket.mean()
median_basket   = basket.median()

# ── Taux de retour ────────────────────────────────────────────────────────────
return_rate_lines   = returns_count / len(df_raw) * 100
return_rate_revenue = abs(df_returns["Revenue"].sum()) / total_revenue * 100

print(f"""
  💰 Revenue brut (ventes)     : £{total_revenue:>12,.2f}
  💰 Revenue net (- retours)   : £{total_revenue_net:>12,.2f}
  📦 Commandes distinctes      : {nb_orders:>12,}
  👥 Clients distincts         : {nb_clients:>12,}
  🛍️  Produits distincts        : {nb_products:>12,}
  🌍 Pays                      : {nb_countries:>12,}
  🛒 Panier moyen              : £{avg_basket:>12,.2f}
  🛒 Panier médian             : £{median_basket:>12,.2f}
  ↩️  Taux retour (lignes)      : {return_rate_lines:>11.1f}%
  ↩️  Taux retour (revenue)     : {return_rate_revenue:>11.1f}%
""")


# =============================================================================
# 4. ANALYSES PAR AXE
# =============================================================================

# ── 4A. Revenue mensuel ───────────────────────────────────────────────────────
monthly = (
    df_sales.groupby("YearMonth")["Revenue"]
    .sum()
    .reset_index()
    .sort_values("YearMonth")
)
monthly.columns = ["YearMonth", "Revenue"]

# ── 4B. Top 10 produits (revenue) ─────────────────────────────────────────────
top_products = (
    df_sales.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)
top_products.columns = ["Product", "Revenue"]

# ── 4C. Top 10 pays (revenue, hors UK) ────────────────────────────────────────
revenue_country = (
    df_sales.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)
revenue_country.columns = ["Country", "Revenue"]
top_countries_no_uk = revenue_country[revenue_country["Country"] != "United Kingdom"].head(10)

# ── 4D. Revenue par jour de semaine ───────────────────────────────────────────
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
revenue_day = (
    df_sales.groupby("DayOfWeek")["Revenue"]
    .sum()
    .reindex(day_order)
    .reset_index()
)
revenue_day.columns = ["Day", "Revenue"]

# ── 4E. Distribution panier (winsorisé à p95) ─────────────────────────────────
basket_cap = basket[basket <= basket.quantile(0.95)]

# ── 4F. Top 10 clients (revenue) ──────────────────────────────────────────────
top_clients = (
    df_clients.groupby("CustomerID")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)
top_clients["CustomerID"] = "Client " + top_clients["CustomerID"].astype(str)


# =============================================================================
# 5. VISUALISATIONS PLOTLY → HTML
# =============================================================================
print("\n" + "═" * 65)
print("  5. EXPORT VISUALISATIONS PLOTLY")
print("═" * 65)


def save_chart(fig, filename):
    path = os.path.join(CHARTS_DIR, filename)
    fig.write_html(
        path,
        include_plotlyjs="cdn",
        full_html=True,
        config={"displayModeBar": False},
    )
    print(f"  ✓ {filename}")


# ── Chart 1 : Revenue mensuel (bar + trend line) ──────────────────────────────
fig1 = make_subplots(specs=[[{"secondary_y": True}]])
fig1.add_trace(
    go.Bar(
        x=monthly["YearMonth"],
        y=monthly["Revenue"],
        name="Revenue mensuel",
        marker_color=ACCENT,
        marker_opacity=0.85,
    ),
    secondary_y=False,
)
# Ligne de tendance (moyenne mobile 3 mois)
monthly["MA3"] = monthly["Revenue"].rolling(3, center=True).mean()
fig1.add_trace(
    go.Scatter(
        x=monthly["YearMonth"],
        y=monthly["MA3"],
        name="Moyenne mobile 3M",
        line=dict(color=ACCENT_DARK, width=2.5, dash="dot"),
        mode="lines",
    ),
    secondary_y=False,
)
fig1.update_layout(
    title="Revenue mensuel — UCI Online Retail (2010–2011)",
    xaxis_title="Mois",
    yaxis_title="Revenue (£)",
    **PLOTLY_LAYOUT,
)
fig1.update_xaxes(tickangle=-45, gridcolor=GRID)
fig1.update_yaxes(gridcolor=GRID, tickformat="£,.0f")
save_chart(fig1, "01_revenue_mensuel.html")


# ── Chart 2 : Top 10 produits ─────────────────────────────────────────────────
top_products_sorted = top_products.sort_values("Revenue")
fig2 = px.bar(
    top_products_sorted,
    x="Revenue",
    y="Product",
    orientation="h",
    color="Revenue",
    color_continuous_scale=[[0, ACCENT_PALE], [1, ACCENT_DARK]],
    title="Top 10 produits par revenue",
    labels={"Revenue": "Revenue (£)", "Product": ""},
)
fig2.update_layout(**PLOTLY_LAYOUT)
fig2.update_xaxes(gridcolor=GRID, tickformat="£,.0f")
fig2.update_yaxes(gridcolor=GRID)
fig2.update_coloraxes(showscale=False)
save_chart(fig2, "02_top_produits.html")


# ── Chart 3 : Top 10 pays hors UK ─────────────────────────────────────────────
fig3 = px.bar(
    top_countries_no_uk.sort_values("Revenue"),
    x="Revenue",
    y="Country",
    orientation="h",
    color="Revenue",
    color_continuous_scale=[[0, ACCENT_PALE], [1, ACCENT_DARK]],
    title="Top 10 pays par revenue (hors Royaume-Uni)",
    labels={"Revenue": "Revenue (£)", "Country": ""},
)
fig3.update_layout(**PLOTLY_LAYOUT)
fig3.update_xaxes(gridcolor=GRID, tickformat="£,.0f")
fig3.update_coloraxes(showscale=False)
save_chart(fig3, "03_top_pays.html")


# ── Chart 4 : Revenue par jour de semaine ─────────────────────────────────────
fig4 = px.bar(
    revenue_day,
    x="Day",
    y="Revenue",
    color="Revenue",
    color_continuous_scale=[[0, ACCENT_PALE], [1, ACCENT_DARK]],
    title="Revenue par jour de la semaine",
    labels={"Revenue": "Revenue (£)", "Day": ""},
)
fig4.update_layout(**PLOTLY_LAYOUT)
fig4.update_yaxes(gridcolor=GRID, tickformat="£,.0f")
fig4.update_coloraxes(showscale=False)
save_chart(fig4, "04_revenue_jour.html")


# ── Chart 5 : Distribution du panier moyen ────────────────────────────────────
fig5 = px.histogram(
    basket_cap,
    nbins=60,
    title="Distribution du panier moyen (≤ P95)",
    labels={"value": "Valeur panier (£)", "count": "Nombre de commandes"},
    color_discrete_sequence=[ACCENT],
)
fig5.add_vline(
    x=avg_basket, line_dash="dash", line_color=ACCENT_DARK, line_width=2,
    annotation_text=f"Moyenne £{avg_basket:.0f}",
    annotation_position="top right",
    annotation_font_color=ACCENT_DARK,
)
fig5.update_layout(**PLOTLY_LAYOUT)
fig5.update_xaxes(gridcolor=GRID, tickformat="£,.0f")
fig5.update_yaxes(gridcolor=GRID)
save_chart(fig5, "05_distribution_panier.html")


# ── Chart 6 : Carte choroplèthe mondiale ──────────────────────────────────────
fig6 = px.choropleth(
    revenue_country,
    locations="Country",
    locationmode="country names",
    color="Revenue",
    color_continuous_scale=[[0, ACCENT_PALE], [0.5, ACCENT], [1, ACCENT_DARK]],
    title="Répartition géographique du revenue",
    labels={"Revenue": "Revenue (£)"},
)
fig6.update_layout(
    **PLOTLY_LAYOUT,
    geo=dict(showframe=False, showcoastlines=True, projection_type="natural earth"),
)
save_chart(fig6, "06_carte_geo.html")


# ── Chart 7 : Top 10 clients ──────────────────────────────────────────────────
fig7 = px.bar(
    top_clients.sort_values("Revenue"),
    x="Revenue",
    y="CustomerID",
    orientation="h",
    color="Revenue",
    color_continuous_scale=[[0, ACCENT_PALE], [1, ACCENT_DARK]],
    title="Top 10 clients par revenue",
    labels={"Revenue": "Revenue (£)", "CustomerID": ""},
)
fig7.update_layout(**PLOTLY_LAYOUT)
fig7.update_xaxes(gridcolor=GRID, tickformat="£,.0f")
fig7.update_coloraxes(showscale=False)
save_chart(fig7, "07_top_clients.html")


# ── Chart 8 : Heatmap commandes heure × jour ──────────────────────────────────
heatmap_data = (
    df_sales.groupby(["DayOfWeek", "Hour"])["InvoiceNo"]
    .nunique()
    .unstack(fill_value=0)
    .reindex(day_order)
)
fig8 = go.Figure(
    go.Heatmap(
        z=heatmap_data.values,
        x=[f"{h}h" for h in heatmap_data.columns],
        y=heatmap_data.index.tolist(),
        colorscale=[[0, BG], [0.2, ACCENT_PALE], [1, ACCENT_DARK]],
        showscale=True,
    )
)
fig8.update_layout(
    title="Heatmap des commandes — Heure × Jour de la semaine",
    xaxis_title="Heure",
    yaxis_title="",
    **PLOTLY_LAYOUT,
)
save_chart(fig8, "08_heatmap_commandes.html")


# =============================================================================
# 6. EXPORT DONNÉES NETTOYÉES
# =============================================================================
print("\n" + "═" * 65)
print("  6. EXPORT DONNÉES NETTOYÉES")
print("═" * 65)

clean_path = os.path.join(ROOT_DIR, "data_clean.csv")
df_sales.to_csv(clean_path, index=False)
print(f"  ✓ data_clean.csv exporté ({len(df_sales):,} lignes)")

kpi_summary = {
    "revenue_brut":         round(total_revenue, 2),
    "revenue_net":          round(total_revenue_net, 2),
    "nb_commandes":         nb_orders,
    "nb_clients":           nb_clients,
    "nb_produits":          nb_products,
    "nb_pays":              nb_countries,
    "panier_moyen":         round(avg_basket, 2),
    "panier_median":        round(median_basket, 2),
    "taux_retour_lignes":   round(return_rate_lines, 2),
    "taux_retour_revenue":  round(return_rate_revenue, 2),
}
kpi_df = pd.DataFrame(list(kpi_summary.items()), columns=["KPI", "Valeur"])
kpi_path = os.path.join(ROOT_DIR, "kpis.csv")
kpi_df.to_csv(kpi_path, index=False)
print(f"  ✓ kpis.csv exporté")


# =============================================================================
# 7. RÉCAPITULATIF FINAL
# =============================================================================
print("\n" + "═" * 65)
print("  ✅ ANALYSE TERMINÉE")
print("═" * 65)
print(f"""
  📊 8 visualisations Plotly → public/charts/ecommerce/
  📁 data_clean.csv         → dataset nettoyé
  📁 kpis.csv               → KPIs business résumés

  KPIs clés :
    Revenue brut   : £{total_revenue:,.0f}
    Revenue net    : £{total_revenue_net:,.0f}
    Panier moyen   : £{avg_basket:.2f}
    Taux de retour : {return_rate_revenue:.1f}% du revenue
    Clients        : {nb_clients:,} | Pays : {nb_countries}
""")
