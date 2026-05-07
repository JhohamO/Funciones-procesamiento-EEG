import numpy as np
import mne


def crear_segmentos(
        raw: mne.io.Raw,
        events: np.ndarray,
        correspondencias: dict
) -> dict:
    """
    Crea segmentos raw recortados por par inicio/fin de estímulo.

    Args:
        raw: registro EEG completo
        events: array de eventos con formato MNE
        correspondencias: dict código_estímulo → nombre_estímulo

    Retorna:
        dict nombre_estimulo → mne.io.Raw recortado
    """

    #Extraer la frecuencia de muestreo para convertir los tiempos de eventos a segundos
    fshz = raw.info["sfreq"]

    #Creo un diccionario vacío que se llenará de forma estímulo → segmento recortado
    segmentos = {}

    #Recorro las correspondencias para extraer los segmentos correspondientes a cada estímulo usando los eventos
    for codigo, nombre in correspondencias.items():

        #Extraigo las filas de eventos que corresponden a este código de estímulo, asumiendo que hay exactamente dos
        # (inicio y fin)
        ocurrencias = events[events[:, 2] == codigo]

        #Extraigo el inicio y final del estímulo en datapoints y convierto a tiempo dividiendo por la frecuencia de muestreo
        inicio = ocurrencias[0, 0] / fshz
        fin = ocurrencias[1, 0] / fshz

        #Creo el segmento recortando la señal desde el inicio hasta el final de este
        segmentos[nombre] = raw.copy().crop(tmin=inicio, tmax=fin)
    return segmentos


def calcular_psd(
        segmentos: dict,
        fmin: float = 0.5,
        fmax: float = 32.0,
        n_fft: int = 1024
) -> dict:
    """
    Calcula la PSD Welch para cada segmento.

    Args:
        segmentos: dict nombre_estimulo → mne.io.Raw recortado
        fmin: frecuencia mínima a considerar
        fmax: frecuencia máxima a considerar
        n_fft: número de puntos para la FFT (determina resolución espectral)
    Retorna:
        dict nombre_estimulo → {"psd": array, "frequencies": array} | None
    """

    #Creo el diccionario vacío que se llenará de forma estímulo → PSD calculada
    resultado = {}

    #Recorro los segmentos para calcular la PSD de cada uno usando el método de Welch, guardando tanto la PSD como las
    # frecuencias correspondientes
    for nombre, segmento in sorted(segmentos.items()):
        try:
            psd_obj = segmento.compute_psd(
                method="welch", fmin=fmin, fmax=fmax, n_fft=n_fft
            )
            resultado[nombre] = {
                "psd": psd_obj.get_data(),
                "frequencies": psd_obj.freqs
            }

        # En caso de que el segmento sea demasiado corto para calcular la PSD con los parámetros dados, se captura la
        # excepción y se asigna None a este estímulo
        except ZeroDivisionError:
            resultado[nombre] = None
    return resultado


def promediar_banda(
        psds: dict,
        fmin_banda: float,
        fmax_banda: float,
        good_channels: int
) -> dict:
    """
    Promedia la PSD dentro de una banda de frecuencia.

    Args:
        psds: dict nombre_estimulo → {"psd": array, "frequencies": array} | None
        fmin_banda: frecuencia mínima de la banda a promediar
        fmax_banda: frecuencia máxima de la banda a promediar
        good_channels: número de canales buenos (para llenar con NaN los canales malos)

    Retorna:
        dict nombre_estimulo → array (n_canales,) con NaN si inválido
    """

    #Creo el diccionario vacío que se llenará de forma estímulo → potencia promedio en la banda
    potencias = {}

    #Recorro los estímulos
    for nombre, psd_data in sorted(psds.items()):

        # Si la PSD es None (segmento inválido), lleno el vector de potencias con NaN para este estímulo
        if psd_data is None:
            potencias[nombre] = np.full(good_channels, np.nan)
            continue

        # Extraigo las frecuencias y la PSD
        freqs = psd_data["frequencies"]
        psd = psd_data["psd"]

        #Creo una máscara para seleccionar solo las frecuencias dentro de la banda dada
        mask = (freqs >= fmin_banda) & (freqs <= fmax_banda)

        # Promedio la PSD dentro de la banda para cada canal, resultando en un vector de potencias promedio por canal para este estímulo
        potencias[nombre] = psd[:, mask].mean(axis=-1)
    return potencias