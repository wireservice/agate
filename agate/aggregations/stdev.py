from datetime import timedelta
from math import isqrt

from agate.aggregations import Aggregation
from agate.aggregations.has_nulls import HasNulls
from agate.aggregations.variance import PopulationVariance, Variance
from agate.data_types import Number, TimeDelta
from agate.exceptions import DataTypeError
from agate.warns import warn_null_calculation


def _timedelta_stdev(column, population=False):
    """Calculate the standard deviation of the non-null durations in a column."""
    values = column.values_without_nulls()
    n = len(values)
    if n < (1 if population else 2):
        return None

    # Keep exact integer microseconds. total_seconds() loses precision on
    # long durations, and a timedelta mean can round away a fraction.
    total = squares = 0
    for value in values:
        us = value // timedelta.resolution
        total += us
        squares += us ** 2

    # sum((x - mean) ** 2) = sum(x ** 2) - sum(x) ** 2 / n
    numerator = n * squares - total ** 2
    denominator = n * (n if population else n - 1)

    # Compare the variance to (root + 1/2) ** 2 without using floats.
    # Round ties to even, as timedelta does.
    root = isqrt(numerator // denominator)
    difference = 4 * numerator - denominator * (2 * root + 1) ** 2
    if difference > 0 or (difference == 0 and root % 2):
        root += 1

    return timedelta(microseconds=root)


class StDev(Aggregation):
    """
    Calculate the sample standard deviation of a column.

    For durations, return a :class:`datetime.timedelta` rounded to the nearest
    microsecond, or :code:`None` for fewer than two non-null values.

    For the population standard deviation see :class:`.PopulationStDev`.

    :param column_name:
        The name of a column containing :class:`.Number` or :class:`.TimeDelta` data.
    """
    def __init__(self, column_name):
        self._column_name = column_name
        self._variance = Variance(column_name)

    def get_aggregate_data_type(self, table):
        column = table.columns[self._column_name]
        if isinstance(column.data_type, TimeDelta):
            return column.data_type

        return Number()

    def validate(self, table):
        column = table.columns[self._column_name]

        if not isinstance(column.data_type, (Number, TimeDelta)):
            raise DataTypeError(f'{self} can only be applied to columns containing Number or TimeDelta data.')

        has_nulls = HasNulls(self._column_name).run(table)

        if has_nulls:
            warn_null_calculation(self, column)

    def run(self, table):
        column = table.columns[self._column_name]
        if isinstance(column.data_type, TimeDelta):
            return _timedelta_stdev(column)

        variance = self._variance.run(table)
        if variance is not None:
            return variance.sqrt()


class PopulationStDev(StDev):
    """
    Calculate the population standard deviation of a column.

    For durations, return a :class:`datetime.timedelta` rounded to the nearest
    microsecond, or :code:`None` if there are no non-null values.

    For the sample standard deviation see :class:`.StDev`.

    :param column_name:
        The name of a column containing :class:`.Number` or :class:`.TimeDelta` data.
    """
    def __init__(self, column_name):
        self._column_name = column_name
        self._population_variance = PopulationVariance(column_name)

    def run(self, table):
        column = table.columns[self._column_name]
        if isinstance(column.data_type, TimeDelta):
            return _timedelta_stdev(column, population=True)

        variance = self._population_variance.run(table)
        if variance is not None:
            return variance.sqrt()
