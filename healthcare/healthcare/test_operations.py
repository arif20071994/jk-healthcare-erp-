# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import unittest

from healthcare.healthcare.operations import (
	FacilityMismatchError,
	build_consultation_bill_item,
	calculate_bill_totals,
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


if __name__ == "__main__":
	unittest.main()
