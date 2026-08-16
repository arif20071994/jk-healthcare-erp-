# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.tests.utils import FrappeTestCase

import frappe
from frappe.utils import nowdate

from healthcare.healthcare.doctype.patient_appointment.test_patient_appointment import (
	create_patient,
	create_practitioner,
)


class TestNutritionConsultation(FrappeTestCase):
	def test_consultation_calculates_bmi(self):
		patient = create_patient(id=82)
		nutritionist = create_practitioner(id=82)
		frappe.db.set_value("Healthcare Practitioner", nutritionist, "practitioner_role", "Nutritionist")

		consultation = frappe.get_doc({
			"doctype": "Nutrition Consultation",
			"patient": patient,
			"nutritionist": nutritionist,
			"consultation_date": nowdate(),
			"height_cm": 170,
			"weight_kg": 68,
			"charge": 800,
		})
		consultation.insert()
		self.assertEqual(consultation.bmi, 23.5)
		self.assertEqual(consultation.bmi_category, "Normal")
		consultation.submit()
		self.assertEqual(consultation.status, "Completed")
