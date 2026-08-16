# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.model.document import Document

from healthcare.healthcare.operations import calculate_lab_package_pricing


class LabPackage(Document):
	def validate(self):
		self.set_pricing()

	def set_pricing(self):
		pricing = calculate_lab_package_pricing(
			[{"rate": row.rate} for row in self.tests or []],
			package_rate=self.package_rate,
			discount_percent=self.discount_percent,
		)
		self.list_total = pricing["list_total"]
		self.package_rate = pricing["package_rate"]
		self.savings = pricing["savings"]
