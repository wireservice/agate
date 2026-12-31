from agate import Table
from agate.data_types import Number
from agate.testcase import AgateTestCase


class TestDistinct(AgateTestCase):
    def test_distinct_hashable_keys(self):
        class Key(int):
            comparisons = 0
            __hash__ = int.__hash__

            def __eq__(self, other):
                Key.comparisons += 1
                return super().__eq__(other)

        table = Table([(i % 100,) for i in range(200)], ['id'], [Number()])
        result = table.distinct(lambda row: Key(row['id']))

        self.assertEqual([row['id'] for row in result.rows], list(range(100)))
        self.assertLess(Key.comparisons, 4 * len(table.rows))

    def test_distinct_mixed_hashable_and_unhashable_keys(self):
        keys = [frozenset([1]), {1}, {2}, frozenset([2]), [3], [3]]
        table = Table([(i,) for i in range(6)], ['id'], [Number()], row_names=list('abcdef'))
        result = table.distinct(lambda row: keys[int(row['id'])])

        self.assertSequenceEqual(result.row_names, ['a', 'c', 'e'])
        self.assertRows(result, [(0,), (2,), (4,)])
