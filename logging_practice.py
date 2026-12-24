import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S")

logging.info("pipeline begins")
logging.debug("params are displayed")
logging.warning("This is a warning message")
logging.error("This is an error message")
logging.critical("This is a critical message")