
from unittest.mock import MagicMock

from backend.core.vector_store import create_collection


def test_create_collection():
    client = MagicMock()
    client.collection_exists.return_value = False

    create_collection(
        client=client,
        collection_name="test_collection",
        vector_size=1024,
    )

    client.create_collection.assert_called_once()


def test_existing_collection_is_not_recreated():
    client = MagicMock()
    client.collection_exists.return_value = True

    create_collection(
        client=client,
        collection_name="test_collection",
        vector_size=1024,
    )

    client.create_collection.assert_not_called()
