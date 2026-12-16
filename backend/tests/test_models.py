from sqlalchemy import BigInteger
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import Contract


def test_contract_value_is_bigint_on_postgres():
    ddl = str(CreateTable(Contract.__table__).compile(dialect=postgresql.dialect()))

    assert "global_value_cents BIGINT NOT NULL" in ddl


def test_contract_value_column_type_is_bigint():
    assert isinstance(Contract.__table__.c.global_value_cents.type, BigInteger)
