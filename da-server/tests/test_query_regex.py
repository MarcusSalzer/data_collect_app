from da_server.data_query import RE_FILTER


def test_filter_1():

    m = RE_FILTER.match("cool_cats < 3")
    print(RE_FILTER.pattern)
    assert m is not None
    assert m.groups() == ("cool_cats", "<", "3")
