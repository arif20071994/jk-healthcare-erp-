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


class TestNutritionPlan(FrappeTestCase):
	def test_nutrition_plan_totals(self):
		patient = create_patient(id=80)
		nutritionist = create_practitioner(id=80)
		frappe.db.set_value("Healthcare Practitioner", nutritionist, "practitioner_role", "Nutritionist")

		plan = frappe.get_doc({
			"doctype": "Nutrition Plan",
			"patient": patient,
			"nutritionist": nutritionist,
			"goal": "Weight Loss",
			"start_date": nowdate(),
			"target_calories": 1500,
			"meals": [
				{"meal_type": "Breakfast", "food_item": "Oats", "calories": 350, "protein_g": 12, "carbs_g": 50, "fat_g": 8},
				{"meal_type": "Lunch", "food_item": "Rice and fish", "calories": 550, "protein_g": 28, "carbs_g": 60, "fat_g": 14},
			],
		})
		plan.insert()
		self.assertEqual(plan.total_calories, 900)
		self.assertEqual(plan.total_protein, 40)

	def test_doctor_cannot_own_nutrition_plan(self):
		patient = create_patient(id=81)
		doctor = create_practitioner(id=81)
		frappe.db.set_value("Healthcare Practitioner", doctor, "practitioner_role", "Doctor")

		plan = frappe.get_doc({
			"doctype": "Nutrition Plan",
			"patient": patient,
			"nutritionist": doctor,
			"goal": "General Wellness",
			"start_date": nowdate(),
		})
		self.assertRaises(frappe.ValidationError, plan.insert)
