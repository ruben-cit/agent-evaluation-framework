import unittest

from local_preview import command, missing


class CommandTest(unittest.TestCase):
    def test_serves_the_readme_through_portless_on_its_assigned_port(self):
        self.assertEqual(
            command(),
            [
                "portless", "run", "--name", "agent-evaluation-framework",
                "sh", "-c",
                'exec gh markdown-preview README.md --port "$PORT" --disable-auto-open',
            ],
        )


class MissingTest(unittest.TestCase):
    def test_nothing_is_missing_when_everything_is_installed(self):
        self.assertIsNone(missing(lambda program: "/bin/" + program, "gh markdown-preview\n"))

    def test_names_a_program_that_is_not_installed(self):
        self.assertEqual(
            missing(lambda program: None if program == "portless" else "/bin/gh", ""),
            "portless must be installed before starting a preview.",
        )

    def test_names_the_command_that_installs_the_extension(self):
        self.assertEqual(
            missing(lambda program: "/bin/" + program, "gh other\n"),
            "Install the preview extension: gh extension install yusukebe/gh-markdown-preview",
        )


if __name__ == "__main__":
    unittest.main()
