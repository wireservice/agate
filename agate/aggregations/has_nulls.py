from agate.aggregations.base import Aggregation
from agate.data_types import Boolean


class HasNulls(Aggregation):
    """
    Check if the column contains null values.

    :param column_name:
        The name of the column to check.
    """
    def __init__(self, column_name):
        self._column_name = column_name

    def get_aggregate_data_type(self, table):
        """
        Get the data type of the result of this aggregation.

        Always :class:`Boolean`, regardless of the column's type, so
        this aggregation can also be used with a :class:`TableSet`.
        """
        return Boolean()

    def run(self, table):
        """
        Run this aggregation on a table.

        Returns ``True`` if any value in the named column is
        ``None``, otherwise ``False``.
        """
        return None in table.columns[self._column_name].values()
