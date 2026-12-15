import unittest

from build_glossary import render, splice

CONTEXT = """# Name

Description.

## Language

### Case

**Case**:
A versioned definition with a `{{task}}` & a **key**.
_Avoid_: test

**Task**:
The public field.
"""


class RenderTest(unittest.TestCase):
    def test_renders_groups_and_terms_without_avoid_lines(self):
        self.assertEqual(
            render(CONTEXT),
            "## Glossary\n"
            "\n"
            "### Case\n"
            "\n"
            "- **Case**: A versioned definition with a `{{task}}` & a **key**.\n"
            "- **Task**: The public field.",
        )


class SpliceTest(unittest.TestCase):
    def test_replaces_only_the_text_between_markers(self):
        html = "a<!-- glossary:start -->old<!-- glossary:end -->b"
        self.assertEqual(
            splice(html, "new"),
            "a<!-- glossary:start -->\nnew\n<!-- glossary:end -->b",
        )

    def test_fails_without_markers(self):
        with self.assertRaises(ValueError):
            splice("no markers", "new")


if __name__ == "__main__":
    unittest.main()
