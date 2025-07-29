# region                -----External Imports-----
from typing import List, Optional
from django.db import transaction as db_transaction
import logging
# endregion

# region                -----Internal Imports-----
from contacts.models import Contact
from transactions.models import Transaction, PaymentType
from imports.vega.schemas.schemas import PaymentRecord, ContactScheme
from imports.vega.core.logger import logger


# endregion

# region                -----VegaDatabaseManager-----
class VegaDatabaseManager:

    def insert_data(
            self,
            records: List[PaymentRecord]
    ) -> None:
        for record in records:
            self._save_payment_record(record)

    def _save_payment_record(
            self,
            record: PaymentRecord
    ) -> None:

        try:
            with db_transaction.atomic():
                contact = self._get_or_create_contact(record.contact)
                transaction_obj = self._get_or_create_transaction(record,
                                                                  contact)
                self._associate_payment_type(transaction_obj, record.pay_type)

        except Exception as e:
            logger.exception(
                f"Failed to save payment record with Transaction "
                f"ID {record.transaction_id}: {e}"
            )

    def _get_or_create_contact(
            self,
            contact_data: ContactScheme
    ) -> Contact:

        contact_defaults = {
            'first_name': contact_data.first_name,
            'last_name': contact_data.last_name,
            'phone': contact_data.mobile,
            'email': contact_data.email,
        }

        contact, created = Contact.objects.update_or_create(
            vega_id=contact_data.entity_id,
            defaults=contact_defaults
        )
        return contact

    def _get_or_create_transaction(
            self,
            record: PaymentRecord,
            contact: Contact
    ) -> Transaction:

        transaction_defaults = {
            'client_name': f"{contact.first_name or ''}\
{contact.last_name or ''}".strip() or 'Unknown',
            'amount': record.pay_amount or 0.0,
            'email': contact.email,
            'payment_date': record.pay_date,
            'org_id': record.org_id,
            'first_name': contact.first_name,
            'last_name': contact.last_name,
            'mobile': contact.phone,
            'campaign_header': record.campaign_header,
            'campaign': record.campaign,
            'category': record.category,
            'payment_branch': record.payment_branch,
            'pg_reference': record.pg_reference,
            'cc_token': record.cc_token,
            'annual_receipt_no': record.receipt_no,
            # Required boolean fields with default values
            'in_memory': False,
            'in_pledge': False,
            'is_invoice': False,
            'is_successful': True,  # Assuming payment is successful
            'is_supported_led': False,
        }

        transaction_obj, created = Transaction.objects.update_or_create(
            vega_id=record.transaction_id,
            defaults=transaction_defaults
        )
        transaction_obj.contact = contact
        transaction_obj.save()

        if created:
            logger.debug(
                f"Created new Transaction with Vega ID {transaction_obj.vega_id}")
        else:
            logger.debug(
                f"Updated existing Transaction with Vega ID {transaction_obj.vega_id}")

        return transaction_obj

    def _associate_payment_type(
            self,
            transaction_obj: Transaction,
            pay_type_name: Optional[str]
    ) -> None:

        if pay_type_name:
            payment_type, created = PaymentType.objects.get_or_create(
                name=pay_type_name
            )
            transaction_obj.payment_type = payment_type
            transaction_obj.save()

# endregion
