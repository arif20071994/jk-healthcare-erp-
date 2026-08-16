# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate, today

from healthcare.healthcare.doctype.healthcare_settings.healthcare_settings import (
	get_income_account,
	get_receivable_account,
)
from healthcare.healthcare.operations import (
	FacilityMismatchError,
	build_consultation_bill_item,
	build_wellness_bill_item,
	calculate_bill_totals,
	get_consultation_charge,
	validate_facility_consistency,
)


class HealthcareBill(Document):
	def validate(self):
		self.set_missing_values()
		self.validate_facility()
		self.set_totals()

	def on_submit(self):
		self.set_totals(submitted=True)
		self.db_set("status", self.status)
		self.db_set("outstanding_amount", self.outstanding_amount)
		self.db_set("total", self.total)
		self.mark_appointment_invoiced()

	def on_cancel(self):
		self.db_set("status", "Cancelled")
		if self.appointment and not self.sales_invoice:
			frappe.db.set_value("Patient Appointment", self.appointment, "invoiced", 0)

	def set_missing_values(self):
		if self.healthcare_facility and not self.company:
			self.company = frappe.db.get_value(
				"Healthcare Facility", self.healthcare_facility, "company"
			)
		if self.healthcare_facility and not self.facility_type:
			self.facility_type = frappe.db.get_value(
				"Healthcare Facility", self.healthcare_facility, "facility_type"
			)
		if not self.posting_date:
			self.posting_date = today()

	def validate_facility(self):
		patient_facility = frappe.db.get_value("Patient", self.patient, "healthcare_facility")
		practitioner_facility = None
		assigned = None
		if self.practitioner:
			practitioner_facility = frappe.db.get_value(
				"Healthcare Practitioner", self.practitioner, "healthcare_facility"
			)
		if self.healthcare_facility:
			assigned = frappe.get_all(
				"Healthcare Facility Practitioner",
				filters={
					"parent": self.healthcare_facility,
					"parenttype": "Healthcare Facility",
				},
				fields=["practitioner", "is_active"],
			)
		try:
			validate_facility_consistency(
				appointment_facility=self.healthcare_facility,
				patient_facility=patient_facility,
				practitioner_facility=practitioner_facility,
				assigned_practitioners=assigned,
				practitioner=self.practitioner,
			)
		except FacilityMismatchError as exc:
			frappe.throw(_(str(exc)), title=_("Facility Mismatch"))

	def set_totals(self, submitted=None):
		if submitted is None:
			submitted = bool(self.docstatus)
		items = []
		for row in self.items or []:
			items.append({"qty": row.qty, "rate": row.rate})
		totals = calculate_bill_totals(items, self.paid_amount, submitted=submitted)
		for row, normalized in zip(self.items or [], totals["items"]):
			row.amount = normalized["amount"]
		self.total = totals["total"]
		self.paid_amount = totals["paid_amount"]
		self.outstanding_amount = totals["outstanding_amount"]
		self.status = totals["status"]

	def mark_appointment_invoiced(self):
		if self.appointment and self.status == "Paid":
			frappe.db.set_value("Patient Appointment", self.appointment, "invoiced", 1)
			frappe.db.set_value("Patient Appointment", self.appointment, "paid_amount", self.paid_amount)


@frappe.whitelist()
def create_bill_from_appointment(appointment):
	appointment = frappe.get_doc("Patient Appointment", appointment)
	existing = frappe.db.exists(
		"Healthcare Bill",
		{"appointment": appointment.name, "docstatus": ["<", 2]},
	)
	if existing:
		frappe.throw(
			_("Healthcare Bill {0} already exists for this appointment").format(
				frappe.bold(existing)
			)
		)

	facility = appointment.get("healthcare_facility")
	if not facility:
		facility = frappe.db.get_value("Patient", appointment.patient, "healthcare_facility")
	if not facility and appointment.practitioner:
		facility = frappe.db.get_value(
			"Healthcare Practitioner", appointment.practitioner, "healthcare_facility"
		)
	if not facility:
		frappe.throw(_("Set a Hospital / Clinic on the appointment, patient, or doctor first"))

	facility_doc = frappe.get_doc("Healthcare Facility", facility)
	fallback_charge = 0
	if appointment.practitioner:
		fallback_charge = (
			appointment.paid_amount
			or frappe.db.get_value(
				"Healthcare Practitioner", appointment.practitioner, "op_consulting_charge"
			)
			or 0
		)
	charge = get_consultation_charge(
		[
			{
				"practitioner": row.practitioner,
				"consultation_charge": row.consultation_charge,
				"is_active": row.is_active,
			}
			for row in facility_doc.practitioners or []
		],
		appointment.practitioner,
		fallback_charge,
	)
	if appointment.paid_amount:
		charge = flt(appointment.paid_amount)

	item = build_consultation_bill_item(
		charge, description=_("Consultation Fee - {0}").format(
			appointment.practitioner_name or appointment.practitioner or _("Doctor")
		)
	)
	item["reference_dt"] = "Patient Appointment"
	item["reference_dn"] = appointment.name

	bill = frappe.new_doc("Healthcare Bill")
	bill.healthcare_facility = facility
	bill.company = appointment.company or facility_doc.company
	bill.posting_date = getdate(appointment.appointment_date) or today()
	bill.patient = appointment.patient
	bill.practitioner = appointment.practitioner
	bill.appointment = appointment.name
	bill.mode_of_payment = appointment.mode_of_payment
	bill.append("items", item)
	bill.insert()
	return bill


