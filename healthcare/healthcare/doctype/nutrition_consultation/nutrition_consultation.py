# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today

from healthcare.healthcare.operations import calculate_bmi


class NutritionConsultation(Document):
	def validate(self):
		self.validate_practitioner_role()
		self.set_bmi()

	def on_submit(self):
		self.db_set("status", "Completed")

	def on_cancel(self):
		self.db_set("status", "Cancelled")

	def validate_practitioner_role(self):
		role = frappe.db.get_value("Healthcare Practitioner", self.nutritionist, "practitioner_role")
		if role and role != "Nutritionist":
			frappe.throw(
				_("{0} is not a Nutritionist").format(frappe.bold(self.nutritionist_name or self.nutritionist)),
				title=_("Invalid Practitioner"),
			)

	def set_bmi(self):
		if not self.weight_kg or not self.height_cm:
			self.bmi = None
			self.bmi_category = None
			return
		result = calculate_bmi(self.weight_kg, self.height_cm)
		self.bmi = result["bmi"]
		self.bmi_category = result["bmi_category"]


@frappe.whitelist()
def create_from_appointment(appointment):
	appointment = frappe.get_doc("Patient Appointment", appointment)
	existing = frappe.db.exists(
		"Nutrition Consultation",
		{"appointment": appointment.name, "docstatus": ["<", 2]},
	)
	if existing:
		return existing

	consultation = frappe.new_doc("Nutrition Consultation")
	consultation.patient = appointment.patient
	consultation.nutritionist = appointment.practitioner
	consultation.healthcare_facility = appointment.get("healthcare_facility")
	consultation.company = appointment.company
	consultation.consultation_date = getdate(appointment.appointment_date) or today()
	consultation.appointment = appointment.name
	consultation.charge = appointment.paid_amount
	consultation.insert()
	return consultation.name
