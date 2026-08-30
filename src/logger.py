import logging


logger = logging.getLogger("fleet_rental")

logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(r"data\logger.log")


formatting = logging.Formatter(
     "%(asctime)s - %(levelname)s - %(message)s"
)

file_handler.setFormatter(formatting)


logger.addHandler(file_handler)



# for i in range(50):
#      logger.debug("Debug message")
#      time.sleep(0.5)
#      logger.info("Rental created")
#      time.sleep(0.5)
#      logger.warning("Vehicle unavailable")
#      time.sleep(0.5)
#      logger.error("Payment failed")
#      time.sleep(0.5)