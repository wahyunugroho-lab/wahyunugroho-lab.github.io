import unittest

import sync_medium as s

BASE = s.PROFILE + "/"
# A fixed sample, so edits to index.html can never break these tests.
PAGE = (
    '<dl><div><dt>Proving Grounds</dt><dd data-group="pg">'
    f'<a href="{BASE}jacko-998ad9fdeba9">Jacko</a></dd></div>'
    '<div><dt>Hack The Box</dt><dd data-group="htb"></dd></div>'
    '<div><dt>Mobile Hacking Lab</dt><dd data-group="mhl"></dd></div>' + s.END
)


def feed(*items):
    body = "".join(
        f"<item><title><![CDATA[{t}]]></title><link>{u}?source=rss</link></item>" for t, u in items
    )
    return f"<rss><channel>{body}</channel></rss>".encode()


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.page = PAGE

    def add(self, *items):
        return s.add_stories(self.page, s.parse_feed(feed(*items)))

    def test_new_story_goes_first_in_its_group(self):
        page, added = self.add(("Nickel — Walkthrough (OffSec Proving Grounds)", BASE + "nickel-aaaaaaaaaaaa"))
        self.assertEqual(added, ["Nickel"])
        self.assertIn(f'<dd data-group="pg"><a href="{BASE}nickel-aaaaaaaaaaaa">Nickel</a>', page)

    def test_mobile_hacking_lab_story_gets_its_own_row(self):
        page, added = self.add(("Strings — Walkthrough (Mobile Hacking Labs)", BASE + "strings-abababababab"))
        self.assertEqual(added, ["Strings"])
        self.assertIn(f'<dd data-group="mhl"><a href="{BASE}strings-abababababab">Strings</a>', page)

    def test_known_story_is_skipped(self):
        page, added = self.add(("Jacko— Walkthrough (OffSec Proving Grounds)", BASE + "renamed-998ad9fdeba9"))
        self.assertEqual((page, added), (self.page, []))

    def test_running_twice_adds_once(self):
        stories = s.parse_feed(feed(("Forest — Walkthrough (Hack The Box)", BASE + "forest-bbbbbbbbbbbb")))
        once, added = s.add_stories(self.page, stories)
        self.assertEqual(added, ["Forest"])
        self.assertEqual(s.add_stories(once, stories), (once, []))

    def test_unknown_topic_goes_to_one_other_row(self):
        page, added = self.add(("B topic", BASE + "b-cccccccccccc"), ("A topic", BASE + "a-dddddddddddd"))
        self.assertEqual(added, ["A topic", "B topic"])
        self.assertEqual(page.count('data-group="other"'), 1)

    def test_title_is_escaped_and_foreign_links_ignored(self):
        page, added = self.add(
            ("<script>x</script>", BASE + "x-eeeeeeeeeeee"), ("Bad", "https://example.com/bad-ffffffffffff")
        )
        self.assertEqual(len(added), 1)
        self.assertNotIn("<script>x", page)
        self.assertNotIn("example.com", page)


if __name__ == "__main__":
    unittest.main()
