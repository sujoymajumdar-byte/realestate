import logging

LEADS_LOGGER_NAME = "leads"


def configure_logging() -> None:
    """Configure stdout logging. Plain stdout (not a local file) so it is
    captured by the deployment platform's log collector (e.g. CloudWatch when
    running behind ECR/Fargate) without extra setup."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def get_leads_logger() -> logging.Logger:
    return logging.getLogger(LEADS_LOGGER_NAME)
