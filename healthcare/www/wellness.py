# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe

from healthcare.healthcare.portal import require_patient

no_cache = 1


def get_context(context):
	patient = require_patient()
	patient_doc = frappe.get_doc("Patient", patient)

	context.no_cache = 1
	context.show_sidebar = True
	context.title = "My Wellness"
	context.patient = patient_doc
	context.appointments = frappe.get_all(
		"Patient Appointment",
		filters={"patient": patient, "status": ["!=", "Cancelled"]},
		fields=["name", "practitioner_name", "appointment_date", "appointment_time", "status", "healthcare_facility"],
		order_by="appointment_date desc",
		limit=8,
	)
	context.nutrition_plans = frappe.get_all(
		"Nutrition Plan",
		filters={"patient": patient, "status": ["!=", "Cancelled"]},
		fields=["name", "goal", "status", "start_date", "total_calories", "nutritionist_name"],
		order_by="modified desc",
		limit=8,
	)
	context.fitness_programs = frappe.get_all(
		"Fitness Program",
		filters={"patient": patient, "status": ["!=", "Cancelled"]},
		fields=["name", "goal", "status", "sessions_planned", "sessions_completed", "progress_percent", "trainer_name"],
		order_by="modified desc",
		limit=8,
	)
	context.bills = frappe.get_all(
		"Healthcare Bill",
		filters={"patient": patient, "docstatus": ["<", 2]},
		fields=["name", "posting_date", "total", "outstanding_amount", "status"],
		order_by="posting_date desc",
		limit=8,
	)
	context.pharmacy = frappe.get_all(
		"Pharmacy Dispense",
		filters={"patient": patient, "docstatus": ["<", 2]},
		fields=["name", "posting_date", "total", "status"],
		order_by="posting_date desc",
		limit=8,
	)
	context.lab_orders = frappe.get_all(
		"Lab Package Order",
		filters={"patient": patient, "docstatus": ["<", 2]},
		fields=["name", "lab_package", "order_date", "package_rate", "status"],
		order_by="order_date desc",
		limit=8,
	)
	context.lab_packages = frappe.get_all(
		"Lab Package",
		filters={"is_active": 1},
		fields=["name", "package_name", "package_rate", "list_total", "savings", "description"],
		order_by="package_name",
		limit=12,
	)
