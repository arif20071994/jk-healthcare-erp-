# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import unittest

from healthcare.healthcare.operations import (
	FacilityMismatchError,
	build_consultation_bill_item,
	build_wellness_bill_item,
	calculate_bill_totals,
	calculate_bmi,
	calculate_fitness_progress,
	calculate_nutrition_totals,
	get_assigned_practitioner_names,
	get_consultation_charge,
	validate_facility_consistency,
)


class TestHealthcareOperations(unittest.TestCase):
	def test_assigned_practitioner_names_skip_inactive(self):
		names = get_assigned_practitioner_names([
			{"practitioner": "Dr A", "is_active": 1},
			{"practitioner": "Dr B", "is_active": 0},
			{"practitioner": "Dr C"},
		])
		self.assertEqual(names, ["Dr A", "Dr C"])

	def test_consultation_charge_uses_facility_rate(self):
		charge = get_consultation_charge(
			[
				{"practitioner": "Dr A", "consultation_charge": 800, "is_active": 1},
				{"practitioner": "Dr B", "consultation_charge": 500, "is_active": 1},
			],
			"Dr A",
			fallback_charge=300,
		)
		self.assertEqual(charge, 800)

	def test_consultation_charge_falls_back_when_missing(self):
		charge = get_consultation_charge(
			[{"practitioner": "Dr B", "consultation_charge": 500, "is_active": 1}],
			"Dr A",
			fallback_charge=300,
		)
		self.assertEqual(charge, 300)

	def test_appointment_without_facility_is_allowed(self):
		validate_facility_consistency(
			appointment_facility=None,
			patient_facility="FAC-HOSP",
			practitioner="Dr A",
		)

	def test_patient_facility_must_match_appointment(self):
		with self.assertRaises(FacilityMismatchError):
			validate_facility_consistency(
				appointment_facility="FAC-CLINIC",
				patient_facility="FAC-HOSP",
			)

	def test_doctor_must_be_assigned_to_facility(self):
		with self.assertRaises(FacilityMismatchError):
			validate_facility_consistency(
				appointment_facility="FAC-HOSP",
				practitioner_facility="FAC-CLINIC",
				assigned_practitioners=[{"practitioner": "Dr B", "is_active": 1}],
				practitioner="Dr A",
			)

	def test_visiting_doctor_is_allowed_when_assigned(self):
		validate_facility_consistency(
			appointment_facility="FAC-HOSP",
			practitioner_facility="FAC-CLINIC",
			assigned_practitioners=[{"practitioner": "Dr A", "is_active": 1}],
			practitioner="Dr A",
		)

	def test_bill_totals_and_partial_payment(self):
		totals = calculate_bill_totals(
			[
				{"qty": 1, "rate": 500},
				{"qty": 2, "rate": 150},
			],
			paid_amount=400,
			submitted=True,
		)
		self.assertEqual(totals["total"], 800)
		self.assertEqual(totals["outstanding_amount"], 400)
		self.assertEqual(totals["status"], "Partially Paid")
		self.assertEqual(totals["items"][1]["amount"], 300)

	def test_paid_bill_status(self):
		totals = calculate_bill_totals(
			[build_consultation_bill_item(1200)],
			paid_amount=1200,
			submitted=True,
		)
		self.assertEqual(totals["status"], "Paid")
		self.assertEqual(totals["outstanding_amount"], 0)

	def test_draft_bill_keeps_draft_status(self):
		totals = calculate_bill_totals(
			[build_consultation_bill_item(500)],
			paid_amount=500,
			submitted=False,
		)
		self.assertEqual(totals["status"], "Draft")

	def test_overpayment_is_rejected(self):
		with self.assertRaises(ValueError):
			calculate_bill_totals([{"qty": 1, "rate": 100}], paid_amount=150)

	def test_bmi_categories(self):
		self.assertEqual(calculate_bmi(50, 170)["bmi_category"], "Underweight")
		self.assertEqual(calculate_bmi(68, 170)["bmi_category"], "Normal")
		self.assertEqual(calculate_bmi(80, 170)["bmi_category"], "Overweight")
		self.assertEqual(calculate_bmi(95, 170)["bmi_category"], "Obese")
		self.assertEqual(calculate_bmi(68, 170)["bmi"], 23.5)

	def test_bmi_requires_positive_values(self):
		with self.assertRaises(ValueError):
			calculate_bmi(0, 170)

	def test_nutrition_plan_totals_and_calorie_target(self):
		totals = calculate_nutrition_totals(
			[
				{"meal_type": "Breakfast", "calories": 400, "protein_g": 20, "carbs_g": 40, "fat_g": 12},
				{"meal_type": "Lunch", "calories": 550, "protein_g": 30, "carbs_g": 55, "fat_g": 18},
				{"meal_type": "Dinner", "calories": 500, "protein_g": 28, "carbs_g": 45, "fat_g": 16},
			],
			{"target_calories": 1500},
		)
		self.assertEqual(totals["calories"], 1450)
		self.assertEqual(totals["protein"], 78)
		self.assertTrue(totals["within_calorie_target"])

	def test_nutrition_plan_outside_calorie_target(self):
		totals = calculate_nutrition_totals(
			[{"calories": 2200, "protein_g": 80, "carbs_g": 250, "fat_g": 70}],
			{"target_calories": 1500},
		)
		self.assertFalse(totals["within_calorie_target"])

	def test_fitness_program_progress(self):
		started = calculate_fitness_progress(12, 0)
		self.assertEqual(started["status"], "Not Started")
		self.assertEqual(started["progress_percent"], 0)

		running = calculate_fitness_progress(12, 4)
		self.assertEqual(running["status"], "In Progress")
		self.assertEqual(running["progress_percent"], 33.3)

		done = calculate_fitness_progress(12, 12)
		self.assertEqual(done["status"], "Completed")
		self.assertEqual(done["progress_percent"], 100)

	def test_fitness_session_cannot_exceed_plan(self):
		with self.assertRaises(ValueError):
			calculate_fitness_progress(8, 9)

	def test_wellness_bill_item_types(self):
		nutrition = build_wellness_bill_item(800, "Nutrition Consultation", "Nutrition")
		fitness = build_wellness_bill_item(600, "Fitness Session", "Fitness")
		self.assertEqual(nutrition["item_type"], "Nutrition")
		self.assertEqual(nutrition["amount"], 800)
		self.assertEqual(fitness["item_type"], "Fitness")
		self.assertEqual(fitness["amount"], 600)


if __name__ == "__main__":
	unittest.main()
