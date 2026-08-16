# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.tests.utils import FrappeTestCase

import frappe
from frappe.utils import nowdate

from healthcare.healthcare.doctype.patient_appointment.test_patient_appointment import create_patient


class TestLabPackage(FrappeTestCase):
	def test_package_and_order_pricing(self):
		template = create_lab_test_template("_Test CBC")
		package = frappe.get_doc({
			"doctype": "Lab Package",
			"package_name": "_Test Full Body Check",
			"discount_percent": 10,
			"tests": [{"lab_test_template": template, "rate": 1000}],
		})
		package.insert()
		self.assertEqual(package.list_total, 1000)
		self.assertEqual(package.package_rate, 900)

		patient = create_patient(id=91)
		order = frappe.get_doc({
			"doctype": "Lab Package Order",
			"patient": patient,
			"lab_package": package.name,
			"order_date": nowdate(),
		})
		order.insert()
		self.assertEqual(order.package_rate, 900)
		self.assertTrue(order.tests)


def create_lab_test_template(name):
	if frappe.db.exists("Lab Test Template", name):
		return name
	template = frappe.get_doc({
		"doctype": "Lab Test Template",
		"lab_test_name": name,
		"lab_test_code": name,
		"lab_test_group": "Blood",
		"department": "Pathology",
		"is_billable": 1,
		"lab_test_rate": 1000,
	})
	template.insert(ignore_permissions=True)
	return template.name
