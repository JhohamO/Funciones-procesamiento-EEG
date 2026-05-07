import numpy as np


def calcular_faa(
        potencias: dict,
        all_channels: list,
        good_channels: list,
        pares_electrodos: list[tuple[int, int]] | None = None
) -> dict:
    """
    Calcula la Frontal Alpha Asymmetry: log(derecho) - log(izquierdo).

    Args:
        potencias: dict nombre_estimulo → array (n_canales,) con potencias en la banda alfa
        all_channels: lista de todos los canales en el orden de las potencias
        good_channels: lista de canales buenos (subset de all_channels)
        pares_electrodos: lista de (idx_izq, idx_der). Por defecto usa
                          [(0,1), (2,3), (4,5)] → Fp1/2, F3/4, F7/8
    Retorna:
        dict nombre_estimulo → array (n_pares,)
    """

    # Si no se especifican pares, usar los que han sido típicos en los procesamientos
    if pares_electrodos is None:
        pares_electrodos = [(0, 1), (2, 3), (4, 5)]

    # Crear una lista de los índices de los canales buenos lo que servirá posteriormente para llenar vectores en estas
    # posiciones y dejar NaN en los canales malos
    indices_buenos = [i for i, ch in enumerate(all_channels) if ch in good_channels]

    # Variable booleana para conocer si hay canales malos
    hay_malos = len(all_channels) != len(good_channels)

    #Creo el diccionario vacío que se llenará de forma estímulo -> array de asimetrías
    valores_asimetria = {}

    #Recorro las potencias
    for estimulo, band_powers in sorted(potencias.items()):

        #Si hay canales malos, creo un vector completo con NaN y lleno solo las posiciones de los canales buenos con
        # las potencias calculadas
        if hay_malos:
            alfa_completo = np.full(len(all_channels), np.nan)
            alfa_completo[indices_buenos] = band_powers

        #Si no hay canales malos usa el vector sin modificar
        else:
            alfa_completo = band_powers

        #Extrae la asimetría para cada par de electrodos usando logaritmos y guardándola en el diccionario
        valores_asimetria[estimulo] = np.array([
            np.log(alfa_completo[der]) - np.log(alfa_completo[izq])
            for izq, der in pares_electrodos
        ])
    return valores_asimetria


def calcular_supresion(
        potencias: dict,
        nombre_baseline: str,
        all_channels: list,
        good_channels: list
) -> dict:
    """
        Calcula la supresión de potencia de un estímulo en todos los canales .

        Args:
            potencias: dict nombre_estimulo → array (n_canales,) con potencias en la banda correspondiente
            nombre_baseline: nombre del estímulo a usar como baseline
            all_channels: lista de todos los canales en el orden de las potencias
            good_channels: lista de canales buenos (subset de all_channels)
        Retorna:
            dict nombre_estimulo → array (n_pares,)
        """

    # Obtener el vector que se usará como baseline
    baseline = potencias[nombre_baseline]

    # Crear una lista de los índices de los canales buenos lo que servirá posteriormente para llenar vectores en estas
    # posiciones y dejar NaN en los canales malos
    indices_buenos = [i for i, ch in enumerate(all_channels) if ch in good_channels]

    # Variable booleana para conocer si hay canales malos
    hay_malos = len(all_channels) != len(good_channels)

    # Expandir baseline una sola vez antes del loop
    if hay_malos:
        baseline_completo = np.full(len(all_channels), np.nan)
        baseline_completo[indices_buenos] = baseline
        baseline = baseline_completo

    # Crear el diccionario vacío que se llenará de forma estímulo -> array de supresiones
    supresion = {}

    #Recorrer los estímulos y calcular la supresión respecto al baseline usando logaritmos, guardándola en el diccionario
    for estimulo, band_powers in potencias.items():

        # No calcular supresión para el baseline
        if estimulo == nombre_baseline:
            continue

        # Si hay canales malos, crear un vector completo con NaN y llenar solo las posiciones de los canales buenos con
        # las potencias calculadas
        if hay_malos:
            band_powers_completo = np.full(len(all_channels), np.nan)
            band_powers_completo[indices_buenos] = band_powers
            band_powers = band_powers_completo

        # Calcular la supresión como log(estímulo) - log(baseline) y guardarla en el diccionario
        supresion[estimulo] = np.log(band_powers) - np.log(baseline)

    return supresion