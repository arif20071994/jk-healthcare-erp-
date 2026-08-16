# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import os
import unittest


class TestErpDemo(unittest.TestCase):
	def test_demo_assets_are_present(self):
		root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "public", "erp_demo"))
		for name in ("index.html", "styles.css", "app.js"):
			path = os.path.join(root, name)
			self.assertTrue(os.path.isfile(path), path)
			with open(path, "r", encoding="utf-8") as handle:
				self.assertTrue(handle.read().strip())

	def test_demo_covers_core_modules(self):
		app_js = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "public", "erp_demo", "app.js"))
		with open(app_js, "r", encoding="utf-8") as handle:
			source = handle.read()
		for marker in (
			"facilities",
			"practitioners",
			"patients",
			"appointments",
			"billing",
			"nutrition",
			"fitness",
			"pharmacy",
			"labPackages",
			"wellness",
		):
			self.assertIn(marker, source)


if __name__ == "__main__":
	unittest.main()
