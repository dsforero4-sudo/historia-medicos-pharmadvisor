# Historia Anual del Médico — Pharmadvisor

Aplicación web interactiva en **Streamlit** para auditar la historia anual de visitas médicas a partir de:
1. **Marco de médicos y contactos activos por ciclo (`frecuencia_visita.xlsx`):** Define el universo de médicos/registros a evaluar y el conteo de contactos activos (`# Cts zona`) y marcas como `VAC` por ciclo.
2. **Reportes detallados de visitas por ciclo (`2026-*.xls` / `.xlsx` / `.csv`):** Aporta la cantidad real de visitas (`Cod. visita` únicos), fechas efectivas de visita, productos impactados, actitud médica, comentarios y objetivos.

## Estructura del Repositorio

- `app_historia_medicos_pharmadvisor.py`: Aplicación principal en Streamlit (ficha anual y línea de tiempo por ciclo, matriz de contactos vs. visitas y priorización, gráficos de evolución de actitud y alineación por médico o representante, y tabla de visitas únicas).
- `requirements.txt`: Dependencias de Python necesarias para ejecutar la app local o en Streamlit Community Cloud.
- `.gitignore`: Reglas para ignorar archivos temporales, entornos virtuales y datos sensibles/locales.

## Ejecución Local

```bash
pip install -r requirements.txt
streamlit run app_historia_medicos_pharmadvisor.py
```

## Despliegue en Streamlit Community Cloud

1. Sube este repositorio a tu cuenta de GitHub.
2. En Streamlit Community Cloud, crea una nueva app apuntando al repositorio y al archivo `app_historia_medicos_pharmadvisor.py`.
3. Carga `frecuencia_visita.xlsx` y los reportes detallados (`2026-*.xls`) desde la barra lateral.
