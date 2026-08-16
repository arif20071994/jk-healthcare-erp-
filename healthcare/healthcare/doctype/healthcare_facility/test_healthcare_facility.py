# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.tests.utils import FrappeTestCase

import frappe

from healthcare.healthcare.doctype.patient_appointment.test_patient_appointment import (
	create_healthcare_docs,
)


class TestHealthcareFacility(FrappeTestCase):
	def setUp(self):
		frappe.db.sql("delete from `tabHealthcare Facility` where facility_name like '_Test %'")

	def test_duplicate_doctor_assignment_is_rejected(self):
		patient, practitioner = create_healthcare_docs()
		facility = create_healthcare_facility()
		facility.append("practitioners", {"practitioner": practitioner, "is_active": 1})
		facility.append("practitioners", {"practitioner": practitioner, "is_active": 1})
		self.assertRaises(frappe.ValidationError, facility.insert)

	def test_facility_lists_assigned_doctors(self):
		patient, practitioner = create_healthcare_docs()
		facility = create_healthcare_facility()
		facility.append("practitioners", {
			"practitioner": practitioner,
			"consultation_charge": 700,
			"is_active": 1,
		})
		facility.insert()
		self.assertIn(practitioner, facility.get_assigned_practitioners())


def create_healthcare_facility(facility_name="_Test City Hospital", facility_type="Hospital"):
	existing = frappe.db.exists("Healthcare Facility", {"facility_name": facility_name})
	if existing:
		return frappe.get_doc("Healthcare Facility", existing)

	company = frappe.defaults.get_defaults().get("company")
	if not company:
		company = frappe.db.get_single_value("Global Defaults", "default_company")

	facility = frappe.get_doc({
		"doctype": "Healthcare Facility",
		"facility_name": facility_name,
		"facility_type": facility_type,
		"company": company,
		"is_active": 1,
	})
	return facility
