import unittest

import library_maker


class LibraryMakerTests(unittest.TestCase):
    def test_detects_supported_library_types_and_rejects_unknown_requests(self):
        self.assertEqual(library_maker.library_kind("simple arithmetic library"), "arithmetic")
        self.assertEqual(library_maker.library_kind("reverse and count text"), "text")
        self.assertIsNone(library_maker.library_kind("weather forecast library"))

    def test_generated_python_arithmetic_library_has_working_operations(self):
        namespace = {}
        source = library_maker.render_python("calculator", "simple arithmetic", "arithmetic")
        exec(compile(source, "calculator.py", "exec"), namespace)

        self.assertEqual(namespace["add"](4, 3), 7)
        self.assertEqual(namespace["subtract"](4, 3), 1)
        self.assertEqual(namespace["multiply"](4, 3), 12)
        self.assertEqual(namespace["divide"](9, 3), 3)
        with self.assertRaises(ZeroDivisionError):
            namespace["divide"](1, 0)

    def test_generated_python_text_library_handles_empty_and_normal_text(self):
        namespace = {}
        source = library_maker.render_python("text_tools", "text utilities", "text")
        exec(compile(source, "text_tools.py", "exec"), namespace)

        self.assertEqual(namespace["reverse_text"]("abc"), "cba")
        self.assertEqual(namespace["uppercase_text"]("Hello"), "HELLO")
        self.assertEqual(namespace["lowercase_text"]("Hello"), "hello")
        self.assertEqual(namespace["count_words"]("  one \t two\n"), 2)
        self.assertEqual(namespace["count_words"](" \t\n"), 0)
        self.assertEqual(namespace["sort_words"]("pear apple"), "apple pear")

    def test_generated_languages_expose_useful_functions_not_print_stubs(self):
        arithmetic = {
            "python": library_maker.render_files("calc", "arithmetic", "python", "arithmetic"),
            "javascript": library_maker.render_files("calc", "arithmetic", "javascript", "arithmetic"),
            "cpp": library_maker.render_files("calc", "arithmetic", "cpp", "arithmetic"),
        }
        for language_files in arithmetic.values():
            contents = "\n".join(language_files.values())
            self.assertIn("add", contents)
            self.assertIn("divide", contents)
            self.assertNotIn("print(", contents)

    def test_module_name_avoids_windows_reserved_device_names(self):
        self.assertEqual(library_maker.module_name("CON"), "lib_con")


if __name__ == "__main__":
    unittest.main()
