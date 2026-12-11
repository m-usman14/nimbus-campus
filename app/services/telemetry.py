import os


def configure_telemetry(app):
    """Send requests, dependencies, exceptions, logs and live metrics to Application Insights.

    Uses the Azure Monitor OpenTelemetry distro. It does nothing when no
    connection string is configured, so local runs and tests are unaffected.
    """
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING") or os.getenv("APPINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        return

    try:
        from azure.monitor.opentelemetry import configure_azure_monitor
        from opentelemetry.instrumentation.flask import FlaskInstrumentor
    except ImportError:
        app.logger.warning("Azure Monitor OpenTelemetry is not installed; telemetry is disabled.")
        return

    # The Flask app already exists, so instrument this instance explicitly.
    configure_azure_monitor(
        connection_string=connection_string,
        logger_name=app.logger.name,
        enable_live_metrics=True,
    )
    FlaskInstrumentor().instrument_app(app)

    try:
        from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

        from app.extensions import db

        with app.app_context():
            SQLAlchemyInstrumentor().instrument(engine=db.engine)
    except Exception as exc:  # database tracing is optional
        app.logger.warning("SQL dependency tracing is disabled: %s", exc)
