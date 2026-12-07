from datetime import timedelta

DOMAIN = "automautist"
DEFAULT_PORT = 19761
DEFAULT_SCAN_INTERVAL = timedelta(seconds=15)

CONF_HOST = "host"
CONF_PORT = "port"
CONF_TOKEN = "token"

SERVICE_START_TASK = "start_task"
SERVICE_SNOOZE_RUN = "snooze_run"
SERVICE_SUPERSNOOZE_RUN = "supersnooze_run"
SERVICE_ACK_RUN = "ack_run"
