# 🚇 Sistema de Predicción APU MetroPT-3

Sistema completo para predicción de fallas en compresores APU usando machine learning, con interfaces web y móvil.

## 📋 Componentes

- **Backend FastAPI**: API REST para predicciones en tiempo real
- **Frontend Streamlit**: Interfaz web interactiva
- **App React Native (Expo)**: Aplicación móvil
- **Modelo ML**: XGBoost entrenado con dataset MetroPT-3

## 🛠️ Tecnologías

- **Backend**: Python, FastAPI, Uvicorn, Joblib, NumPy
- **Frontend Web**: Streamlit, Requests
- **Mobile**: React Native, Expo
- **ML**: KNN, Scikit-learn
- **Despliegue**: Docker, Docker Compose

## 🚀 Despliegue en AWS EC2

### Prerrequisitos

- Instancia EC2 con Ubuntu/Debian
- Puertos 5001 (FastAPI) y 8501 (Streamlit) abiertos en Security Groups
- Archivos de modelo: `modelo_final.joblib`, `scaler.joblib`

### Despliegue Automático

```bash
# Hacer ejecutable el script de despliegue
chmod +x deploy.sh

# Ejecutar despliegue
./deploy.sh
```

### Despliegue Manual

```bash
# Instalar Docker y Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo systemctl start docker
sudo systemctl enable docker

sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Construir y ejecutar
docker-compose build
docker-compose up -d

# Verificar
docker-compose ps
```

## 🌐 Acceso a las Aplicaciones

Después del despliegue, accede a:

- **FastAPI Backend**: `http://TU_IP_EC2:5001`
- **Documentación API**: `http://TU_IP_EC2:5001/docs`
- **Streamlit Frontend**: `http://TU_IP_EC2:8501`

## 📊 Características del Modelo

- **Dataset**: MetroPT-3 (Compresor APU)
- **Características**: 12 sensores (eliminadas: Pressure_switch, Oil_level, Caudal_impulses)
- **Modelo**: KNN optimizado
- **Umbral**: 0.5 (probabilidad de falla)

### Sensores Utilizados

1. TP2 - Presión TP2 (bar)
2. TP3 - Presión TP3 (bar)
3. H1 - Presión Hidráulica (bar)
4. DV_pressure - Presión DV (bar)
5. Reservoirs - Nivel Reservorios
6. Motor_current - Corriente Motor
7. Oil_temperature - Temperatura Aceite
8. COMP - Estado Compresor (0/1)
9. DV_eletric - Estado Eléctrico DV (0/1) ⚠️ *Sin 'c' intencional*
10. Towers - Torres Secadoras (0/1)
11. MPG - Señal MPG (0/1)
12. LPS - Presostato Baja Presión (0/1)

## 🔧 Comandos Útiles

```bash
# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down

# Reiniciar servicios
docker-compose restart

# Ver estado
docker-compose ps
```

## 📱 Desarrollo Local

### Backend FastAPI
```bash
pip install -r requirements.txt
python app.py
```

### Frontend Streamlit
```bash
pip install -r requirements_streamlit.txt
streamlit run app_streamlit.py
```

### App React Native
```bash
npm install
expo start
```

## 📋 API Endpoints

- `GET /` - Información del sistema
- `GET /health` - Estado de salud
- `POST /predict` - Realizar predicción
- `GET /features` - Lista de características

## ⚠️ Notas Importantes

- El campo `DV_eletric` tiene error de escritura intencional (sin 'c') del dataset original
- El orden de las características es crítico para las predicciones
- Los modelos se cargan automáticamente al iniciar el backend

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.
