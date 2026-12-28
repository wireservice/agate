from agate import Table
from agate.data_types import Text
from agate.testcase import AgateTestCase
from agate.warns import DuplicateColumnWarning


class TestSelect(AgateTestCase):
    def test_select_repeated_column(self):
        table = Table([('sensor', 'control')], ['name', 'name_2'], [Text(), Text()])

        with self.assertWarns(DuplicateColumnWarning):
            selected = table.select(['name', 'name', 'name_2'])

        self.assertColumnNames(selected, ['name', 'name_2', 'name_2_2'])
        self.assertEqual(selected.rows[0]['name_2'], 'sensor')
        self.assertEqual(selected.rows[0]['name_2_2'], 'control')
