import mne
import pickle
import numpy as np


def cargar_registro(ruta_fif: str) -> mne.io.Raw:
    """
    Carga un registro EEG desde un archivo .fif.

    Args:
        ruta_fif (str): Ruta al archivo .fif que contiene el registro EEG.

    Returns:
        mne.io.Raw: Objeto Raw de MNE que contiene el registro EEG.
    """
    return mne.io.read_raw_fif(ruta_fif, preload=True)


def cargar_correspondencias_estimulos(ruta_pkl: str) -> dict:
    """
    Carga un diccionario de correspondencias de estímulos desde un archivo .pkl.

    Args:
        ruta_pkl (str): Ruta al archivo .pkl que contiene el diccionario de correspondencias de estímulos.

    Returns:
        dict: Diccionario que mapea códigos de estímulos a nombres descriptivos.
    """
    with open(ruta_pkl, "rb") as f:
        correspondencias_estimulos = pickle.load(f)
    return correspondencias_estimulos


def extraer_eventos(
        raw: mne.io.Raw,
        n_estimulos: int
) -> tuple[np.ndarray, dict]:
    """
    Convierte anotaciones a eventos MNE.

    Retorna:
        events: array de eventos
        event_id: diccionario código→nombre
    """
    event_dict = {f'Stimulus/S {i:2d}': i for i in range(1, n_estimulos + 1)}
    events, event_id = mne.events_from_annotations(raw, event_id=event_dict)
    return events, event_id




