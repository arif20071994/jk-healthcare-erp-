# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.tests.utils import FrappeTestCase

import frappe
from frappe.utils import nowdate

from healthcare.healthcare.doctype.patient_appointment.test_patient_appointment import (
	create_healthcare_service_items,
	create_patient,
)


class TestPharmacyDispense(FrappeTestCase):
	def test_pharmacy_dispense_totals(self):
		patient = create_patient(id=90)
		item = create_healthcare_service_items()
		doc = frappe.get_doc({
			"doctype": "Pharmacy Dispense",
			"patient": patient,
			"posting_date": nowdate(),
			"items": [{"item": item, "qty": 2, "rate": 50}],
		})
		doc.insert()
		self.assertEqual(doc.total, 100)
		doc.submit()
		self.assertEqual(doc.status, "Dispensed")
