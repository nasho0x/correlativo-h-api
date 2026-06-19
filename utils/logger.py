import logging


def get_logger(nombre="correlativo-api"):
    logger = logging.getLogger(nombre)

    if not logger.handlers:
        logging.basicConfig(level=logging.INFO)

    return logger
