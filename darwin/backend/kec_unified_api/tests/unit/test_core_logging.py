import logging
import sys

import pytest

from app.core.logging import get_domain_logger, get_logger, setup_logging

pytestmark = pytest.mark.unit


def test_setup_logging_configures_root_logger():
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    logging.root.setLevel(logging.NOTSET)

    setup_logging(level="debug")

    root_logger = logging.getLogger()
    assert root_logger.level == logging.DEBUG
    assert any(isinstance(handler, logging.StreamHandler) for handler in root_logger.handlers)
    assert any(getattr(handler, "stream", None) is sys.stdout for handler in root_logger.handlers)


def test_logger_helpers_return_prefixed_names():
    metrics_logger = get_logger("metrics")
    domain_logger = get_domain_logger("biomaterials", "analyzer")

    assert metrics_logger.name == "darwin.metrics"
    assert domain_logger.name == "darwin.biomaterials.analyzer"
