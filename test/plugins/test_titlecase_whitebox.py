"""White-box tests for TitlecasePlugin (MC/DC gap D3)."""

from types import SimpleNamespace

from beets.test.helper import PluginTestCase
from beetsplug.titlecase import TitlecasePlugin


class TestTitlecaseWhiteBox(PluginTestCase):
    plugin = "titlecase"
    preload_plugin = False

    def test_titlecase_fields_list_with_non_string_first_item(self):
        """D3 vector 3: a non-empty list whose first item is not a string."""
        item = SimpleNamespace(tags=[1, 2])
        with self.configure_plugin({"fields": ["tags"]}):
            TitlecasePlugin().titlecase_fields(item)
        assert item.tags == [1, 2]