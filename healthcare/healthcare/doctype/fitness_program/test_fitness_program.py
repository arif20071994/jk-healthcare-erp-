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


class TestFitnessProgram(FrappeTestCase):
	def test_fitness_program_starts_not_started(self):
		patient = create_patient(id=83)
		trainer = create_practitioner(id=83)
		frappe.db.set_value("Healthcare Practitioner", trainer, "practitioner_role", "Fitness Trainer")

		program = frappe.get_doc({
			"doctype": "Fitness Program",
			"patient": patient,
			"trainer": trainer,
			"goal": "Weight Loss",
			"start_date": nowdate(),
			"sessions_planned": 12,
		})
		program.insert()
		self.assertEqual(program.status, "Not Started")
		self.assertEqual(program.progress_percent, 0)

	def test_doctor_cannot_own_fitness_program(self):
		patient = create_patient(id=84)
		doctor = create_practitioner(id=84)
		frappe.db.set_value("Healthcare Practitioner", doctor, "practitioner_role", "Doctor")

		program = frappe.get_doc({
			"doctype": "Fitness Program",
			"patient": patient,
			"trainer": doctor,
			"goal": "General Fitness",
			"start_date": nowdate(),
			"sessions_planned": 8,
		})
		self.assertRaises(frappe.ValidationError, program.insert)
