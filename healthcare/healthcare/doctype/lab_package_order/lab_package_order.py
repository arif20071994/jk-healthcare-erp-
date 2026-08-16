# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today

from healthcare.healthcare.operations import calculate_lab_package_pricing


class LabPackageOrder(Document):
	def validate(self):
		self.copy_package_details()
		self.set_pricing()

	def on_submit(self):
		self.db_set("status", "Ordered")
		self.create_lab_tests()

	def on_cancel(self):
		self.db_set("status", "Cancelled")

	def copy_package_details(self):
		if not self.lab_package:
			return
		package = frappe.get_doc("Lab Package", self.lab_package)
		if not package.is_active:
			frappe.throw(_("Lab Package {0} is not active").format(frappe.bold(package.package_name)))
		if not self.tests:
			for row in package.tests:
				self.append("tests", {
					"lab_test_template": row.lab_test_template,
					"test_name": row.test_name,
					"rate": row.rate,
				})
		if not self.healthcare_facility:
			self.healthcare_facility = package.healthcare_facility
		self.package_rate = package.package_rate
		self.list_total = package.list_total

	def set_pricing(self):
		pricing = calculate_lab_package_pricing(
			[{"rate": row.rate} for row in self.tests or []],
			package_rate=self.package_rate,
		)
		self.list_total = pricing["list_total"]
		self.package_rate = pricing["package_rate"]

	def create_lab_tests(self):
		company = self.company or frappe.defaults.get_user_default("company")
		if not company:
			return
		for row in self.tests or []:
			if not row.lab_test_template:
				continue
			filters = {
				"template": row.lab_test_template,
				"patient": self.patient,
			}
			if frappe.get_meta("Lab Test").has_field("lab_package_order"):
				filters["lab_package_order"] = self.name
			if frappe.db.exists("Lab Test", filters):
				continue
			try:
				lab_test = frappe.new_doc("Lab Test")
				lab_test.template = row.lab_test_template
				lab_test.patient = self.patient
				lab_test.practitioner = self.practitioner
				lab_test.company = company
				if lab_test.meta.has_field("lab_package_order"):
					lab_test.lab_package_order = self.name
				lab_test.insert(ignore_permissions=True)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "Lab Package Order: create Lab Test")
