import glob
import os
import re
import unicodedata
import zipfile
from io import BytesIO
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from lxml import html as lxml_html

st.set_page_config(
    page_title="Pharmadvisor | Historia Anual del Médico",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
        <style>
    .stApp { background-color: #181D2A; color: #F1F5F9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    .ph-header { padding-bottom: 14px; border-bottom: 1px solid rgba(255,255,255,0.12); margin-bottom: 18px; }
    .ph-title { color: #E6007E; font-size: 28px; font-weight: 700; margin: 0; }
    .ph-sub { color: #94A3B8; font-size: 13px; }
    .story-card { background: linear-gradient(145deg, #21293C 0%, #1C2333 100%); border: 1px solid rgba(148,163,184,0.18); border-left: 5px solid #E6007E; border-radius: 12px; padding: 16px 18px; margin: 14px 0 18px 0; box-shadow: 0 8px 24px rgba(0,0,0,0.22); }
    .story-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; padding-bottom: 10px; margin-bottom: 12px; border-bottom: 1px solid rgba(148,163,184,0.14); }
    .story-title { font-size: 17px; font-weight: 700; color: #F8FAFC; margin: 0; }
    .story-badges { display: flex; align-items: center; gap: 8px; }
    .story-grid { display: grid; grid-template-columns: 1fr; gap: 10px; margin-bottom: 12px; }
    .story-block { background: rgba(15, 23, 42, 0.45); border: 1px solid rgba(148,163,184,0.12); border-radius: 9px; padding: 10px 13px; }
    .story-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: #94A3B8; font-weight: 700; margin-bottom: 4px; }
    .story-text { font-size: 14px; line-height: 1.55; color: #E2E8F0; }
    .story-action { font-size: 13.5px; line-height: 1.5; color: #FCE7F3; background: rgba(230,0,126,0.16); border: 1px solid rgba(230,0,126,0.35); padding: 10px 13px; border-radius: 9px; }
    .cycle-card { background: #222B3F; border: 1px solid rgba(255,255,255,0.10); border-radius: 10px; padding: 11px 12px; margin-bottom: 8px; }
    .badge-ok { background: #14532D; color: #DCFCE7; border: 1px solid #22C55E; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
    .badge-warn { background: #78350F; color: #FEF3C7; border: 1px solid #F59E0B; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
    .badge-bad { background: #7F1D1D; color: #FEE2E2; border: 1px solid #EF4444; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
    .badge-neu { background: #334155; color: #E2E8F0; border: 1px solid #64748B; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
    .badge-prio { background: #312E81; color: #E0E7FF; border: 1px solid #818CF8; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }

    .reel-wrap { display: flex; align-items: stretch; gap: 10px; overflow-x: auto; padding: 8px 4px 14px 4px; scroll-snap-type: x proximity; }
    .reel-item { display: flex; align-items: center; gap: 8px; flex: 0 0 auto; }
    .reel-card { width: 295px; min-height: 215px; background: linear-gradient(150deg, #222B3F 0%, #1B2233 100%); border: 1px solid rgba(148,163,184,0.20); border-radius: 11px; padding: 12px 14px; scroll-snap-align: start; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 6px 18px rgba(0,0,0,0.20); }
    .reel-card-hdr { display: flex; justify-content: space-between; align-items: center; gap: 6px; padding-bottom: 8px; margin-bottom: 8px; border-bottom: 1px solid rgba(148,163,184,0.14); }
    .reel-cyc { font-size: 14px; font-weight: 700; color: #F8FAFC; }
    .reel-meta { font-size: 12px; color: #CBD5E1; margin-bottom: 6px; }
    .reel-obj { font-size: 12.5px; line-height: 1.42; color: #E2E8F0; background: rgba(15,23,42,0.42); border-radius: 7px; padding: 7px 9px; margin-bottom: 6px; }
    .reel-dates { font-size: 11.5px; color: #94A3B8; }
    .reel-bridge { display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 96px; max-width: 112px; text-align: center; gap: 4px; }
    .reel-arrow { font-size: 18px; font-weight: 700; line-height: 1; }
    .reel-bridge-lbl { font-size: 10.5px; font-weight: 700; line-height: 1.25; padding: 3px 7px; border-radius: 8px; }
    .bridge-ok { background: rgba(46,204,113,0.16); color: #86EFAC; border: 1px solid rgba(46,204,113,0.4); }
    .bridge-warn { background: rgba(243,156,18,0.16); color: #FDE68A; border: 1px solid rgba(243,156,18,0.4); }
    .bridge-bad { background: rgba(231,76,60,0.16); color: #FCA5A5; border: 1px solid rgba(231,76,60,0.4); }
    .bridge-neu { background: rgba(113,128,150,0.16); color: #CBD5E1; border: 1px solid rgba(113,128,150,0.35); }
    </style>
    """,
    unsafe_allow_html=True,
)

ATTITUDE_RANK_MAP = {
    "Aceptación": 5,
    "Indiferencia (Prod. actual)": 3,
    "Indiferencia (No necesario)": 3,
    "Indiferencia": 3,
    "Escepticismo": 2,
    "Evasivo": 2,
    "Objeción (Concepto falso)": 1,
    "Objeción (Desventaja real)": 1,
    "Objeción": 1,
    "Sin registro": 0,
}

ALIGNMENT_COLOR_MAP = {
    "Alineada": "#2ECC71",
    "Alineación parcial": "#F39C12",
    "Desviada / Sin seguimiento": "#E74C3C",
    "No evaluable": "#718096",
}

ATTITUDE_COLOR_MAP = {
    "Aceptación": "#2ECC71",
    "Indiferencia (Prod. actual)": "#F1C40F",
    "Indiferencia (No necesario)": "#E67E22",
    "Indiferencia": "#F1C40F",
    "Escepticismo": "#5DADE2",
    "Evasivo": "#AF7AC5",
    "Objeción (Concepto falso)": "#E74C3C",
    "Objeción (Desventaja real)": "#C0392B",
    "Objeción": "#E74C3C",
    "Sin registro": "#718096",
}


def norm_text(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return ""
    s = str(val).strip()
    if s.lower() in {"", "-", "nan", "none", "nat", "null"}:
        return ""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s.lower()).strip()


def norm_code(val):
    s = str(val if val is not None else "").strip()
    if s.endswith(".0"):
        s = s[:-2]
    return re.sub(r"\s+", "", s)


def cycle_sort_key(cyc):
    m = re.match(r"^(\d+)[-_.]+(\d+)$", str(cyc).strip())
    if m:
        return (int(m.group(1)), int(m.group(2)), str(cyc))
    return (9999, 9999, str(cyc))


def parse_cycle_dates(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return []
    if isinstance(val, (pd.Timestamp,)):
        return [val.strftime("%Y-%m-%d")] if pd.notna(val) else []
    if hasattr(val, "year") and hasattr(val, "month") and hasattr(val, "day"):
        try:
            return [f"{val.year:04d}-{val.month:02d}-{val.day:02d}"]
        except Exception:
            pass
    s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "-", "0", "vac"}:
        return []
    parts = [p.strip() for p in re.split(r"[,;|]+", s) if p.strip()]
    out = []
    for p in parts:
        dt = pd.to_datetime(p, errors="coerce")
        if pd.notna(dt):
            out.append(dt.strftime("%Y-%m-%d"))
        else:
            out.append(p)
    return out


@st.cache_data(show_spinner=False)
def load_frecuencia_base(source_bytes=None, source_name="frecuencia_visita.xlsx"):
    if source_bytes is not None:
        xls = pd.ExcelFile(BytesIO(source_bytes))
        sheet = xls.sheet_names[0]
        df_raw = pd.read_excel(BytesIO(source_bytes), sheet_name=sheet, header=None)
    elif os.path.exists(source_name):
        xls = pd.ExcelFile(source_name)
        sheet = xls.sheet_names[0]
        df_raw = pd.read_excel(source_name, sheet_name=sheet, header=None)
    else:
        return None, {}, []

    meta = {}
    for r in range(min(8, len(df_raw))):
        for c in range(0, df_raw.shape[1] - 1, 2):
            k = df_raw.iloc[r, c]
            v = df_raw.iloc[r, c + 1]
            if pd.notna(k) and str(k).strip().endswith(":"):
                meta[str(k).strip()[:-1]] = "" if pd.isna(v) else str(v).strip()

    header_row_idx = None
    for r in range(min(15, len(df_raw))):
        row_vals = [str(x).strip() for x in df_raw.iloc[r].tolist() if pd.notna(x)]
        if "Código" in row_vals and ("Nombre" in row_vals or "Representante" in row_vals):
            header_row_idx = r
            break
    if header_row_idx is None:
        header_row_idx = 9

    headers = [
        str(df_raw.iloc[header_row_idx, c]).strip() if pd.notna(df_raw.iloc[header_row_idx, c]) else f"Col_{c}"
        for c in range(df_raw.shape[1])
    ]

    cycle_pairs = []
    for c in range(len(headers)):
        h = headers[c]
        if re.match(r"^\d{4}-\d+$", h):
            cnt_col = c + 1 if (c + 1 < len(headers) and "cts" in norm_text(headers[c + 1])) else None
            cycle_pairs.append({"ciclo": h, "fecha_col_idx": c, "cnt_col_idx": cnt_col})
    cycle_pairs.sort(key=lambda x: cycle_sort_key(x["ciclo"]))
    ordered_cycles = [p["ciclo"] for p in cycle_pairs]

    data_rows = []
    for r in range(header_row_idx + 1, len(df_raw)):
        vals = df_raw.iloc[r].tolist()
        if all(pd.isna(v) for v in vals):
            continue
        rec = {}
        for idx, h in enumerate(headers):
            if not re.match(r"^\d{4}-\d+$", h) and "cts" not in norm_text(h):
                rec[h] = vals[idx]
        rec["Cod_Norm"] = norm_code(rec.get("Código", ""))
        rec["Rep_Norm"] = norm_text(rec.get("Representante", ""))
        rec["Medico_Rep_Key"] = f"{rec['Cod_Norm']}|{rec['Rep_Norm']}"
        rec["Medico_Key"] = f"{rec['Cod_Norm']}|{norm_text(rec.get('Nombre', ''))}|{norm_text(rec.get('Especialidad', ''))}"

        cycle_dates_map = {}
        cycle_contacts_map = {}
        cycle_vac_map = {}
        for p in cycle_pairs:
            cyc = p["ciclo"]
            raw_f = vals[p["fecha_col_idx"]]
            raw_c = vals[p["cnt_col_idx"]] if p["cnt_col_idx"] is not None else np.nan
            is_vac = norm_text(raw_f) == "vac" or norm_text(raw_c) == "vac"
            cycle_vac_map[cyc] = is_vac
            cycle_dates_map[cyc] = parse_cycle_dates(raw_f)

            if pd.notna(raw_c) and str(raw_c).strip() != "" and not is_vac:
                try:
                    c_val = int(float(raw_c))
                except Exception:
                    c_val = 0
            else:
                c_val = 0
            cycle_contacts_map[cyc] = c_val

        rec["_cycle_dates_base"] = cycle_dates_map
        rec["_cycle_contacts"] = cycle_contacts_map
        rec["_cycle_vac"] = cycle_vac_map
        rec["Contactos_Activos_Total"] = sum(cycle_contacts_map.values())
        rec["Ciclos_Vacaciones"] = sum(1 for v in cycle_vac_map.values() if v)
        data_rows.append(rec)

    df_base = pd.DataFrame(data_rows)
    return df_base, meta, ordered_cycles


def parse_single_detail_file(file_bytes, filename):
    ext = os.path.splitext(filename.lower())[1]
    if ext == ".csv":
        return pd.read_csv(BytesIO(file_bytes))
    if ext == ".xlsx":
        xls = pd.ExcelFile(BytesIO(file_bytes))
        return pd.read_excel(BytesIO(file_bytes), sheet_name=xls.sheet_names[0])

    head = file_bytes[:400].decode("utf-8", errors="ignore").lower()
    if "<html" in head or "<table" in head or "<tr" in head:
        doc = lxml_html.fromstring(file_bytes.decode("utf-8", errors="replace"))
        trs = doc.xpath("//table[1]//tr")
        if len(trs) >= 2:
            hdr_idx = 1
            for idx in range(min(5, len(trs))):
                row_txt = ["".join(td.itertext()).strip() for td in trs[idx].xpath("./th|./td")]
                if any("cod. visita" in norm_text(x) or "representante" in norm_text(x) for x in row_txt):
                    hdr_idx = idx
                    break
            raw_headers = ["".join(td.itertext()).strip() for td in trs[hdr_idx].xpath("./th|./td")]
            seen = {}
            headers = []
            for h in raw_headers:
                base_h = h if h else "Col"
                if base_h in seen:
                    seen[base_h] += 1
                    headers.append(f"{base_h}_{seen[base_h]}")
                else:
                    seen[base_h] = 0
                    headers.append(base_h)
            rows = []
            for tr in trs[hdr_idx + 1 :]:
                cells = ["".join(td.itertext()).strip() for td in tr.xpath("./th|./td")]
                if not any(c for c in cells):
                    continue
                if len(cells) < len(headers):
                    cells.extend([""] * (len(headers) - len(cells)))
                elif len(cells) > len(headers):
                    cells = cells[: len(headers)]
                rows.append(cells)
            return pd.DataFrame(rows, columns=headers)

    xls = pd.ExcelFile(BytesIO(file_bytes))
    return pd.read_excel(BytesIO(file_bytes), sheet_name=xls.sheet_names[0])


@st.cache_data(show_spinner=False)
def load_detail_visits(uploaded_files_tuple):
    frames = []
    if uploaded_files_tuple:
        for fname, fbytes in uploaded_files_tuple:
            df_tmp = parse_single_detail_file(fbytes, fname)
            df_tmp["_archivo_origen"] = fname
            frames.append(df_tmp)
    else:
        for path in sorted(glob.glob("2026-*.xls")):
            with open(path, "rb") as f:
                df_tmp = parse_single_detail_file(f.read(), os.path.basename(path))
                df_tmp["_archivo_origen"] = os.path.basename(path)
                frames.append(df_tmp)

    if not frames:
        return None

    df_all = pd.concat(frames, ignore_index=True)
    col_map = {}
    for c in df_all.columns:
        nl = norm_text(c)
        if nl in {"region", "región"}:
            col_map[c] = "Region"
        elif nl == "distrito":
            col_map[c] = "Distrito"
        elif nl == "zona":
            col_map[c] = "Zona"
        elif nl == "representante":
            col_map[c] = "Representante"
        elif nl in {"linea", "línea"}:
            col_map[c] = "Linea"
        elif nl == "ciclo":
            col_map[c] = "Ciclo"
        elif nl in {"cod. visita", "codigo visita"}:
            col_map[c] = "Cod_Visita"
        elif nl == "fecha visita":
            col_map[c] = "Fecha_Visita"
        elif nl == "hora digitado":
            col_map[c] = "Hora_Digitado"
        elif nl in {"cod. unico medicos", "cod. único médicos", "codigo medico"}:
            col_map[c] = "Cod_Medico"
        elif nl == "nombres":
            col_map[c] = "Nombres_Med"
        elif nl == "apellidos":
            col_map[c] = "Apellidos_Med"
        elif nl in {"especialidad promocional", "especialidad"}:
            col_map[c] = "Especialidad"
        elif nl == "ciudad":
            col_map[c] = "Ciudad"
        elif nl == "categoria":
            col_map[c] = "Categoria"
        elif nl == "comentario":
            col_map[c] = "Comentario"
        elif nl == "objetivo":
            col_map[c] = "Objetivo"
        elif nl == "impactos":
            col_map[c] = "Impactos"
        elif nl == "comentario de impacto":
            col_map[c] = "Actitud_Comentario"
        elif nl == "material entregado":
            col_map[c] = "Material_Entregado"
        elif nl == "cantidad de material":
            col_map[c] = "Cantidad_Material"
        elif nl in {"visita acompanada", "visita acompañada"}:
            col_map[c] = "Visita_Acompanada"

    df_all = df_all.rename(columns=col_map)
    nom = df_all["Nombres_Med"] if "Nombres_Med" in df_all.columns else ""
    ape = df_all["Apellidos_Med"] if "Apellidos_Med" in df_all.columns else ""
    df_all["Medico_Nombre_Completo"] = (
        pd.Series(nom).fillna("").astype(str).str.strip()
        + " "
        + pd.Series(ape).fillna("").astype(str).str.strip()
    ).str.strip()

    df_all["Cod_Norm"] = df_all["Cod_Medico"].apply(norm_code) if "Cod_Medico" in df_all.columns else ""
    df_all["Rep_Norm"] = df_all["Representante"].apply(norm_text) if "Representante" in df_all.columns else ""
    df_all["Medico_Rep_Key"] = df_all["Cod_Norm"] + "|" + df_all["Rep_Norm"]
    df_all["Ciclo_Clean"] = df_all["Ciclo"].astype(str).str.strip() if "Ciclo" in df_all.columns else ""
    df_all["Fecha_DT"] = pd.to_datetime(df_all["Fecha_Visita"], errors="coerce") if "Fecha_Visita" in df_all.columns else pd.NaT
    df_all["Fecha_Str"] = np.where(
        df_all["Fecha_DT"].notna(),
        df_all["Fecha_DT"].dt.strftime("%Y-%m-%d"),
        df_all["Fecha_Visita"].fillna("").astype(str).str.strip() if "Fecha_Visita" in df_all.columns else "",
    )
    return df_all


@st.cache_data(show_spinner=False)
def build_unique_visits_table(df_det):
    if df_det is None or len(df_det) == 0:
        return pd.DataFrame()
    if "Cod_Visita" in df_det.columns:
        valid_cod = df_det[df_det["Cod_Visita"].apply(norm_text) != ""].copy()
        if len(valid_cod) > 0:
            rows = []
            for cod, grp in valid_cod.groupby("Cod_Visita", sort=False):
                first = grp.iloc[0].copy()
                prods = sorted({str(x).strip() for x in grp["Impactos"].dropna() if norm_text(x)}) if "Impactos" in grp.columns else []
                mats = sorted({str(x).strip() for x in grp["Material_Entregado"].dropna() if norm_text(x)}) if "Material_Entregado" in grp.columns else []
                first["_Productos_Vis"] = ", ".join(prods)
                first["_Materiales_Vis"] = ", ".join(mats)
                rows.append(first)
            return pd.DataFrame(rows)
    df_copy = df_det.copy()
    df_copy["_Productos_Vis"] = df_copy["Impactos"].fillna("").astype(str) if "Impactos" in df_copy.columns else ""
    df_copy["_Materiales_Vis"] = df_copy["Material_Entregado"].fillna("").astype(str) if "Material_Entregado" in df_copy.columns else ""
    return df_copy


def is_generic_objective(obj_text):
    t = norm_text(obj_text)
    if not t or t in {"na", "n/a", "no aplica", "sin objetivo", "ninguno", "pendiente", "ok", "visita", "seguimiento"}:
        return True
    generic_phrases = [
        "continuar visita",
        "seguir promocionando",
        "continuar con el producto",
        "dar continuidad",
        "proxima visita",
        "visita de seguimiento",
        "visita medica",
        "mantener relacion",
        "hacer seguimiento",
        "pasar consulta",
        "seguir igual",
        "continuar trabajando",
    ]
    if any(t == gp or t.startswith(gp + " ") for gp in generic_phrases):
        return True
    return len(t) < 12


def classify_attitude(act_text):
    t = norm_text(act_text)
    if not t:
        return "Sin registro"
    if "acept" in t:
        return "Aceptación"
    if "escept" in t or "duda" in t or "evidenc" in t:
        return "Escepticismo"
    if "evas" in t:
        return "Evasivo"
    if "objec" in t:
        if "falso" in t or "concepto" in t:
            return "Objeción (Concepto falso)"
        if "desventaja" in t or "costo" in t or "precio" in t:
            return "Objeción (Desventaja real)"
        return "Objeción"
    if "indifer" in t:
        if "no neces" in t or "no usa" in t or "frecuen" in t:
            return "Indiferencia (No necesario)"
        if "satisfacc" in t or "actual" in t:
            return "Indiferencia (Prod. actual)"
        return "Indiferencia"
    return str(act_text).strip()


def evaluate_transitions_for_physician(df_u):
    if df_u is None or len(df_u) == 0:
        return pd.DataFrame()

    df_u = df_u.copy()
    df_u["_Hora_Str"] = df_u["Hora_Digitado"].fillna("").astype(str) if "Hora_Digitado" in df_u.columns else ""
    df_u = df_u.sort_values(by=["Fecha_DT", "_Hora_Str"], ascending=True, na_position="last").reset_index(drop=True)

    df_u["_Com_Norm"] = df_u["Comentario"].apply(norm_text) if "Comentario" in df_u.columns else ""
    com_counts = df_u[df_u["_Com_Norm"] != ""]["_Com_Norm"].value_counts().to_dict()
    df_u["_Com_Repetido"] = df_u["_Com_Norm"].apply(lambda x: bool(x) and com_counts.get(x, 0) > 1)
    df_u["_Obj_Generico"] = df_u["Objetivo"].apply(is_generic_objective) if "Objetivo" in df_u.columns else True
    df_u["_Actitud_Clas"] = df_u["Actitud_Comentario"].apply(classify_attitude) if "Actitud_Comentario" in df_u.columns else "Sin registro"

    # Evaluar calidad de objetivos del historial del medico con las reglas SMART/logistica/duplicidad
    df_u, _ = evaluar_calidad_objetivos_medico(
        df_u,
        col_objetivo="Objetivo",
        col_representante="Representante",
    )

    transitions = []
    for idx in range(len(df_u)):
        curr = df_u.iloc[idx]
        if idx == 0:
            estado = "No evaluable"
            motivo = "Primera visita del período"
            obj_prev = ""
            smart_prev_pts = np.nan
            cal_prev_txt = ""
            dup_prev = False
        else:
            prev = df_u.iloc[idx - 1]
            obj_prev = str(prev.get("Objetivo", "") or "").strip()
            rep_prev = str(prev.get("Representante", "") or "").strip()
            rep_curr = str(curr.get("Representante", "") or "").strip()
            cambio_rep = norm_text(rep_prev) != norm_text(rep_curr)

            smart_prev_pts = int(prev.get("Smart_Puntaje", 0) or 0)
            cal_prev_txt = str(prev.get("Calidad_Redaccion_Obj", "") or "")
            dup_prev = bool(prev.get("Es_Obj_Duplicado", False))
            alertas_prev = prev.get("Alertas_Calidad_Obj", []) or []

            # Penalizacion / NO EVALUACION si el objetivo previo no cumple reglas de calidad:
            # - Puntaje SMART bajo (< 3)
            # - Confunde actividad logistica con objetivo
            # - Objetivo repetido (copy-paste) en el historial
            # - Objetivo generico o vacio
            if prev.get("_Obj_Generico", True) or smart_prev_pts < 3 or dup_prev or "Confunde Actividad" in cal_prev_txt:
                estado = "No evaluable"
                razones_no_eval = []
                if prev.get("_Obj_Generico", True) or smart_prev_pts < 3:
                    razones_no_eval.append(f"Objetivo previo de baja calidad (SMART {smart_prev_pts}/5)")
                if "Confunde Actividad" in cal_prev_txt:
                    razones_no_eval.append("confunde actividad logística con objetivo")
                if dup_prev:
                    razones_no_eval.append("objetivo previo repetido/copy-paste")
                if not razones_no_eval and alertas_prev:
                    razones_no_eval.append(str(alertas_prev[0]))
                motivo = "No evaluable por calidad de objetivo previo: " + "; ".join(razones_no_eval)
            elif not curr.get("_Com_Norm", "") or curr.get("_Com_Repetido", False):
                estado = "No evaluable"
                motivo = "Comentario actual vacío o repetido (copy-paste)"
            else:
                prods_prev = {norm_text(p) for p in re.split(r"[,;/]+", str(prev.get("_Productos_Vis", ""))) if norm_text(p)}
                prods_curr = {norm_text(p) for p in re.split(r"[,;/]+", str(curr.get("_Productos_Vis", ""))) if norm_text(p)}
                stop_w = {"para", "como", "con", "del", "las", "los", "que", "por", "visita", "medico", "paciente"}
                obj_tokens = {w for w in re.findall(r"[a-z0-9]{4,}", norm_text(obj_prev)) if w not in stop_w}
                com_tokens = {w for w in re.findall(r"[a-z0-9]{4,}", str(curr.get("_Com_Norm", ""))) if w not in stop_w}

                prod_match = bool(prods_prev and prods_curr and (prods_prev & prods_curr)) or any(
                    tok in norm_text(curr.get("_Productos_Vis", "")) or tok in str(curr.get("_Com_Norm", ""))
                    for tok in obj_tokens
                    if len(tok) >= 5
                )
                sem_match = len(obj_tokens & com_tokens) >= 1

                if prod_match and sem_match:
                    estado = "Alineada"
                    motivo = "Coherencia de foco/producto y seguimiento temático"
                elif prod_match or sem_match:
                    estado = "Alineación parcial"
                    motivo = "Continuidad parcial (foco o seguimiento incompleto)"
                else:
                    estado = "Desviada / Sin seguimiento"
                    motivo = "Sin coincidencia clara con objetivo o producto previo"

                if cambio_rep and estado != "Alineada":
                    motivo += " · Relevo de representante"

        act_cls = curr.get("_Actitud_Clas", "Sin registro")
        transitions.append(
            {
                "Visita_#": idx + 1,
                "Ciclo": curr.get("Ciclo_Clean", ""),
                "Fecha_Visita": curr.get("Fecha_Str", ""),
                "Cod_Visita": curr.get("Cod_Visita", ""),
                "Representante": curr.get("Representante", ""),
                "Acompanada": curr.get("Visita_Acompanada", ""),
                "Productos": curr.get("_Productos_Vis", ""),
                "Material": curr.get("_Materiales_Vis", ""),
                "Actitud": act_cls,
                "Actitud_Nivel": ATTITUDE_RANK_MAP.get(act_cls, 0),
                "Comentario": str(curr.get("Comentario", "") or "").strip(),
                "Objetivo_Actual": str(curr.get("Objetivo", "") or "").strip(),
                "Objetivo_Previo": obj_prev,
                "Smart_Prev_Puntaje": smart_prev_pts,
                "Calidad_Prev_Obj": cal_prev_txt,
                "Estado_Alineacion": estado,
                "Motivo_Alineacion": motivo,
            }
        )
    return pd.DataFrame(transitions)


@st.cache_data(show_spinner=False)
def compute_all_transitions_summary(df_unique_visits, cycles_tuple):
    if df_unique_visits is None or len(df_unique_visits) == 0:
        return pd.DataFrame(), pd.DataFrame()
    cycles_set = set(cycles_tuple)
    df_sub = df_unique_visits[df_unique_visits["Ciclo_Clean"].isin(cycles_set)].copy() if "Ciclo_Clean" in df_unique_visits.columns else df_unique_visits.copy()
    all_trans = []
    for (c_norm, rep_norm), grp in df_sub.groupby(["Cod_Norm", "Rep_Norm"], dropna=False):
        t_df = evaluate_transitions_for_physician(grp)
        if len(t_df) > 0:
            t_df["Cod_Norm"] = c_norm
            t_df["Rep_Norm"] = rep_norm
            all_trans.append(t_df)
    if not all_trans:
        return pd.DataFrame(), pd.DataFrame()
    df_all_t = pd.concat(all_trans, ignore_index=True)
    agg_med = (
        df_all_t.groupby(["Cod_Norm", "Rep_Norm"], as_index=False)
        .agg(
            Total_Visitas_Aud=("Visita_#", "count"),
            Visitas_Alineadas=("Estado_Alineacion", lambda s: int((s == "Alineada").sum())),
            Visitas_Parciales=("Estado_Alineacion", lambda s: int((s == "Alineación parcial").sum())),
            Visitas_Desviadas=("Estado_Alineacion", lambda s: int((s == "Desviada / Sin seguimiento").sum())),
            Visitas_No_Eval=("Estado_Alineacion", lambda s: int((s == "No evaluable").sum())),
            Ultima_Actitud=("Actitud", lambda s: s.iloc[-1] if len(s) else "Sin registro"),
            Actitud_Promedio_Num=("Actitud_Nivel", "mean"),
        )
    )
    agg_med["Actitud_Promedio_Num"] = agg_med["Actitud_Promedio_Num"].round(2)
    return df_all_t, agg_med



# ==============================================================================
# EVALUACION DE CALIDAD DE OBJETIVOS (SMART, LOGISTICA VS COMPORTAMIENTO, DUP)
# ==============================================================================
PALABRAS_PROHIBIDAS_OBJ = [
    "", "-", "nan", "none", "nat", "0", "ok", "bien",
]

PALABRAS_ACTIVIDADES = [
    "entregar", "visitar", "saludar", "llamar",
    "dejar", "muestra", "material", "obsequio",
]

KEYWORDS_SPECIFIC = [
    "producto", "estudio", "portafolio", "tratamiento", "dosis",
    "pacientes", "protocolo", "receta", "prescrip",
]

KEYWORDS_MEASURABLE = [
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
    "aumentar", "incrementar", "reducir", "veces",
    "pacientes", "semanales", "mensuales",
]

KEYWORDS_RELEVANT = [
    "iniciar", "reiniciar", "aumentar", "sostener", "mantener",
    "reemplazar", "posicionar", "evaluar", "prescripción",
    "uso", "guía", "institucional",
]

KEYWORDS_TIMEBOUND = [
    "próxima visita", "proxima visita", "mes", "trimestre",
    "junio", "julio", "agosto", "septiembre", "octubre",
    "noviembre", "diciembre", "fecha", "próximo",
]

KEYWORDS_COMPORTAMENTALES_OBJ = [
    "iniciar", "reiniciar", "aumentar", "sostener", "mantener",
    "reemplazar", "posicionar", "evaluar", "prescripción", "uso",
]


def evaluar_smart_objetivo(texto_objetivo) -> dict:
    txt = "" if texto_objetivo is None or pd.isna(texto_objetivo) else str(texto_objetivo).strip()
    t_low = txt.lower().strip()

    if t_low in PALABRAS_PROHIBIDAS_OBJ or len(txt) < 8:
        return {
            "Smart_Puntaje": 0,
            "Smart_Nivel": "No Definido / Vacío",
            "Smart_Detalle": "S(-), M(-), A(-), R(-), T(-)",
            "Calidad_Redaccion_Obj": "Alerta: Sin Objetivo Definido",
            "Justificacion_Redaccion_Obj": "El campo de objetivo está vacío, es demasiado corto o no especifica el comportamiento esperado.",
            "Alertas_Calidad_Obj": ["Sin objetivo o redacción insuficiente (< 8 caracteres)"],
        }

    puntos = 0
    detalles = []
    alertas = []

    if any(w in t_low for w in KEYWORDS_SPECIFIC):
        puntos += 1
        detalles.append("S(+)")
    else:
        detalles.append("S(-)")
        alertas.append("Falta foco clínico/producto específico (S)")

    if any(w in t_low for w in KEYWORDS_MEASURABLE):
        puntos += 1
        detalles.append("M(+)")
    else:
        detalles.append("M(-)")
        alertas.append("Sin criterio cuantificable o frecuencia (M)")

    es_actividad_logistica = any(t_low.startswith(act) for act in PALABRAS_ACTIVIDADES)
    if not es_actividad_logistica:
        puntos += 1
        detalles.append("A(+)")
    else:
        detalles.append("A(-) [Confunde Actividad Logística]")
        alertas.append("Confunde actividad logística con objetivo comportamental (A)")

    tiene_comportamiento = any(w in t_low for w in KEYWORDS_RELEVANT)
    if tiene_comportamiento:
        puntos += 1
        detalles.append("R(+)")
    else:
        detalles.append("R(-)")
        alertas.append("Falta verbo/acción de cambio prescriptivo o posicionamiento (R)")

    if any(w in t_low for w in KEYWORDS_TIMEBOUND):
        puntos += 1
        detalles.append("T(+)")
    else:
        detalles.append("T(-)")
        alertas.append("Sin horizonte temporal definido (T)")

    if puntos <= 2:
        nivel_smart = "0-2 Puntos: Bajo"
    elif puntos <= 4:
        nivel_smart = "3-4 Puntos: Aceptable"
    else:
        nivel_smart = "5 Puntos: Excelente (SMART)"

    if es_actividad_logistica:
        calidad_redaccion = "Alerta: Confunde Actividad con Objetivo"
        justificacion_redaccion = "Describe una tarea logística en lugar de definir un comportamiento clínico SMART."
    elif any(w in t_low for w in KEYWORDS_COMPORTAMENTALES_OBJ):
        calidad_redaccion = "Alta Calidad (Comportamental SMART)"
        justificacion_redaccion = "El objetivo está formulado como un cambio de comportamiento prescriptivo."
    else:
        calidad_redaccion = "Regular (Objetivo Poco Específico)"
        justificacion_redaccion = "El objetivo menciona una intención pero carece de precisión conductual o clínica."

    return {
        "Smart_Puntaje": puntos,
        "Smart_Nivel": nivel_smart,
        "Smart_Detalle": ", ".join(detalles),
        "Calidad_Redaccion_Obj": calidad_redaccion,
        "Justificacion_Redaccion_Obj": justificacion_redaccion,
        "Alertas_Calidad_Obj": alertas,
    }


def evaluar_calidad_objetivos_medico(
    df_medico: pd.DataFrame,
    col_objetivo: str = "Objetivo_Actual",
    col_representante: str = "Representante",
    min_longitud_dup: int = 6,
) -> tuple[pd.DataFrame, dict]:
    df_out = df_medico.copy()

    if col_objetivo not in df_out.columns:
        df_out[col_objetivo] = ""

    eval_rows = df_out[col_objetivo].apply(evaluar_smart_objetivo)
    df_eval = pd.DataFrame(list(eval_rows), index=df_out.index)

    obj_clean = df_out[col_objetivo].fillna("").astype(str).str.strip().str.lower()

    if col_representante in df_out.columns:
        group_keys = [col_representante, "_Obj_Clean_Tmp"]
        df_tmp = pd.DataFrame({
            col_representante: df_out[col_representante].fillna("").astype(str).str.strip(),
            "_Obj_Clean_Tmp": obj_clean,
        }, index=df_out.index)
        conteo_dup = df_tmp.groupby(group_keys)["_Obj_Clean_Tmp"].transform("count")
    else:
        conteo_dup = obj_clean.map(obj_clean.value_counts())

    es_duplicado = (
        (~obj_clean.isin(PALABRAS_PROHIBIDAS_OBJ))
        & (obj_clean.str.len() >= min_longitud_dup)
        & (conteo_dup > 1)
    )

    df_eval["Es_Obj_Duplicado"] = es_duplicado
    df_eval["Repeticiones_Obj"] = conteo_dup.astype(int)

    def _agregar_alerta_dup(row):
        lista = list(row["Alertas_Calidad_Obj"])
        if row["Es_Obj_Duplicado"]:
            lista.append(f"Objetivo repetido ({int(row['Repeticiones_Obj'])} veces) [Copy-Paste]")
        return " | ".join(lista) if lista else "Sin alertas de calidad"

    df_eval["Alertas_Calidad_Obj_Texto"] = df_eval.apply(_agregar_alerta_dup, axis=1)

    for col in df_eval.columns:
        df_out[col] = df_eval[col]

    total_visitas = len(df_out)
    puntaje_promedio = round(float(df_out["Smart_Puntaje"].mean()), 2) if total_visitas > 0 else 0.0
    cant_excelentes = int((df_out["Smart_Puntaje"] == 5).sum())
    cant_aceptables = int(((df_out["Smart_Puntaje"] >= 3) & (df_out["Smart_Puntaje"] < 5)).sum())
    cant_bajos = int((df_out["Smart_Puntaje"] <= 2).sum())
    cant_duplicados = int(df_out["Es_Obj_Duplicado"].sum())

    resumen = {
        "total_objetivos_evaluados": total_visitas,
        "puntaje_smart_promedio": puntaje_promedio,
        "pct_smart_excelente": round(cant_excelentes / total_visitas * 100, 1) if total_visitas else 0.0,
        "cant_smart_excelente": cant_excelentes,
        "cant_smart_aceptable": cant_aceptables,
        "cant_smart_bajo": cant_bajos,
        "cant_objetivos_duplicados": cant_duplicados,
        "pct_objetivos_duplicados": round(cant_duplicados / total_visitas * 100, 1) if total_visitas else 0.0,
    }

    return df_out, resumen


def generate_physician_year_story(med_row, df_trans, cycles_sel, calidad_resumen=None):
    nombre = str(med_row.get("Nombre", "Médico") or "Médico").strip()
    codigo = str(med_row.get("Código", "-") or "-").strip()
    esp = str(med_row.get("Especialidad", "-") or "-").strip()
    cat = str(med_row.get("Categoría", "-") or "-").strip()
    rep = str(med_row.get("Representante", "-") or "-").strip()
    zona = str(med_row.get("Zona", "-") or "-").strip()

    cts_tot = int(med_row.get("Contactos_Activos", 0) or 0)
    vis_tot = int(med_row.get("Visitas_Reales", 0) or 0)
    pct_eff = float(med_row.get("Pct_Cumpl_Efectivo", 0.0) or 0.0)
    c_cumpl = int(med_row.get("Ciclos_Cumplidos", 0) or 0)
    c_act = int(med_row.get("Ciclos_Activos", 0) or 0)
    c_sin = int(med_row.get("Ciclos_Sin_Visita", 0) or 0)
    prio = str(med_row.get("Prioridad", "Media") or "Media")

    n_ciclos = len(cycles_sel) if cycles_sel else 0
    rango_ciclos = (
        f"{cycles_sel[0]} a {cycles_sel[-1]}"
        if n_ciclos >= 2
        else (cycles_sel[0] if n_ciclos == 1 else "el período")
    )

    if c_act > 0:
        frec_frase = (
            f"sumó <strong>{vis_tot} visitas reales</strong> frente a <strong>{cts_tot} contactos activos</strong> en {c_act} ciclos con actividad "
            f"(<strong>{pct_eff:.1f}%</strong> de cumplimiento efectivo; <strong>{c_cumpl}/{c_act}</strong> ciclos cumplidos"
            + (f" y <strong>{c_sin}</strong> sin visita" if c_sin > 0 else "")
            + ")"
        )
    else:
        frec_frase = (
            f"registró <strong>{vis_tot} visitas reales</strong> en los reportes detallados sin contactos activos positivos "
            f"reportados en el marco"
        )

    if df_trans is None or len(df_trans) == 0:
        return {
            "headline": f"Historia Anual · {nombre} ({codigo})",
            "prio": prio,
            "cobertura_html": f"En <strong>{rango_ciclos}</strong>, <strong>{nombre}</strong> (<em>{esp}</em> · Cat. <strong>{cat}</strong> · Rep. <strong>{rep}</strong> · Zona <strong>{zona}</strong>) {frec_frase}.",
            "cierre_html": "No hay visitas detalladas en el período seleccionado para auditar el cierre del objetivo anterior.",
            "estado_tag": "Sin visitas en detalle",
            "estado_tone": "neu",
            "action_html": f"Definir un objetivo claro desde la próxima visita para <strong>{nombre}</strong> y verificar su cierre en el siguiente contacto.",
        }

    eval_df = df_trans[df_trans["Estado_Alineacion"] != "No evaluable"]
    n_eval = len(eval_df)
    n_al = int((df_trans["Estado_Alineacion"] == "Alineada").sum())
    n_par = int((df_trans["Estado_Alineacion"] == "Alineación parcial").sum())
    n_desv = int((df_trans["Estado_Alineacion"] == "Desviada / Sin seguimiento").sum())
    n_no_eval = int((df_trans["Estado_Alineacion"] == "No evaluable").sum())

    if n_eval > 0:
        pct_cierre = round((n_al / n_eval) * 100.0)
        if pct_cierre >= 70 and n_desv == 0:
            cierre_frase = (
                f"<strong>Sí hubo cierre consistente del objetivo anterior:</strong> <strong>{n_al} de {n_eval}</strong> "
                f"transiciones evaluables (<strong>{pct_cierre}%</strong>) retomaron y cerraron el objetivo previo"
                + (f" (además de {n_par} con seguimiento parcial)" if n_par > 0 else "")
                + "."
            )
            estado_tag = "Cierre consistente"
            estado_tone = "ok"
        elif (n_al + n_par) >= n_eval * 0.5 and n_desv <= 1:
            cierre_frase = (
                f"<strong>Cierre parcial/irregular del objetivo anterior:</strong> de <strong>{n_eval}</strong> transiciones evaluables, "
                f"<strong>{n_al}</strong> cerraron con claridad el objetivo previo, <strong>{n_par}</strong> lo retomaron "
                f"a medias y <strong>{n_desv}</strong> quedaron sin cierre ni seguimiento."
            )
            estado_tag = "Cierre parcial"
            estado_tone = "warn"
        else:
            cierre_frase = (
                f"<strong>Falta de cierre del objetivo anterior:</strong> en <strong>{n_desv} de {n_eval}</strong> "
                f"transiciones evaluables hubo desvío o falta de seguimiento frente al objetivo previo (frente a "
                f"<strong>{n_al}</strong> cerradas y <strong>{n_par}</strong> parciales)."
            )
            estado_tag = "Cierre deficiente"
            estado_tone = "bad"
    else:
        pct_cierre = 0
        cierre_frase = (
            f"De <strong>{len(df_trans)} visitas</strong>, <strong>{n_no_eval}</strong> no permitieron auditar el cierre del objetivo anterior "
            f"(por ser la primera visita, tener objetivo previo con baja calidad SMART/actividad logística/duplicado o comentarios repetidos/vacíos)."
        )
        estado_tag = "Base no evaluable"
        estado_tone = "neu"

    last_row = df_trans.iloc[-1]
    last_obj_prev = str(last_row.get("Objetivo_Previo", "") or "").strip()
    last_estado = str(last_row.get("Estado_Alineacion", "No evaluable") or "No evaluable")
    last_obj_curr = str(last_row.get("Objetivo_Actual", "") or "").strip()
    act_first = str(df_trans.iloc[0].get("Actitud", "Sin registro"))
    act_last = str(last_row.get("Actitud", "Sin registro"))

    if last_obj_prev and last_estado != "No evaluable":
        cierre_detalle = (
            f"Última transición auditada: el objetivo previo <em>«{last_obj_prev}»</em> quedó en <strong>{last_estado}</strong>."
        )
    elif last_obj_prev:
        cierre_detalle = (
            f"Último objetivo previo registrado: <em>«{last_obj_prev}»</em> (transición: <strong>{last_estado}</strong>)."
        )
    else:
        cierre_detalle = "Sin objetivo previo específico registrado en la última transición."

    if act_first == act_last:
        act_frase = f"Actitud médica estable en <strong>{act_last}</strong>."
    else:
        act_frase = f"Actitud médica: pasó de <strong>{act_first}</strong> a <strong>{act_last}</strong>."

    if n_desv > 0 or (n_eval > 0 and pct_cierre < 60):
        accion_html = (
            f"Exigir que la próxima visita abra verificando y cerrando el objetivo anterior antes de plantear uno nuevo"
            + (f" (<em>«{last_obj_curr}»</em>)." if last_obj_curr else ".")
        )
    else:
        accion_html = (
            f"Mantener la disciplina de cierre del objetivo previo y avanzar al siguiente paso"
            + (f" (<em>«{last_obj_curr}»</em>)." if last_obj_curr else ".")
        )

    cobertura_html = (
        f"En <strong>{rango_ciclos}</strong>, <strong>{nombre}</strong> "
        f"(<em>{esp}</em> · Cat. <strong>{cat}</strong> · Rep. <strong>{rep}</strong> · Zona <strong>{zona}</strong>) {frec_frase}."
    )
    cierre_html = f"{cierre_frase} {cierre_detalle} {act_frase}"

    calidad_html = ""
    if calidad_resumen and calidad_resumen.get("total_objetivos_evaluados", 0) > 0:
        prom_s = calidad_resumen.get("puntaje_smart_promedio", 0.0)
        n_exc = calidad_resumen.get("cant_smart_excelente", 0)
        n_acep = calidad_resumen.get("cant_smart_aceptable", 0)
        n_bajo = calidad_resumen.get("cant_smart_bajo", 0)
        n_dup = calidad_resumen.get("cant_objetivos_duplicados", 0)
        tot_o = calidad_resumen.get("total_objetivos_evaluados", 0)
        calidad_html = (
            f"Calidad de redacción de objetivos (SMART 0-5): promedio <strong>{prom_s:.2f}/5</strong> "
            f"en <strong>{tot_o}</strong> objetivos (<strong>{n_exc}</strong> excelentes, <strong>{n_acep}</strong> aceptables, "
            f"<strong>{n_bajo}</strong> bajos"
            + (f" y <strong>{n_dup}</strong> repetidos/copy-paste" if n_dup > 0 else "")
            + ")."
        )

    return {
        "headline": f"Historia Anual · {nombre} ({codigo})",
        "prio": prio,
        "cobertura_html": cobertura_html,
        "cierre_html": cierre_html,
        "calidad_html": calidad_html,
        "estado_tag": estado_tag,
        "estado_tone": estado_tone,
        "action_html": accion_html,
    }

st.markdown(
    """
    <div class="ph-header">
        <h1 class="ph-title">Pharmadvisor · Historia Anual del Médico</h1>
        <span class="ph-sub">Marco y contactos activos por ciclo (frecuencia_visita.xlsx) + Cantidad y detalle de visitas (reportes detallados 2026-*.xls)</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.header("1. Carga de Archivos")
up_freq = st.sidebar.file_uploader("Marco y Contactos por Ciclo (frecuencia_visita.xlsx)", type=["xlsx", "xls"], key="up_freq")
up_det = st.sidebar.file_uploader("Reportes Detallados de Visitas (2026-*.xls / .xlsx / .csv)", type=["xls", "xlsx", "csv"], accept_multiple_files=True, key="up_det")

freq_bytes = up_freq.getvalue() if up_freq is not None else None
freq_name = up_freq.name if up_freq is not None else "frecuencia_visita.xlsx"
df_base, meta_info, ordered_cycles = load_frecuencia_base(freq_bytes, freq_name)

det_tuple = tuple((f.name, f.getvalue()) for f in up_det) if up_det else None
df_det = load_detail_visits(det_tuple)
df_unique_visits = build_unique_visits_table(df_det)

if df_base is None or len(df_base) == 0:
    st.error("No se pudo cargar el archivo base `frecuencia_visita.xlsx`. Súbelo en la barra lateral para comenzar.")
    st.stop()

if meta_info:
    st.caption(
        f"**Marco base:** {meta_info.get('Nivel geográfico', '-')} | "
        f"**Ciclos:** {meta_info.get('Ciclos', ', '.join(ordered_cycles))} | "
        f"**Fuerzas:** {meta_info.get('Fuerzas', 'Todas')}"
    )

st.sidebar.header("2. Filtros en Cascada")
df_f = df_base.copy()

for col_name, label in [
    ("Línea", "Línea"),
    ("Distrito", "Distrito"),
    ("Zona", "Zona"),
    ("Representante", "Representante"),
    ("Especialidad", "Especialidad"),
    ("Categoría", "Categoría"),
    ("Estado", "Estado"),
]:
    if col_name in df_f.columns:
        opts = sorted([str(x) for x in df_f[col_name].dropna().unique() if str(x).strip()])
        if opts:
            sel = st.sidebar.multiselect(label, options=opts, default=opts, key=f"flt_{col_name}")
            if sel:
                df_f = df_f[df_f[col_name].astype(str).isin(sel)]

cycles_sel = st.sidebar.multiselect(
    "Ciclos a evaluar",
    options=ordered_cycles,
    default=ordered_cycles,
    key="flt_cycles",
)
if not cycles_sel:
    cycles_sel = ordered_cycles

visit_counts_map = {}
visit_dates_map = {}
visit_counts_by_cod = {}

if len(df_unique_visits) > 0 and "Ciclo_Clean" in df_unique_visits.columns:
    df_v_sel = df_unique_visits[df_unique_visits["Ciclo_Clean"].isin(cycles_sel)].copy()
    for (mr_key, cyc), grp in df_v_sel.groupby(["Medico_Rep_Key", "Ciclo_Clean"]):
        visit_counts_map[(mr_key, cyc)] = len(grp)
        dts = sorted({d for d in grp["Fecha_Str"].dropna().tolist() if d})
        visit_dates_map[(mr_key, cyc)] = dts
    for (c_norm, cyc), grp in df_v_sel.groupby(["Cod_Norm", "Ciclo_Clean"]):
        visit_counts_by_cod[(c_norm, cyc)] = len(grp)


def compute_metrics(row):
    mr_key = row["Medico_Rep_Key"]
    c_norm = row["Cod_Norm"]
    c_map = row["_cycle_contacts"]
    v_map = row["_cycle_vac"]

    contactos_tot = 0
    visitas_tot = 0
    eff_sum = 0.0
    cumplidos = 0
    parciales = 0
    sin_visita = 0
    ciclos_activos = 0

    per_cycle_visits = {}
    per_cycle_dates = {}

    for cyc in cycles_sel:
        cts = int(c_map.get(cyc, 0) or 0)
        is_vac = bool(v_map.get(cyc, False))

        if (mr_key, cyc) in visit_counts_map:
            vis = int(visit_counts_map[(mr_key, cyc)])
            dts = visit_dates_map.get((mr_key, cyc), [])
        elif (c_norm, cyc) in visit_counts_by_cod:
            vis = int(visit_counts_by_cod[(c_norm, cyc)])
            dts = []
        else:
            vis = 0
            dts = []

        per_cycle_visits[cyc] = vis
        per_cycle_dates[cyc] = dts

        if not is_vac and cts > 0:
            ciclos_activos += 1
            contactos_tot += cts
            visitas_tot += vis
            eff_sum += min(vis, cts) / cts
            if vis >= cts:
                cumplidos += 1
            elif vis > 0:
                parciales += 1
            else:
                sin_visita += 1
        elif not is_vac:
            visitas_tot += vis
            if vis > 0:
                cumplidos += 1

    pct_eff = (eff_sum / ciclos_activos * 100.0) if ciclos_activos > 0 else 0.0
    return pd.Series([
        contactos_tot,
        visitas_tot,
        round(pct_eff, 1),
        cumplidos,
        parciales,
        sin_visita,
        ciclos_activos,
        per_cycle_visits,
        per_cycle_dates,
    ])


df_f[
    [
        "Contactos_Activos",
        "Visitas_Reales",
        "Pct_Cumpl_Efectivo",
        "Ciclos_Cumplidos",
        "Ciclos_Parciales",
        "Ciclos_Sin_Visita",
        "Ciclos_Activos",
        "_cycle_visits",
        "_cycle_visit_dates",
    ]
] = df_f.apply(compute_metrics, axis=1)


def assign_priority(r):
    cat = norm_text(r.get("Categoría", ""))
    is_high_cat = any(k in cat for k in ["top", "aaa", "aa", "a+"])
    if (is_high_cat and r["Ciclos_Sin_Visita"] >= 1) or (r["Ciclos_Activos"] > 0 and r["Pct_Cumpl_Efectivo"] < 60):
        return "Alta"
    if r["Ciclos_Activos"] > 0 and (r["Pct_Cumpl_Efectivo"] < 90 or r["Ciclos_Parciales"] > 0):
        return "Media"
    return "Baja"


df_f["Prioridad"] = df_f.apply(assign_priority, axis=1)

df_all_trans, df_agg_med = compute_all_transitions_summary(df_unique_visits, tuple(cycles_sel))
if len(df_agg_med) > 0:
    df_f = pd.merge(df_f, df_agg_med, on=["Cod_Norm", "Rep_Norm"], how="left")
    for col_int in ["Total_Visitas_Aud", "Visitas_Alineadas", "Visitas_Parciales", "Visitas_Desviadas", "Visitas_No_Eval"]:
        if col_int in df_f.columns:
            df_f[col_int] = df_f[col_int].fillna(0).astype(int)
    if "Ultima_Actitud" in df_f.columns:
        df_f["Ultima_Actitud"] = df_f["Ultima_Actitud"].fillna("Sin registro")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Médicos en Marco", f"{len(df_f):,}")
k2.metric("Contactos Activos (# Cts)", f"{int(df_f['Contactos_Activos'].sum()):,}")
k3.metric("Visitas Reales (Detalle)", f"{int(df_f['Visitas_Reales'].sum()):,}")
k4.metric("Cumpl. Efectivo Promedio", f"{df_f['Pct_Cumpl_Efectivo'].mean():.1f}%" if len(df_f) else "0.0%")
k5.metric("Prioridad Alta", f"{int((df_f['Prioridad'] == 'Alta').sum()):,}")

st.markdown("---")

tab_ficha, tab_matriz, tab_graficos, tab_detalle = st.tabs([
    "1. Ficha Anual y Línea de Tiempo del Médico",
    "2. Matriz de Contactos vs. Visitas y Priorización",
    "3. Evolución de Actitud y Alineación (Médico / Rep)",
    "4. Detalle de Visitas",
])

with tab_ficha:
    if len(df_f) == 0:
        st.info("No hay médicos que coincidan con los filtros seleccionados.")
    else:
        df_f = df_f.copy()
        df_f["Etiqueta_Selector"] = (
            df_f["Nombre"].astype(str)
            + " | Cod: "
            + df_f["Código"].astype(str)
            + " | Rep: "
            + df_f["Representante"].astype(str)
            + " | Cat: "
            + df_f["Categoría"].fillna("-").astype(str)
            + " | Prioridad: "
            + df_f["Prioridad"].astype(str)
        )
        sel_label = st.selectbox("Selecciona un médico del marco:", options=df_f["Etiqueta_Selector"].tolist())
        med_row = df_f[df_f["Etiqueta_Selector"] == sel_label].iloc[0]

        c_a, c_b, c_c, c_d = st.columns(4)
        c_a.markdown(f"**Médico:** {med_row.get('Nombre', '-')} (`{med_row.get('Código', '-')}`)")
        c_b.markdown(f"**Especialidad / Cat:** {med_row.get('Especialidad', '-')} | **{med_row.get('Categoría', '-')}**")
        c_c.markdown(f"**Representante / Zona:** {med_row.get('Representante', '-')} | {med_row.get('Zona', '-')}")
        c_d.markdown(f"**Alta / Panel / Estado:** {med_row.get('Ciclo Alta', '-')} | {med_row.get('Ingreso al panel', '-')} | {med_row.get('Estado', '-')}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Visitas Reales / Contactos Activos", f"{int(med_row['Visitas_Reales'])} / {int(med_row['Contactos_Activos'])}")
        m2.metric("Cumplimiento Efectivo", f"{med_row['Pct_Cumpl_Efectivo']}%")
        m3.metric("Ciclos Cumplidos", f"{int(med_row['Ciclos_Cumplidos'])} / {int(med_row['Ciclos_Activos'])}")
        m4.metric("Prioridad de Revisión", med_row["Prioridad"])

        df_m_u = pd.DataFrame()
        if len(df_unique_visits) > 0:
            mr_key = med_row["Medico_Rep_Key"]
            c_norm = med_row["Cod_Norm"]
            df_m_u = df_unique_visits[
                (df_unique_visits["Medico_Rep_Key"] == mr_key)
                & (df_unique_visits["Ciclo_Clean"].isin(cycles_sel))
            ].copy()
            if len(df_m_u) == 0 and c_norm:
                df_m_u = df_unique_visits[
                    (df_unique_visits["Cod_Norm"] == c_norm)
                    & (df_unique_visits["Ciclo_Clean"].isin(cycles_sel))
                ].copy()

        df_trans = evaluate_transitions_for_physician(df_m_u)
        calidad_resumen = {}
        if len(df_trans) > 0:
            df_trans, calidad_resumen = evaluar_calidad_objetivos_medico(
                df_trans,
                col_objetivo="Objetivo_Actual",
                col_representante="Representante",
            )
        story_obj = generate_physician_year_story(med_row, df_trans, cycles_sel, calidad_resumen=calidad_resumen)

        _tone_cls = {
            "ok": "badge-ok",
            "warn": "badge-warn",
            "bad": "badge-bad",
            "neu": "badge-neu",
        }.get(story_obj.get("estado_tone", "neu"), "badge-neu")

        st.markdown(
            f"""
            <div class="story-card">
                <div class="story-top">
                    <div class="story-title">{story_obj["headline"]}</div>
                    <div class="story-badges">
                        <span class="{_tone_cls}">{story_obj["estado_tag"]}</span>
                        <span class="badge-prio">Prioridad: {story_obj["prio"]}</span>
                    </div>
                </div>
                <div class="story-grid">
                    <div class="story-block">
                        <div class="story-label">Cobertura y Frecuencia Anual</div>
                        <div class="story-text">{story_obj["cobertura_html"]}</div>
                    </div>
                    <div class="story-block">
                        <div class="story-label">Cierre de Objetivo Anterior y Actitud</div>
                        <div class="story-text">{story_obj["cierre_html"]}</div>
                    </div>
                    {f'<div class="story-block"><div class="story-label">Calidad de Objetivos Planteados (SMART)</div><div class="story-text">{story_obj["calidad_html"]}</div></div>' if story_obj.get("calidad_html") else ''}
                </div>
                <div class="story-action">
                    <div class="story-label" style="color:#F9A8D4;margin-bottom:3px;">Próxima Visita</div>
                    <div>{story_obj["action_html"]}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### Carretele por Ciclo y Continuidad del Relato entre Ciclos")
        st.caption("Desliza horizontalmente para recorrer cada ciclo y ver si entre un ciclo y el siguiente hubo continuidad del relato o quiebre/sin base.")

        # Resumir por ciclo los objetivos y estados de alineacion evaluados en df_trans
        cyc_trans_info = {}
        if df_trans is not None and len(df_trans) > 0:
            for c_val, grp_c in df_trans.groupby("Ciclo", sort=False):
                c_key = str(c_val).strip()
                objs_c = [str(x).strip() for x in grp_c["Objetivo_Actual"].tolist() if str(x).strip()]
                est_c = grp_c["Estado_Alineacion"].tolist()
                act_c = grp_c["Actitud"].tolist()
                cyc_trans_info[c_key] = {
                    "ultimo_obj": objs_c[-1] if objs_c else "Sin objetivo registrado",
                    "ultima_act": act_c[-1] if act_c else "Sin registro",
                    "estados": est_c,
                }

        reel_chunks = []
        for idx_c, cyc in enumerate(cycles_sel):
            cts = int(med_row["_cycle_contacts"].get(cyc, 0) or 0)
            vis = int(med_row["_cycle_visits"].get(cyc, 0) or 0)
            dts = med_row["_cycle_visit_dates"].get(cyc, [])
            is_vac = bool(med_row["_cycle_vac"].get(cyc, False))

            if is_vac:
                badge = "<span class='badge-neu'>VAC</span>"
            elif cts > 0 and vis >= cts:
                badge = "<span class='badge-ok'>Cumplido</span>"
            elif vis > 0:
                badge = "<span class='badge-warn'>Parcial</span>"
            elif cts > 0:
                badge = "<span class='badge-bad'>Sin visita</span>"
            else:
                badge = "<span class='badge-neu'>0 Cts</span>"

            fechas_txt = ", ".join(dts) if dts else ("Sin visitas en reporte detallado" if not is_vac else "Vacaciones")
            info_c = cyc_trans_info.get(str(cyc).strip(), {})
            obj_c = info_c.get("ultimo_obj", "Sin objetivo en detalle")
            act_c_lbl = info_c.get("ultima_act", "Sin registro")

            card_html = f"""
            <div class="reel-item">
                <div class="reel-card">
                    <div>
                        <div class="reel-card-hdr">
                            <span class="reel-cyc">Ciclo {cyc}</span>
                            {badge}
                        </div>
                        <div class="reel-meta">Visitas: <strong>{vis}</strong> · # Cts: <strong>{cts}</strong> · Actitud: <strong>{act_c_lbl}</strong></div>
                        <div class="reel-obj"><strong>Objetivo:</strong> <em>{obj_c}</em></div>
                    </div>
                    <div class="reel-dates"><strong>Fechas:</strong> {fechas_txt}</div>
                </div>
            """

            if idx_c < len(cycles_sel) - 1:
                nxt_cyc = cycles_sel[idx_c + 1]
                nxt_info = cyc_trans_info.get(str(nxt_cyc).strip(), {})
                nxt_estados = nxt_info.get("estados", [])

                if "Alineada" in nxt_estados:
                    b_cls = "bridge-ok"
                    b_txt = "Continuidad clara"
                    arr_col = "#2ECC71"
                elif "Alineación parcial" in nxt_estados:
                    b_cls = "bridge-warn"
                    b_txt = "Continuidad parcial"
                    arr_col = "#F39C12"
                elif "Desviada / Sin seguimiento" in nxt_estados:
                    b_cls = "bridge-bad"
                    b_txt = "Quiebre / Sin cierre"
                    arr_col = "#E74C3C"
                else:
                    b_cls = "bridge-neu"
                    b_txt = "Sin base / No eval."
                    arr_col = "#94A3B8"

                card_html += f"""
                <div class="reel-bridge" title="Transición hacia {nxt_cyc}">
                    <span class="reel-arrow" style="color:{arr_col};">→</span>
                    <span class="reel-bridge-lbl {b_cls}">{b_txt}</span>
                </div>
                """

            card_html += "</div>"
            reel_chunks.append(card_html)

        st.markdown(
            f'<div class="reel-wrap">{"".join(reel_chunks)}</div>',
            unsafe_allow_html=True,
        )

        st.markdown("### Detalle de Visitas y Evaluación de Alineación (Visita n → Visita n+1)")
        if len(df_trans) > 0:
            g_col1, g_col2 = st.columns(2)
            with g_col1:
                fig_med_act = px.line(
                    df_trans,
                    x="Visita_#",
                    y="Actitud_Nivel",
                    markers=True,
                    hover_data=["Ciclo", "Fecha_Visita", "Actitud", "Productos"],
                    template="plotly_dark",
                    title="Evolución de Actitud Médica por Visita",
                )
                fig_med_act.update_layout(
                    paper_bgcolor="#1C202C",
                    plot_bgcolor="#273044",
                    height=300,
                    yaxis=dict(tickmode="array", tickvals=[0, 1, 2, 3, 5], ticktext=["Sin reg.", "Objeción", "Escépt./Evas.", "Indiferencia", "Aceptación"], range=[-0.5, 5.5]),
                )
                st.plotly_chart(fig_med_act, use_container_width=True)

            with g_col2:
                al_cnt = df_trans["Estado_Alineacion"].value_counts().reset_index()
                al_cnt.columns = ["Estado_Alineacion", "Cantidad"]
                fig_med_al = px.bar(
                    al_cnt,
                    x="Estado_Alineacion",
                    y="Cantidad",
                    color="Estado_Alineacion",
                    color_discrete_map=ALIGNMENT_COLOR_MAP,
                    text="Cantidad",
                    template="plotly_dark",
                    title="Distribución de Estados de Alineación (Médico)",
                )
                fig_med_al.update_traces(textposition="outside")
                fig_med_al.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=300, showlegend=False)
                st.plotly_chart(fig_med_al, use_container_width=True)

            cols_drop = [c for c in ["Actitud_Nivel", "Alertas_Calidad_Obj"] if c in df_trans.columns]
            st.dataframe(df_trans.drop(columns=cols_drop), use_container_width=True, hide_index=True)
        else:
            st.info("No hay visitas registradas en los reportes detallados para este médico en los ciclos seleccionados.")

with tab_matriz:
    st.subheader("Ranking de Médicos por Prioridad de Revisión")
    prio_order = {"Alta": 0, "Media": 1, "Baja": 2}
    df_rank = df_f.copy()
    df_rank["_p_ord"] = df_rank["Prioridad"].map(prio_order).fillna(3)
    df_rank = df_rank.sort_values(by=["_p_ord", "Pct_Cumpl_Efectivo", "Contactos_Activos"], ascending=[True, True, False])

    display_cols = [
        c
        for c in [
            "Prioridad",
            "Código",
            "Nombre",
            "Especialidad",
            "Categoría",
            "Representante",
            "Zona",
            "Contactos_Activos",
            "Visitas_Reales",
            "Pct_Cumpl_Efectivo",
            "Ciclos_Cumplidos",
            "Ciclos_Parciales",
            "Ciclos_Sin_Visita",
            "Visitas_Alineadas",
            "Visitas_Parciales",
            "Visitas_Desviadas",
            "Ultima_Actitud",
            "CV",
        ]
        if c in df_rank.columns
    ]
    st.dataframe(df_rank[display_cols], use_container_width=True, hide_index=True)

    csv_bytes = df_rank[display_cols].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Descargar Resumen Priorizado (CSV)",
        data=csv_bytes,
        file_name="resumen_anual_medicos_pharmadvisor.csv",
        mime="text/csv",
    )

with tab_graficos:
    st.subheader("Evolución de Actitud Médica y Estados de Alineación por Médico o Representante")
    if len(df_all_trans) == 0:
        st.info("No hay datos de visitas detalladas auditadas para los filtros y ciclos seleccionados.")
    else:
        valid_cods = set(df_f["Cod_Norm"].dropna())
        valid_reps = set(df_f["Rep_Norm"].dropna())
        df_t_f = df_all_trans[
            df_all_trans["Cod_Norm"].isin(valid_cods) & df_all_trans["Rep_Norm"].isin(valid_reps)
        ].copy()

        enfoque = st.radio(
            "Selecciona el nivel de agrupación para los gráficos:",
            ["Por Representante", "Por Médico (Top / Filtrado)"],
            horizontal=True,
            key="radio_enfoque_graficos",
        )

        if enfoque == "Por Representante":
            rep_labels = df_f[["Rep_Norm", "Representante"]].drop_duplicates().set_index("Rep_Norm")["Representante"].to_dict()
            df_t_f["Representante_Label"] = df_t_f["Rep_Norm"].map(rep_labels).fillna(df_t_f["Representante"])

            c_g1, c_g2 = st.columns(2)
            with c_g1:
                df_act_rep = df_t_f.groupby(["Representante_Label", "Actitud"], as_index=False).size().rename(columns={"size": "Visitas"})
                fig_act_rep = px.bar(
                    df_act_rep,
                    x="Visitas",
                    y="Representante_Label",
                    color="Actitud",
                    barmode="stack",
                    orientation="h",
                    color_discrete_map=ATTITUDE_COLOR_MAP,
                    template="plotly_dark",
                    title="Distribución de Actitud Médica por Representante",
                )
                fig_act_rep.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=max(420, df_act_rep["Representante_Label"].nunique() * 26), yaxis=dict(categoryorder="total ascending"))
                st.plotly_chart(fig_act_rep, use_container_width=True)

            with c_g2:
                df_al_rep = df_t_f.groupby(["Representante_Label", "Estado_Alineacion"], as_index=False).size().rename(columns={"size": "Transiciones"})
                fig_al_rep = px.bar(
                    df_al_rep,
                    x="Transiciones",
                    y="Representante_Label",
                    color="Estado_Alineacion",
                    barmode="stack",
                    orientation="h",
                    color_discrete_map=ALIGNMENT_COLOR_MAP,
                    template="plotly_dark",
                    title="Distribución de Estados de Alineación por Representante",
                )
                fig_al_rep.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=max(420, df_al_rep["Representante_Label"].nunique() * 26), yaxis=dict(categoryorder="total ascending"))
                st.plotly_chart(fig_al_rep, use_container_width=True)

            st.markdown("#### Evolución de Actitud por Ciclo (Filtro por Representante Seleccionado)")
            rep_options_list = sorted(df_t_f["Representante_Label"].dropna().unique().tolist())
            sel_rep_evol = st.selectbox(
                "Selecciona un representante para ver su evolución de actitud ciclo a ciclo:",
                options=rep_options_list,
                key="sel_rep_evol_ciclo",
            )
            df_t_rep_sel = df_t_f[df_t_f["Representante_Label"] == sel_rep_evol].copy()

            c_ev1, c_ev2 = st.columns([2, 1])
            with c_ev1:
                df_act_cyc_rep = (
                    df_t_rep_sel.groupby(["Ciclo", "Actitud"], as_index=False)
                    .size()
                    .rename(columns={"size": "Visitas"})
                )
                df_act_cyc_rep["_c_ord"] = df_act_cyc_rep["Ciclo"].apply(cycle_sort_key)
                df_act_cyc_rep = df_act_cyc_rep.sort_values("_c_ord")
                fig_cyc_evol = px.bar(
                    df_act_cyc_rep,
                    x="Ciclo",
                    y="Visitas",
                    color="Actitud",
                    barmode="stack",
                    color_discrete_map=ATTITUDE_COLOR_MAP,
                    template="plotly_dark",
                    title=f"Evolución de Actitud por Ciclo · {sel_rep_evol}",
                )
                fig_cyc_evol.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=360)
                st.plotly_chart(fig_cyc_evol, use_container_width=True)

            with c_ev2:
                df_score_cyc = (
                    df_t_rep_sel.groupby("Ciclo", as_index=False)
                    .agg(
                        Indice_Actitud_Prom=("Actitud_Nivel", "mean"),
                        Total_Visitas=("Visita_#", "count"),
                    )
                )
                df_score_cyc["_c_ord"] = df_score_cyc["Ciclo"].apply(cycle_sort_key)
                df_score_cyc = df_score_cyc.sort_values("_c_ord")
                df_score_cyc["Indice_Actitud_Prom"] = df_score_cyc["Indice_Actitud_Prom"].round(2)
                fig_idx_cyc = px.line(
                    df_score_cyc,
                    x="Ciclo",
                    y="Indice_Actitud_Prom",
                    markers=True,
                    hover_data=["Total_Visitas"],
                    template="plotly_dark",
                    title=f"Índice Promedio de Actitud · {sel_rep_evol}",
                )
                fig_idx_cyc.update_layout(
                    paper_bgcolor="#1C202C",
                    plot_bgcolor="#273044",
                    height=360,
                    yaxis=dict(range=[0, 5.2]),
                )
                st.plotly_chart(fig_idx_cyc, use_container_width=True)

        else:
            med_name_map = (
                df_f.assign(Med_Disp=df_f["Nombre"].astype(str) + " (" + df_f["Código"].astype(str) + ")")
                .drop_duplicates("Cod_Norm")
                .set_index("Cod_Norm")["Med_Disp"]
                .to_dict()
            )
            df_t_f["Medico_Label"] = df_t_f["Cod_Norm"].map(med_name_map).fillna(df_t_f["Cod_Norm"])
            top_n = st.slider("Cantidad de médicos a mostrar (por volumen de visitas):", min_value=5, max_value=30, value=15, step=5)
            top_meds = df_t_f["Medico_Label"].value_counts().head(top_n).index.tolist()
            df_t_med = df_t_f[df_t_f["Medico_Label"].isin(top_meds)]

            c_m1, c_m2 = st.columns(2)
            with c_m1:
                df_act_med = df_t_med.groupby(["Medico_Label", "Actitud"], as_index=False).size().rename(columns={"size": "Visitas"})
                fig_act_med = px.bar(
                    df_act_med,
                    x="Visitas",
                    y="Medico_Label",
                    color="Actitud",
                    barmode="stack",
                    orientation="h",
                    color_discrete_map=ATTITUDE_COLOR_MAP,
                    template="plotly_dark",
                    title="Actitud Médica Registrada por Médico",
                )
                fig_act_med.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=max(420, len(top_meds) * 28), yaxis=dict(categoryorder="total ascending"))
                st.plotly_chart(fig_act_med, use_container_width=True)

            with c_m2:
                df_al_med = df_t_med.groupby(["Medico_Label", "Estado_Alineacion"], as_index=False).size().rename(columns={"size": "Transiciones"})
                fig_al_med = px.bar(
                    df_al_med,
                    x="Transiciones",
                    y="Medico_Label",
                    color="Estado_Alineacion",
                    barmode="stack",
                    orientation="h",
                    color_discrete_map=ALIGNMENT_COLOR_MAP,
                    template="plotly_dark",
                    title="Estados de Alineación por Médico",
                )
                fig_al_med.update_layout(paper_bgcolor="#1C202C", plot_bgcolor="#273044", height=max(420, len(top_meds) * 28), yaxis=dict(categoryorder="total ascending"))
                st.plotly_chart(fig_al_med, use_container_width=True)

with tab_detalle:
    st.subheader("Visitas Únicas en Reportes Detallados")
    if len(df_unique_visits) > 0:
        df_d_view = df_unique_visits.copy()
        if "Ciclo_Clean" in df_d_view.columns and cycles_sel:
            df_d_view = df_d_view[df_d_view["Ciclo_Clean"].isin(cycles_sel)]
        st.caption(f"Visitas únicas en ciclos seleccionados: {len(df_d_view):,}")
        preview_cols = [
            c
            for c in [
                "Ciclo_Clean",
                "Cod_Visita",
                "Fecha_Str",
                "Hora_Digitado",
                "Representante",
                "Cod_Medico",
                "Medico_Nombre_Completo",
                "Especialidad",
                "Categoria",
                "_Productos_Vis",
                "Actitud_Comentario",
                "_Materiales_Vis",
                "Visita_Acompanada",
                "Comentario",
                "Objetivo",
            ]
            if c in df_d_view.columns
        ]
        st.dataframe(df_d_view[preview_cols].head(500), use_container_width=True, hide_index=True)
    else:
        st.info("No hay reportes detallados cargados.")
