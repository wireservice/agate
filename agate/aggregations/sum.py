import datetime

from agate.aggregations.base import Aggregation
from agate.data_types import Number, TimeDelta
from agate.exceptions import DataTypeError


class Sum(Aggregation):
    """
    Calculate the sum of a column.

    :param column_name:
        The name of a column containing :class:`.Number` data.
    """
    def __init__(self, column_name):
        self._column_name = column_name

    def get_aggregate_data_type(self, table):
        """
        Return the :class:`.Number` or :class:`.TimeDelta` data type
        of the column.
        """
        column = table.columns[self._column_name]

        if isinstance(column.data_type, (Number, TimeDelta)):
            return column.data_type

    def validate(self, table):
        """
        Verify the sum can be computed.

        Raises :class:`.DataTypeError` when the column does not
        contain :class:`.Number` or :class:`.TimeDelta` data.
        """
        column = table.columns[self._column_name]

        if not isinstance(column.data_type, (Number, TimeDelta)):
            raise DataTypeError('Sum can only be applied to columns containing Number or TimeDelta data.')

    def run(self, table):
        """
        Calculate the sum of the column, excluding null values.

        :returns: The sum of the column, or :code:`0` (a zero
            :class:`.TimeDelta` for :class:`.TimeDelta` columns)
            when the column contains no non-null values.
        """
        column = table.columns[self._column_name]

        start = 0
        if isinstance(column.data_type, TimeDelta):
            start = datetime.timedelta()

        return sum(column.values_without_nulls(), start)
