# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _


def get_patient_for_user(user=None):
	user = user or frappe.session.user
	if not user or user == "Guest":
		return None
	return (
		frappe.db.get_value("Patient", {"user_id": user}, "name")
		or frappe.db.get_value("Patient", {"email": user}, "name")
	)


def require_patient(allow_redirect=True):
	if frappe.session.user == "Guest":
		if allow_redirect:
			frappe.local.flags.redirect_location = "/login?redirect-to=/wellness"
			raise frappe.Redirect
		frappe.throw(_("Please login to continue"), frappe.PermissionError)
	patient = get_patient_for_user()
	if not patient:
		frappe.throw(_("No Patient record is linked to this login"), frappe.PermissionError)
	return patient


def has_website_permission(doc, ptype, user, verbose=False):
	patient = get_patient_for_user(user)
	return bool(patient and getattr(doc, "patient", None) == patient)


@frappe.whitelist()
def request_lab_package(package):
	patient = require_patient(allow_redirect=False)
	package_doc = frappe.get_doc("Lab Package", package)
	if not package_doc.is_active:
		frappe.throw(_("This lab package is not available"))

	order = frappe.new_doc("Lab Package Order")
	order.patient = patient
	order.lab_package = package_doc.name
	order.healthcare_facility = frappe.db.get_value("Patient", patient, "healthcare_facility")
	order.insert(ignore_permissions=True)
	return order.name
