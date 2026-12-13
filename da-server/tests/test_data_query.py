import pytest
from polars import DataFrame, col

from da_server.data_query import DataQuery


@pytest.fixture
def dummydata() -> dict[str, DataFrame]:
    return {
        "nums": DataFrame([[1, 2], [3, 4], [5, 6]], schema=["a", "b", "c"]),
        "people": DataFrame(
            [["alice", 20], ["bob", 22], ["cesar", 19]],
            schema=["name", "age"],
            orient="row",
        ),
    }


def test_noop(dummydata: dict[str, DataFrame]) -> None:
    q = DataQuery.parse(dummydata, "people")

    res = q.execute()

    assert isinstance(res, DataFrame)

    assert res.equals(dummydata["people"])


def test_filter_simple(dummydata: dict[str, DataFrame]) -> None:
    q = DataQuery.parse(dummydata, "people | age<20")
    expected = dummydata["people"].filter(col("age") < 20)

    assert len(q.parts) == 2
    print(q.parts)
    res = q.execute()
    assert isinstance(res, DataFrame)

    assert len(res) == len(expected)
    assert res.equals(expected)
