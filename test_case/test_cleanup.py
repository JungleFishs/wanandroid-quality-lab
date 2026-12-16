from unittest.mock import Mock

import pytest

from tests_support.collection_cleanup import cleanup_collection


def response(data=None):
    return {"data": data, "errorCode": 0}


@pytest.mark.parametrize(
    "entries, expected_id",
    [
        ([{"id": 1, "name": "existing", "link": "same-url"}], None),
        (
            [
                {"id": 1, "name": "existing", "link": "same-url"},
                {"id": 2, "name": "this-run", "link": "same-url"},
            ],
            2,
        ),
    ],
)
def test_cleanup_only_deletes_this_runs_item(entries, expected_id):
    api = Mock()
    api.list_all.return_value = response(entries)
    api.delete.return_value = response()

    cleanup_collection(api, "this-run", "same-url")

    if expected_id is None:
        api.delete.assert_not_called()
    else:
        api.delete.assert_called_once_with(expected_id)


def test_cleanup_refuses_ambiguous_match():
    api = Mock()
    api.list_all.return_value = response([
        {"id": 2, "name": "this-run", "link": "same-url"},
        {"id": 3, "name": "this-run", "link": "same-url"},
    ])
    with pytest.raises(AssertionError, match="多个匹配"):
        cleanup_collection(api, "this-run", "same-url")
    api.delete.assert_not_called()


def test_cleanup_can_find_updated_item_and_checks_expected_id():
    api = Mock()
    api.list_all.return_value = response([{"id": 7, "name": "after", "link": "new-link"}])
    api.delete.return_value = response()
    cleanup_collection(api, "before", "old-link", updated=("after", "new-link"), expected_id=7)
    api.delete.assert_called_once_with(7)
    api.reset_mock()
    with pytest.raises(AssertionError, match="登记 ID"):
        cleanup_collection(api, "before", "old-link", updated=("after", "new-link"), expected_id=8)
    api.delete.assert_not_called()
