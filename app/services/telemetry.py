import logging
import os

from flask import request


def configure_telemetry(app):
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING") or os.getenv("APPINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        return

    try:
        from opencensus.ext.azure.log_exporter import AzureLogHandler

        logger = logging.getLogger("nimbus-campus")
        logger.setLevel(logging.INFO)
        if not any(isinstance(handler, AzureLogHandler) for handler in logger.handlers):
            logger.addHandler(AzureLogHandler(connection_string=connection_string))

        @app.after_request
        def log_request(response):
            logger.info(
                "NimbusCampus request",
                extra={
                    "custom_dimensions": {
                        "method": request.method,
                        "status_code": response.status_code,
                        "path": request.path,
                    }
                },
            )
            return response
    except ImportError:
        app.logger.warning("Application Insights exporter is not installed.")
