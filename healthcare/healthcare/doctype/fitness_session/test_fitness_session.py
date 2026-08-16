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


class TestFitnessSession(FrappeTestCase):
	def test_completed_session_updates_program_progress(self):
		patient = create_patient(id=85)
		trainer = create_practitioner(id=85)
		frappe.db.set_value("Healthcare Practitioner", trainer, "practitioner_role", "Fitness Trainer")

		program = frappe.get_doc({
			"doctype": "Fitness Program",
			"patient": patient,
			"trainer": trainer,
			"goal": "Strength",
			"start_date": nowdate(),
			"sessions_planned": 10,
		})
		program.insert()

		session = frappe.get_doc({
			"doctype": "Fitness Session",
			"patient": patient,
			"trainer": trainer,
			"fitness_program": program.name,
			"session_date": nowdate(),
			"duration_minutes": 45,
			"charge": 600,
		})
		session.insert()
		session.submit()

		program.reload()
		self.assertEqual(session.status, "Completed")
		self.assertEqual(program.sessions_completed, 1)
		self.assertEqual(program.status, "In Progress")
		self.assertEqual(program.progress_percent, 10)
