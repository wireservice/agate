from agate.aggregations.base import Aggregation
from agate.aggregations.has_nulls import HasNulls
from agate.aggregations.percentiles import Percentiles
from agate.data_types import Number, TimeDelta
from agate.exceptions import DataTypeError
from agate.warns import warn_null_calculation


class IQR(Aggregation):
    """
    Calculate the interquartile range of a column.

    :param column_name:
        The name of a column containing :class:`.Number` or :class:`.TimeDelta` data.
    """

    def __init__(self, column_name):
        self._column_name = column_name
        self._percentiles = Percentiles(column_name)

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
        Verify the interquartile range can be computed.

        Raises :class:`.DataTypeError` when the column does not
        contain :class:`.Number` or :class:`.TimeDelta` data. Warns
        when the column contains nulls, since null values are
        excluded from the calculation.
        """
        column = table.columns[self._column_name]

        if not isinstance(column.data_type, (Number, TimeDelta)):
            raise DataTypeError('IQR can only be applied to columns containing Number or TimeDelta data.')

        has_nulls = HasNulls(self._column_name).run(table)

        if has_nulls:
            warn_null_calculation(self, column)

    def run(self, table):
        """
        Calculate the interquartile range of the column, excluding
        null values.

        :returns: The 75th percentile minus the 25th percentile,
            or :code:`None` when the column contains no non-null
            values.
        """
        percentiles = self._percentiles.run(table)

        if percentiles[75] is not None and percentiles[25] is not None:
            return percentiles[75] - percentiles[25]
