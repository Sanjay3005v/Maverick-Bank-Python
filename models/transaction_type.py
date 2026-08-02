from dataclasses import dataclass


@dataclass
class TransactionType:
    transaction_type_id: int
    type_name: str
