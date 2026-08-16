# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

from frappe.tests.utils import FrappeTestCase

import frappe
from frappe.utils import nowdate

from healthcare.healthcare.doctype.healthcare_bill.healthcare_bill import create_bill_from_appointment
from healthcare.healthcare.doctype.healthcare_facility.test_healthcare_facility import (
	create_healthcare_facility,
)
from healthcare.healthcare.doctype.patient_appointment.test_patient_appointment import (
	create_appointment,
	create_healthcare_docs,
)


class TestHealthcareBill(FrappeTestCase):
	def setUp(self):
		frappe.db.sql("delete from `tabHealthcare Bill`")
		frappe.db.sql("delete from `tabHealthcare Facility` where facility_name like '_Test %'")
		frappe.db.set_value("Healthcare Settings", None, "automate_appointment_invoicing", 0)

	def test_create_bill_from_appointment(self):
		patient, practitioner = create_healthcare_docs()
		facility = create_healthcare_facility()
		facility.append("practitioners", {
			"practitioner": practitioner,
			"consultation_charge": 650,
			"is_active": 1,
		})
		facility.insert()

		frappe.db.set_value("Patient", patient, "healthcare_facility", facility.name)
		frappe.db.set_value("Healthcare Practitioner", practitioner, "healthcare_facility", facility.name)

		appointment = create_appointment(patient, practitioner, nowdate())
		appointment.db_set("healthcare_facility", facility.name)
		appointment.reload()

		bill = create_bill_from_appointment(appointment.name)
		self.assertEqual(bill.patient, patient)
		self.assertEqual(bill.practitioner, practitioner)
		self.assertEqual(bill.healthcare_facility, facility.name)
		self.assertEqual(bill.total, 650)
		self.assertEqual(bill.status, "Draft")
		self.assertEqual(bill.items[0].item_type, "Consultation")

	def test_submit_marks_paid_bill(self):
		patient, practitioner = create_healthcare_docs()
		facility = create_healthcare_facility(facility_name="_Test Green Clinic", facility_type="Clinic")
		facility.insert()
		frappe.db.set_value("Patient", patient, "healthcare_facility", facility.name)

		bill = frappe.get_doc({
			"doctype": "Healthcare Bill",
			"healthcare_facility": facility.name,
			"patient": patient,
			"practitioner": practitioner,
			"paid_amount": 400,
			"items": [{
				"item_type": "Consultation",
				"description": "Consultation Fee",
				"qty": 1,
				"rate": 400,
			}],
		})
		bill.insert()
		bill.submit()
		self.assertEqual(bill.status, "Paid")
		self.assertEqual(bill.outstanding_amount, 0)

	def test_facility_mismatch_is_rejected(self):
		patient, practitioner = create_healthcare_docs()
		hospital = create_healthcare_facility(facility_name="_Test Central Hospital")
		hospital.insert()
		clinic = create_healthcare_facility(facility_name="_Test East Clinic", facility_type="Clinic")
		clinic.insert()
		frappe.db.set_value("Patient", patient, "healthcare_facility", hospital.name)

		bill = frappe.get_doc({
			"doctype": "Healthcare Bill",
			"healthcare_facility": clinic.name,
			"patient": patient,
			"practitioner": practitioner,
			"items": [{
				"item_type": "Consultation",
				"description": "Consultation Fee",
				"qty": 1,
				"rate": 200,
			}],
		})
		self.assertRaises(frappe.ValidationError, bill.insert)
