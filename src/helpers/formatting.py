def format_duration(ms: int) -> str:
    """Formatea duración en milisegundos a formato minutos:segundos.

    :param ms: Duración en milisegundos.
    :return: Cadena con formato mm:ss.
    """
    # Convertir milisegundos a segundos y obtener minutos y segundos restantes
    minutes, seconds = divmod(int(ms / 1000), 60)
    # Retornar en formato mm:ss con relleno de ceros para los segundos
    return f"{minutes}:{seconds:02d}"
