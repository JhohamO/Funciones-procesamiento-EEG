# EEG Utils

`eeg_utils` es un paquete en Python para el procesamiento básico de señales EEG utilizando la librería [MNE-Python](https://mne.tools/stable/index.html).  
Incluye funciones para:

- Lectura de registros EEG en formato `.fif`
- Extracción de eventos y segmentación por estímulos
- Cálculo de densidad espectral de potencia (PSD)
- Promedio de potencia en bandas de frecuencia
- Métricas derivadas como:
  - Frontal Alpha Asymmetry (FAA)
  - Supresión espectral respecto a baseline

---

# Instalación

Clona el repositorio e instala el paquete localmente:

```bash
git clone <repositorio>
cd eeg_utils
pip install .
```

O en modo editable:

```bash
pip install -e .
```

---

# Estructura del paquete

```text
eeg_utils/
│
├── __init__.py
├── lectura.py
├── spectral.py
├── metrics.py
└── setup.py
```

---

# Módulos y funciones

## Lectura (`lectura.py`)

### `cargar_registro`

Carga un archivo EEG en formato `.fif`.

```python
from eeg_utils import cargar_registro

raw = cargar_registro("registro_raw.fif")
```

### Parámetros

| Parámetro | Tipo | Descripción |
|---|---|---|
| `ruta_fif` | `str` | Ruta al archivo `.fif` |

### Retorna

```python
mne.io.Raw
```

---

### `cargar_correspondencias_estimulos`

Carga un diccionario serializado con `pickle` que relaciona códigos de estímulo con nombres descriptivos.

```python
correspondencias = cargar_correspondencias_estimulos(
    "correspondencias.pkl"
)
```

### Ejemplo esperado del diccionario

```python
{
    1: "baseline",
    2: "imagen_positiva",
    3: "imagen_negativa"
}
```

---

### `extraer_eventos`

Convierte anotaciones del objeto `Raw` a eventos compatibles con MNE.

```python
events, event_id = extraer_eventos(
    raw,
    n_estimulos=10
)
```

### Retorna

| Variable | Descripción |
|---|---|
| `events` | Array de eventos MNE |
| `event_id` | Diccionario código → nombre |

---

# Procesamiento espectral (`spectral.py`)

## `crear_segmentos`

Recorta segmentos EEG utilizando pares de eventos inicio/fin.

```python
segmentos = crear_segmentos(
    raw,
    events,
    correspondencias
)
```

### Retorna

```python
dict[str, mne.io.Raw]
```

Formato:

```python
{
    "baseline": Raw,
    "imagen_1": Raw
}
```

---

## `calcular_psd`

Calcula la PSD utilizando el método de Welch.

```python
psds = calcular_psd(
    segmentos,
    fmin=0.5,
    fmax=32,
    n_fft=1024
)
```

### Retorna

```python
{
    "baseline": {
        "psd": np.ndarray,
        "frequencies": np.ndarray
    }
}
```

---

## `promediar_banda`

Promedia la PSD dentro de una banda de frecuencia específica y los canales marcardos como malos quedan con Nan.

```python
potencia_alfa = promediar_banda(
    psds,
    fmin_banda=8,
    fmax_banda=12,
    good_channels=32
)
```

### Retorna

```python
dict[str, np.ndarray]
```

Cada array contiene la potencia promedio por canal.

---

# Métricas (`metrics.py`)

## `calcular_faa`

Calcula la Frontal Alpha Asymmetry (FAA):

```text
FAA = log(potencia_derecha) - log(potencia_izquierda)
```

### Uso

```python
faa = calcular_faa(
    potencias=potencia_alfa,
    all_channels=all_channels,
    good_channels=good_channels
)
```

### Pares por defecto
Compara los canalas
(0, 1), (2, 3), (4, 5) que hacen referencia a los presentados en la tabla.


| Izquierdo | Derecho |
|---|---|
| Fp1 | Fp2 |
| F3 | F4 |
| F7 | F8 |


---

## `calcular_supresion`

Calcula supresión espectral respecto a un baseline:

```text
Supresión = log(estímulo) - log(baseline)
```

### Uso

```python
supresion = calcular_supresion(
    potencias=potencia_alfa,
    nombre_baseline="baseline",
    all_channels=all_channels,
    good_channels=good_channels
)
```

---

# Flujo de trabajo típico

```python
from eeg_utils import *

# Cargar registro
raw = cargar_registro("registro_raw.fif")

# Extraer eventos
events, event_id = extraer_eventos(
    raw,
    n_estimulos=10
)

# Cargar correspondencias
correspondencias = cargar_correspondencias_estimulos(
    "correspondencias.pkl"
)

# Crear segmentos
segmentos = crear_segmentos(
    raw,
    events,
    correspondencias
)

# Calcular PSD
psds = calcular_psd(segmentos)

# Potencia alfa
potencia_alfa = promediar_banda(
    psds,
    fmin_banda=8,
    fmax_banda=12,
    good_channels=len(good_channels)
)

# FAA
faa = calcular_faa(
    potencias=potencia_alfa,
    all_channels=all_channels,
    good_channels=good_channels
)

# Supresión
supresion = calcular_supresion(
    potencias=potencia_alfa,
    nombre_baseline="baseline",
    all_channels=all_channels,
    good_channels=good_channels
)
```

---

# Dependencias

- Python ≥ 3.10
- NumPy
- MNE

Instalación manual:

```bash
pip install numpy mne
```

---

# Versión

Actual: `0.1`

---

# Autor

Jhoham Oliveros