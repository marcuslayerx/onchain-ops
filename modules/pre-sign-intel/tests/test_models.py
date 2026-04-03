from pre_sign_intel.models import ChainFamily, Provenance, SourceSystem, TransactionIntent


def test_transaction_intent_fields() -> None:
    intent = TransactionIntent(
        title="Treasury payout",
        chain_family=ChainFamily.EVM,
        network="1",
        account_address="0xSafe",
    )

    assert intent.chain_family is ChainFamily.EVM
    assert intent.account_address == "0xSafe"


def test_provenance_source_system() -> None:
    provenance = Provenance(
        source_system=SourceSystem.SAFE,
        source_id="safe-tx-1",
    )

    assert provenance.source_system is SourceSystem.SAFE
    assert provenance.source_id == "safe-tx-1"
