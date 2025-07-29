# region				-----External Imports-----
from celery import shared_task
# endregion

# region				-----Internal Imports-----
from .services.send_transaction_to_vega_service import SpreedlyToVegaTransactionService
# endregion

# region				-----Supporting Variables-----
# endregion

@shared_task
def send_transaction_to_vega(
    transaction_id: int
):
    service = SpreedlyToVegaTransactionService(
        spreedly_transaction_id=transaction_id
    )
    
    vega_transaction_response = service.send_transaction_to_vega()

    if not vega_transaction_response:
        error_message = (
            f"Failed to send transaction with ID {transaction_id} to Vega."
        )

        service.create_alert(error_message=error_message)

        raise ValueError(error_message)

    service.update_transaction_with_vega_response(
        vega_response=vega_transaction_response
    )
