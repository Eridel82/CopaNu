# ⚽ Sistema de Gestión de Torneo de Fútbol

Sistema web completo para administrar torneos de fútbol con separación por rama femenil y varonil, incluyendo fase regular y fase final.

## 🎯 Características Principales

### 1️⃣ Gestión de Equipos
- Registrar equipos nuevos por rama (femenil/varonil)
- Agregar escudos de equipos (URL de imagen)
- Editar y eliminar equipos
- Validación de equipos duplicados

### 2️⃣ Generación de Enfrentamientos
- Calendario automático de partidos
- Opciones: ida y vuelta o solo ida
- Asignación automática de jornadas
- Separación completa por rama

### 3️⃣ Calendario y Horarios
- Visualización de todos los partidos programados
- Información de fecha, hora y jornada
- Campo para asignar árbitro
- Filtros por rama, jornada y estado
- Indicadores de partidos jugados/pendientes

### 4️⃣ Registro de Resultados
- Captura de marcadores
- Registro de goleadores por partido
- Actualización automática de estadísticas
- Validación de partidos ya finalizados

### 5️⃣ Tabla de Posiciones
- Tablas independientes por rama
- Cálculo automático de:
  - Partidos jugados (PJ)
  - Partidos ganados (+3 puntos)
  - Partidos empatados (+1 punto cada equipo)
  - Partidos perdidos (-3 puntos)
  - Goles a favor y en contra
  - Diferencia de goles
- Ordenamiento por: puntos → diferencia → goles a favor
- Indicador de equipos clasificados a fase final

### 6️⃣ Tabla de Goleadores
- Registro automático de goleadores
- Ranking independiente por rama
- Podio visual (oro, plata, bronce)
- Tabla completa con todos los goleadores

### 7️⃣ Fase Final
- Clasificación automática de los mejores 8 equipos
- Sistema de llaves (bracket):
  - Cuartos de final (1° vs 8°, 2° vs 7°, 3° vs 6°, 4° vs 5°)
  - Semifinal
  - Final
- Visualización tipo llaves deportivas
- Indicadores visuales de ganadores

### 8️⃣ Panel de Administrador
- Generación de calendarios
- Edición rápida de información de partidos
- Resumen de estadísticas
- Acceso a todas las funcionalidades

## 🚀 Instalación y Uso

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Instalación

1. **Instalar dependencias:**
```bash
cd torneo_futbol
pip install -r requirements.txt
```

2. **Ejecutar la aplicación:**
```bash
python app.py
```

3. **Acceder a la aplicación:**
Abrir el navegador en: `http://localhost:5000`

## 📁 Estructura del Proyecto

```
torneo_futbol/
├── app.py                      # Aplicación Flask principal
├── torneo_data.json           # Base de datos JSON
├── requirements.txt           # Dependencias Python
├── static/
│   ├── css/
│   │   └── styles.css        # Estilos CSS
│   └── js/
│       └── main.js           # JavaScript principal
└── templates/
    ├── base.html             # Plantilla base
    ├── index.html            # Página de inicio
    ├── equipos.html          # Gestión de equipos
    ├── calendario.html       # Calendario de partidos
    ├── resultados.html       # Registro de resultados
    ├── tablas.html           # Tablas de posiciones
    ├── goleadores.html       # Tabla de goleadores
    ├── fase_final.html       # Fase final del torneo
    └── admin.html            # Panel de administrador
```

## 🎮 Guía de Uso

### 1. Agregar Equipos
1. Ir a la sección "Equipos"
2. Seleccionar rama (Femenil o Varonil)
3. Llenar el formulario con nombre y escudo (opcional)
4. Clic en "Agregar Equipo"

### 2. Generar Calendario
1. Ir al "Panel Admin"
2. Seleccionar rama
3. Elegir tipo de torneo (ida y vuelta o solo ida)
4. Establecer fecha de inicio
5. Clic en "Generar Partidos"

### 3. Registrar Resultados
1. Ir a "Resultados"
2. Seleccionar rama
3. Para cada partido pendiente:
   - Ingresar goles de local y visitante
   - Agregar goleadores (opcional)
   - Clic en "Registrar Resultado"

### 4. Ver Estadísticas
- **Tablas de Posiciones:** Ver clasificación actualizada
- **Goleadores:** Ver ranking de artilleros
- **Calendario:** Consultar partidos programados

### 5. Fase Final
1. Asegurar que hay al menos 8 equipos con partidos jugados
2. Ir a "Fase Final"
3. Clic en "Generar Fase Final"
4. Se crearán automáticamente los cuartos de final

## 🔧 Funcionalidades Técnicas

### Sistema de Puntos
- Victoria: +3 puntos
- Empate: +1 punto para cada equipo
- Derrota: -3 puntos

### Criterios de Desempate
1. Puntos totales
2. Diferencia de goles
3. Goles a favor

### Almacenamiento
- Todos los datos se guardan en `torneo_data.json`
- Persistencia automática en cada operación
- Formato JSON para fácil lectura y backup

## 🎨 Diseño

### Tema Visual
- **Estilo:** Deportivo moderno con gradientes
- **Colores:** 
  - Primario: Cyan (#00D9FF)
  - Secundario: Rosa/Rojo (#FF3D71)
  - Fondo: Oscuro con gradientes
- **Tipografía:**
  - Display: Bebas Neue (títulos)
  - Cuerpo: Rubik (texto general)

### Responsive
- Diseño adaptable a móviles, tablets y desktop
- Navegación optimizada para pantallas pequeñas
- Tablas con scroll horizontal en móviles

## 📊 API Endpoints

### Equipos
- `POST /api/equipos` - Agregar equipo
- `PUT /api/equipos/<rama>/<id>` - Editar equipo
- `DELETE /api/equipos/<rama>/<id>` - Eliminar equipo

### Partidos
- `POST /api/partidos/generar` - Generar calendario
- `PUT /api/partidos/<rama>/<id>` - Actualizar partido

### Fase Final
- `POST /api/fase-final/generar` - Generar fase final

## 🔒 Seguridad

- Validación de datos en el servidor
- Prevención de equipos duplicados
- Verificación de partidos ya jugados

## 🐛 Resolución de Problemas

### El servidor no inicia
- Verificar que Python esté instalado
- Instalar dependencias: `pip install -r requirements.txt`
- Verificar que el puerto 5000 esté libre

### Los datos no se guardan
- Verificar permisos de escritura en `torneo_data.json`
- Revisar la consola por errores de Python

### Estilos no se cargan
- Limpiar caché del navegador (Ctrl + F5)
- Verificar que existan los archivos CSS

## 📝 Notas Adicionales

### Ramas del Torneo
- **Femenil y Varonil:** Completamente independientes
- Cada rama tiene su propia tabla, goleadores y fase final
- No hay cruce entre ramas

### Recomendaciones
- Hacer backup regular de `torneo_data.json`
- Registrar equipos antes de generar calendario
- Completar fase regular antes de generar fase final
- Usar URLs de imágenes confiables para escudos

## 🎯 Próximas Mejoras Sugeridas

1. Autenticación de administradores
2. Exportación de datos a PDF/Excel
3. Estadísticas avanzadas (tarjetas, asistencias)
4. Sistema de notificaciones por email
5. App móvil nativa
6. Integración con redes sociales
7. Transmisión en vivo de resultados
8. Chat para aficionados

## 📞 Soporte

Para reportar problemas o sugerir mejoras, documentar en el sistema de gestión del proyecto.

---

**Desarrollado con ⚽ y ❤️ para competiciones deportivas**
