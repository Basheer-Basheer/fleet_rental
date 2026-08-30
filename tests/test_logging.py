import logging

from src.logger import logger



def test_logger_is_configured():

    assert logger.name == "fleet_rental"
    assert logger.level == logging.DEBUG
    assert len(logger.handlers) == 1


def test_logger_name():
    assert logger.name == "fleet_rental"


def test_logger_level():
    assert logger.level == logging.DEBUG


def test_logger_has_file_handler():
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.FileHandler)


def test_debug_log(caplog):
    caplog.set_level(logging.DEBUG, logger="fleet_rental")

    logger.debug("Debug test message")

    assert "Debug test message" in caplog.text


def test_info_log(caplog):
    caplog.set_level(logging.INFO, logger="fleet_rental")

    logger.info("Info test message")

    assert "Info test message" in caplog.text


def test_warning_log(caplog):
    caplog.set_level(logging.WARNING, logger="fleet_rental")

    logger.warning("Warning test message")

    assert "Warning test message" in caplog.text


def test_error_log(caplog):
    caplog.set_level(logging.ERROR, logger="fleet_rental")

    logger.error("Error test message")

    assert "Error test message" in caplog.text


def test_all_log_levels(caplog):
    caplog.set_level(logging.DEBUG, logger="fleet_rental")

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")

    assert "Debug message" in caplog.text
    assert "Info message" in caplog.text
    assert "Warning message" in caplog.text
    assert "Error message" in caplog.text