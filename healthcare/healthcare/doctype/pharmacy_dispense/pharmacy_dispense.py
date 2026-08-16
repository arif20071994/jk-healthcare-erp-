# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document

from healthcare.healthcare.operations import calculate_pharmacy_totals


class PharmacyDispense(Document):
	def validate(self):
		self.set_totals()

	def on_submit(self):
		self.db_set("status", "Dispensed")

	def on_cancel(self):
		self.db_set("status", "Cancelled")

	def set_totals(self):
		totals = calculate_pharmacy_totals(
			[{"qty": row.qty, "rate": row.rate} for row in self.items or []]
		)
		for row, normalized in zip(self.items or [], totals["items"]):
			row.amount = normalized["amount"]
		self.total = totals["total"]


@frappe.whitelist()
def create_from_encounter(encounter):
	encounter = frappe.get_doc("Patient Encounter", encounter)
	existing = frappe.db.exists(
		"Pharmacy Dispense",
		{"encounter": encounter.name, "docstatus": ["<", 2]},
	)
	if existing:
		return existing

	if not encounter.drug_prescription:
		frappe.throw(_("This encounter has no drug prescription"))

	doc = frappe.new_doc("Pharmacy Dispense")
	doc.patient = encounter.patient
	doc.practitioner = encounter.practitioner
	doc.encounter = encounter.name
	doc.company = encounter.company
	doc.healthcare_facility = frappe.db.get_value("Patient", encounter.patient, "healthcare_facility")
	for row in encounter.drug_prescription:
		doc.append("items", {
			"item": row.drug_code,
			"item_name": row.drug_name,
			"qty": 1,
			"instructions": row.comment,
		})
	doc.insert()
	return doc.name
