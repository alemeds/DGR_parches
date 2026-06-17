# DGR_parches

## Índice de Automatizaciones

| Script / Módulo | Propósito | Dependencias |
|-----------------|-----------|--------------|
| app.py | App Streamlit para gestión de pedidos, con carga a Google Sheets vía cuenta de servicio | streamlit, Pillow, gspread, google-auth |

## Instalación y ejecución

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # completar con credenciales reales
streamlit run app.py
```
