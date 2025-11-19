# Plan de Cambios para KNN y Nueva UI

## Información Recopilada
- Archivos con referencias a XGBoost: app_streamlit.py, app.py, README.md, cuaderno_knn.ipynb
- UI actual: Tema oscuro en Streamlit, colores azules en React Native
- Funcionalidad a mantener: Pedir IP/puerto primero, luego datos de sensores, luego predecir

## Plan de Cambios
1. Cambiar todas las referencias de "XGBoost" a "KNN" en archivos relevantes
2. Actualizar UI para que parezca una app diferente:
   - Cambiar colores principales (de azul a verde)
   - Cambiar títulos y textos descriptivos
   - Mantener funcionalidad intacta

## Archivos a Editar
- app_streamlit.py: Cambiar referencias XGBoost a KNN, cambiar colores y textos UI
- app.py: Cambiar comentarios de XGBoost a KNN
- README.md: Cambiar referencias XGBoost a KNN
- App.tsx: Cambiar colores, títulos y textos para nueva apariencia

## Dependencias
- No hay nuevas dependencias
- Mantener joblib existentes (modelo_final.joblib y scaler.joblib son de KNN)

## Pasos de Implementación
1. Editar app_streamlit.py
2. Editar app.py
3. Editar README.md
4. Editar App.tsx
5. Verificar que las apps funcionen igual

## Cambios Realizados
- [x] Cambiar colores a tema verde oscuro en app_streamlit.py
- [x] Actualizar modelo de XGBoost a KNN en app.py
- [x] Actualizar modelo de XGBoost a KNN en README.md
- [x] Cambiar icono de metro a hoja en App.tsx
- [x] Actualizar modelo en app_streamlit.py