def _create_wellness_bill(doc, practitioner, item_type, description, charge, reference_doctype):
	existing = frappe.db.exists(
		"Healthcare Bill",
		{"items.reference_dn": doc.name, "docstatus": ["<", 2]},
	)
	if existing:
		frappe.throw(
			_("Healthcare Bill {0} already exists for this service").format(frappe.bold(existing))
		)

	facility = doc.get("healthcare_facility")
	if not facility:
		facility = frappe.db.get_value("Patient", doc.patient, "healthcare_facility")
	if not facility:
		frappe.throw(_("Set a Hospital / Clinic on the document or patient first"))

	item = build_wellness_bill_item(charge, description, item_type=item_type)
	item["reference_dt"] = reference_doctype
	item["reference_dn"] = doc.name

	bill = frappe.new_doc("Healthcare Bill")
	bill.healthcare_facility = facility
	bill.company = doc.get("company") or frappe.db.get_value("Healthcare Facility", facility, "company")
	bill.posting_date = today()
	bill.patient = doc.patient
	bill.practitioner = practitioner
	bill.appointment = doc.get("appointment")
	bill.append("items", item)
	bill.insert()
	doc.db_set("invoiced", 1)
	return bill


@frappe.whitelist()
def create_bill_from_nutrition_consultation(consultation):
	consultation = frappe.get_doc("Nutrition Consultation", consultation)
	if consultation.docstatus != 1:
		frappe.throw(_("Submit the Nutrition Consultation before creating a bill"))
	return _create_wellness_bill(
		consultation,
		consultation.nutritionist,
		"Nutrition",
		_("Nutrition Consultation - {0}").format(
			consultation.nutritionist_name or consultation.nutritionist
		),
		consultation.charge,
		"Nutrition Consultation",
	)


@frappe.whitelist()
def create_bill_from_fitness_session(session):
	session = frappe.get_doc("Fitness Session", session)
	if session.docstatus != 1:
		frappe.throw(_("Submit the Fitness Session before creating a bill"))
	return _create_wellness_bill(
		session,
		session.trainer,
		"Fitness",
		_("Fitness Session - {0}").format(session.trainer_name or session.trainer),
		session.charge,
		"Fitness Session",
	)


@frappe.whitelist()
def create_bill_from_pharmacy_dispense(dispense):
	dispense = frappe.get_doc("Pharmacy Dispense", dispense)
	if dispense.docstatus != 1:
		frappe.throw(_("Submit the Pharmacy Dispense before creating a bill"))
	return _create_wellness_bill(
		dispense,
		dispense.practitioner,
		"Pharmacy",
		_("Pharmacy Dispense - {0}").format(dispense.patient_name or dispense.patient),
		dispense.total,
		"Pharmacy Dispense",
	)


@frappe.whitelist()
def create_bill_from_lab_package_order(order):
	order = frappe.get_doc("Lab Package Order", order)
	if order.docstatus != 1:
		frappe.throw(_("Submit the Lab Package Order before creating a bill"))
	return _create_wellness_bill(
		order,
		order.practitioner,
		"Lab Package",
		_("Lab Package - {0}").format(order.lab_package),
		order.package_rate,
		"Lab Package Order",
	)


@frappe.whitelist()
def make_sales_invoice(source_name):
	bill = frappe.get_doc("Healthcare Bill", source_name)
	if bill.docstatus != 1:
		frappe.throw(_("Submit the Healthcare Bill before creating a Sales Invoice"))
	if bill.sales_invoice:
		frappe.throw(_("Sales Invoice {0} already exists").format(frappe.bold(bill.sales_invoice)))

	customer = frappe.db.get_value("Patient", bill.patient, "customer")
	if not customer:
		frappe.throw(
			_("Please set a Customer linked to Patient {0}").format(frappe.bold(bill.patient))
		)

	uom = frappe.db.exists("UOM", "Nos") or frappe.db.get_single_value("Stock Settings", "stock_uom")
	sales_invoice = frappe.new_doc("Sales Invoice")
	sales_invoice.customer = customer
	sales_invoice.patient = bill.patient
	sales_invoice.company = bill.company
	sales_invoice.due_date = getdate(bill.posting_date) or today()
	sales_invoice.ref_practitioner = bill.practitioner
	if sales_invoice.meta.has_field("healthcare_facility"):
		sales_invoice.healthcare_facility = bill.healthcare_facility
	if sales_invoice.meta.has_field("healthcare_bill"):
		sales_invoice.healthcare_bill = bill.name
	sales_invoice.debit_to = get_receivable_account(bill.company)

	for row in bill.items:
		item_line = sales_invoice.append("items", {})
		item_line.item_name = row.description
		item_line.description = row.description
		item_line.qty = row.qty
		item_line.uom = uom
		item_line.conversion_factor = 1
		item_line.rate = row.rate
		item_line.amount = row.amount
		item_line.income_account = get_income_account(bill.practitioner, bill.company)
		item_line.reference_dt = row.reference_dt or "Healthcare Bill"
		item_line.reference_dn = row.reference_dn or bill.name

	sales_invoice.set_missing_values()
	sales_invoice.insert()
	bill.db_set("sales_invoice", sales_invoice.name)
	bill.db_set("invoiced", 1)
	return sales_invoice.name
