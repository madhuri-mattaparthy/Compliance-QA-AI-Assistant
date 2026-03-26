import os 
import logging
from azure.monitor.opentelemetry import configure_azure_monitor

logger = logging.getLogger("brand-guardian-runner")  # Creates a named logger for this module

def setup_telemetry():
    '''Configures Azure Monitor for telemetry and logging
    '''
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        logger.warning("APPLICATIONINSIGHTS_CONNECTION_STRING not set. Telemetry will be disabled.")
        return
    try:
        configure_azure_monitor(connection_string=connection_string)
        logger.info("Azure Monitor configured successfully.")
        
    except Exception as e:
        logger.error(f"Error configuring Azure Monitor: {e}")
        
            