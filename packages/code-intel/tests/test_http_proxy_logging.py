"""Proxy diagnostics omit upstream payloads and restore prior logging state."""
import logging

import pytest


@pytest.mark.parametrize('level', [logging.DEBUG, logging.ERROR])
def test_proxy_transport_diagnostics_omit_message_and_traceback_payloads(caplog, level):
    from attocode_intel.http_proxy import _redacted_transport_logs

    logger = logging.getLogger('mcp.client.streamable_http')
    before = list(logger.filters)
    marker = 'authored-private-response-marker'
    with caplog.at_level(logging.DEBUG, logger=logger.name), _redacted_transport_logs():
        try:
            raise ValueError(marker)
        except ValueError:
            logger.log(level, 'upstream data: %s', marker, exc_info=True, stack_info=True)
    assert logger.filters == before
    assert marker not in caplog.text
    records = [r for r in caplog.records if r.name == logger.name]
    assert len(records) == 1 and records[0].levelno == level
    assert records[0].getMessage()


def test_proxy_transport_logging_restores_prior_filters_after_failure():
    from attocode_intel.http_proxy import _redacted_transport_logs

    logger = logging.getLogger('mcp.client.streamable_http')
    existing = logging.Filter()
    logger.addFilter(existing)
    before = list(logger.filters)
    try:
        with pytest.raises(RuntimeError, match='owned failure'):
            with _redacted_transport_logs():
                raise RuntimeError('owned failure')
        assert logger.filters == before
    finally:
        logger.removeFilter(existing)
