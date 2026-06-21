"""
data_loader.py
==============
Carga todos los datos al arrancar la app y los expone como variables globales.
Primera ejecución: procesa todo y guarda cache en data/cache/*.pkl (~60-90s).
Ejecuciones siguientes: carga desde cache (~3-5s).

Para forzar reconstrucción del cache, borra la carpeta data/cache/ o ejecuta:
    python data_loader.py --rebuild
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.load_data import load_all, get_project_root
from src.preprocess import run_full_pipeline, encode_demographics
from src.vle_temporal import (
    enrich_vle,
    top_activities,
    mean_weekly_per_student,
    composition_by_result,
)

# ── Constantes de estilo ───────────────────────────────────────────────────
COLORS = {
    "Distinction": "#1d4ed8",   # azul profundo — melhor resultado
    "Pass":        "#60a5fa",   # azul médio — aprovado
    "Fail":        "#f87171",   # vermelho claro — reprovado
    "Withdrawn":   "#dc2626",   # vermelho escuro — evadido
}

CLUSTER_COLORS = {
    0: "#1d4ed8",   # azul — bom desempenho
    1: "#dc2626",   # vermelho — em risco
    2: "#1e3a8a",   # azul escuro — alto desempenho
    3: "#f87171",   # vermelho claro — IMD baixo
}

CLUSTER_LABELS = {
    0: "Cluster 0 — Bom desempenho",
    1: "Cluster 1 — Em risco",
    2: "Cluster 2 — Alto desempenho",
    3: "Cluster 3 — IMD baixo",
}

RESULT_ORDER = ["Distinction", "Pass", "Fail", "Withdrawn"]

# ── Rutas de cache ─────────────────────────────────────────────────────────
_CACHE_DIR  = ROOT / "data" / "cache"
_CACHE_FILE = _CACHE_DIR / "dashboard_cache.pkl"

# Versión del cache — incrementar si cambias el pipeline
_CACHE_VERSION = "v3"


def _build_and_save() -> dict:
    """Ejecuta el pipeline completo y guarda el resultado en cache."""
    import gc
    t0 = time.time()

    print("[data_loader] Cargando CSVs del dataset OULAD...")
    _raw = load_all(verbose=False)

    print("[data_loader] Ejecutando pipeline de preprocesamiento...")
    _processed = run_full_pipeline(_raw)
    _master_enc = encode_demographics(_processed["master"])
    _df_info    = _processed["info"]

    # Guardamos solo lo que VLE necesita; liberamos el resto inmediatamente
    _df_vle      = _raw["studentVle"]
    _df_vle_meta = _raw["vle"]
    del _raw, _processed
    gc.collect()

    print("[data_loader] Enriqueciendo datos VLE (puede tardar ~60s)...")
    _vle = enrich_vle(_df_vle, _df_vle_meta, _df_info, max_week=30)

    # studentVle original ya no se necesita — liberar ~250 MB
    del _df_vle, _df_vle_meta
    gc.collect()

    _top_acts  = top_activities(_vle, n=8)
    _df_comp   = composition_by_result(_vle, _top_acts)
    _df_weekly = mean_weekly_per_student(_vle, _df_info, _top_acts)

    # VLE enriquecido ya no se necesita — liberar ~400 MB
    del _vle, _df_info
    gc.collect()

    print("[data_loader] Calculando clusters K-Means (K=4)...")
    _km_features = [
        "clicks_totales", "score_promedio", "dias_activos",
        "highest_education_encoded", "imd_band_encoded",
    ]
    _df_km    = _master_enc[_km_features].fillna(0)
    _scaler   = StandardScaler()
    _X_scaled = _scaler.fit_transform(_df_km)
    del _df_km
    gc.collect()

    _labels = KMeans(n_clusters=4, random_state=42, n_init=10).fit_predict(_X_scaled)
    _X_pca  = PCA(n_components=2, random_state=42).fit_transform(_X_scaled)
    del _X_scaled
    gc.collect()

    _master_enc["cluster"] = _labels
    _master_enc["pc1"]     = _X_pca[:, 0]
    _master_enc["pc2"]     = _X_pca[:, 1]

    cache = {
        "_version":       _CACHE_VERSION,
        "df_master":      _master_enc,
        "df_weekly":      _df_weekly,
        "df_composition": _df_comp,
        "TOP_ACTS":       _top_acts,
    }

    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(_CACHE_FILE, "wb") as f:
        pickle.dump(cache, f, protocol=pickle.HIGHEST_PROTOCOL)

    elapsed = time.time() - t0
    print(f"[data_loader] Cache guardado en {_CACHE_FILE} ({elapsed:.0f}s)")
    return cache


def _load_cache() -> dict | None:
    """Intenta cargar el cache. Devuelve None si no existe o es de otra versión."""
    if not _CACHE_FILE.exists():
        return None
    try:
        with open(_CACHE_FILE, "rb") as f:
            cache = pickle.load(f)
        if cache.get("_version") != _CACHE_VERSION:
            print(f"[data_loader] Cache desactualizado (esperado {_CACHE_VERSION}), reconstruyendo...")
            return None
        return cache
    except Exception as e:
        print(f"[data_loader] Cache corrupto ({e}), reconstruyendo...")
        return None


# ── Carga principal ────────────────────────────────────────────────────────
_rebuild = "--rebuild" in sys.argv

if _rebuild:
    print("[data_loader] --rebuild solicitado, ignorando cache...")
    _cache = _build_and_save()
else:
    _cache = _load_cache()
    if _cache is None:
        print("[data_loader] Cache no encontrado. Procesando por primera vez...")
        _cache = _build_and_save()
    else:
        print(f"[data_loader] Cache cargado desde {_CACHE_FILE} (version {_CACHE_VERSION})")

# ── Exportar variables globales ────────────────────────────────────────────
df_master:     pd.DataFrame = _cache["df_master"]
df_weekly:     pd.DataFrame = _cache["df_weekly"]
df_composition: pd.DataFrame = _cache["df_composition"]
TOP_ACTS:      list[str]    = _cache["TOP_ACTS"]

MODULES       = sorted(df_master["code_module"].unique().tolist())
PRESENTATIONS = sorted(df_master["code_presentation"].unique().tolist())

_findings_path = get_project_root() / "outputs" / "report" / "findings.json"
with open(_findings_path, encoding="utf-8") as _f:
    findings: dict = json.load(_f)

print("[data_loader] OK — Datos listos. Dashboard disponible en http://localhost:8050")


# ── CLI: reconstruir cache manualmente ────────────────────────────────────
if __name__ == "__main__":
    print("Ejecutando data_loader directamente para generar/regenerar cache...")
    if not _rebuild:
        _build_and_save()
    print("Listo.")
