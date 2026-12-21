from agate.computations.base import Computation


class Formula(Computation):
    """
    Apply an arbitrary function to each row.

    :param data_type:
        The data type this formula will return.
    :param func:
        The function to be applied to each row. Must return a valid value for
        the specified data type.
    :param cast:
        If :code:`True`, each return value will be cast to the specified
        :code:`data_type` to ensure it is valid. Only disable this if you are
        certain your formula always returns the correct type.
    """
    def __init__(self, data_type, func, cast=True):
        self._data_type = data_type
        self._func = func
        self._cast = cast

    def get_computed_data_type(self, table):
        """
        Get the data type of the computed column.

        This is always the ``data_type`` passed to the constructor:
        unlike computations that derive their type from the table, a
        formula's result type is declared by the caller, since the
        function itself is arbitrary.
        """
        return self._data_type

    def run(self, table):
        """
        Run this computation on a table.

        Applies the function to each row in order and returns the
        resulting values as a new column. Unless ``cast`` was
        disabled, each return value is cast to ``data_type`` first,
        so an invalid return value raises here rather than silently
        producing a column of the wrong type.
        """
        new_column = []

        for row in table.rows:
            v = self._func(row)

            if self._cast:
                v = self._data_type.cast(v)

            new_column.append(v)

        return new_column
