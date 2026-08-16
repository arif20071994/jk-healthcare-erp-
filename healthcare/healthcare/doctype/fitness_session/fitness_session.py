# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class FitnessSession(Document):
	def validate(self):
		self.validate_practitioner_role()
		self.validate_exertion()

	def on_submit(self):
		self.db_set("status", "Completed")
		if self.fitness_program:
			program = frappe.get_doc("Fitness Program", self.fitness_program)
			program.add_completed_session()

	def on_cancel(self):
		self.db_set("status", "Cancelled")
		if self.fitness_program:
			program = frappe.get_doc("Fitness Program", self.fitness_program)
			program.remove_completed_session()

	def validate_practitioner_role(self):
		role = frappe.db.get_value("Healthcare Practitioner", self.trainer, "practitioner_role")
		if role and role != "Fitness Trainer":
			frappe.throw(
				_("{0} is not a Fitness Trainer").format(frappe.bold(self.trainer_name or self.trainer)),
				title=_("Invalid Practitioner"),
			)

	def validate_exertion(self):
		if self.perceived_exertion in (None, ""):
			return
		if self.perceived_exertion < 1 or self.perceived_exertion > 10:
			frappe.throw(_("Perceived Exertion must be between 1 and 10"))


@frappe.whitelist()
def create_from_appointment(appointment):
	appointment = frappe.get_doc("Patient Appointment", appointment)
	existing = frappe.db.exists(
		"Fitness Session",
		{"appointment": appointment.name, "docstatus": ["<", 2]},
	)
	if existing:
		return existing

	session = frappe.new_doc("Fitness Session")
	session.patient = appointment.patient
	session.trainer = appointment.practitioner
	session.healthcare_facility = appointment.get("healthcare_facility")
	session.company = appointment.company
	session.session_date = getdate(appointment.appointment_date) or today()
	session.appointment = appointment.name
	session.duration_minutes = appointment.duration
	session.charge = appointment.paid_amount
	session.insert()
	return session.name
