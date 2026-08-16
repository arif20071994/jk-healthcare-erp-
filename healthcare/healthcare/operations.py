# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

"""Facility assignment and consultation billing helpers.

These functions are intentionally free of Frappe imports so the core
hospital / clinic / doctor / patient / appointment / billing rules can
be unit-tested without a full ERPNext site.
"""

from __future__ import unicode_literals


class FacilityMismatchError(ValueError):
	"""Raised when patient, doctor, and appointment facilities do not match."""


def get_assigned_practitioner_names(practitioners):
	"""Return active practitioner names from a facility assignment list."""
	names = []
	for row in practitioners or []:
		if not row:
			continue
		if isinstance(row, dict):
			if row.get("is_active", 1) and row.get("practitioner"):
				names.append(row["practitioner"])
		else:
			names.append(row)
	return names


def get_consultation_charge(practitioners, practitioner, fallback_charge=0):
	"""Return the facility-specific consultation charge for a doctor."""
	for row in practitioners or []:
		if not isinstance(row, dict):
			continue
		if row.get("practitioner") != practitioner:
			continue
		if not row.get("is_active", 1):
			continue
		charge = row.get("consultation_charge")
		if charge not in (None, ""):
			return float(charge)
	return float(fallback_charge or 0)


def validate_facility_consistency(
	appointment_facility,
	patient_facility=None,
	practitioner_facility=None,
	assigned_practitioners=None,
	practitioner=None,
):
	"""Ensure appointment, patient, and doctor belong to the same facility.

	Existing appointments without a facility stay valid so current
	Healthcare flows are not broken.
	"""
	if not appointment_facility:
		return

	if patient_facility and patient_facility != appointment_facility:
		raise FacilityMismatchError(
			"Patient is registered at a different hospital or clinic"
		)

	if practitioner_facility and practitioner_facility != appointment_facility:
		assigned = get_assigned_practitioner_names(assigned_practitioners)
		if practitioner and practitioner in assigned:
			return
		raise FacilityMismatchError(
			"Doctor is not assigned to this hospital or clinic"
		)

	if assigned_practitioners is not None and practitioner:
		assigned = get_assigned_practitioner_names(assigned_practitioners)
		if assigned and practitioner not in assigned:
			raise FacilityMismatchError(
				"Doctor is not assigned to this hospital or clinic"
			)


def build_consultation_bill_item(charge, description="Consultation Fee"):
	"""Build a single consultation line for a Healthcare Bill."""
	rate = float(charge or 0)
	return {
		"item_type": "Consultation",
		"description": description,
		"qty": 1,
		"rate": rate,
		"amount": rate,
	}


def calculate_bill_totals(items, paid_amount=0, submitted=False):
	"""Calculate bill totals and payment status from line items."""
	total = 0.0
	normalized_items = []

	for item in items or []:
		qty = float(item.get("qty") or 0)
		rate = float(item.get("rate") or 0)
		amount = round(qty * rate, 2)
		normalized = dict(item)
		normalized["qty"] = qty
		normalized["rate"] = rate
		normalized["amount"] = amount
		normalized_items.append(normalized)
		total += amount

	total = round(total, 2)
	paid = round(float(paid_amount or 0), 2)
	if paid < 0:
		raise ValueError("Paid amount cannot be negative")
	if paid > total:
		raise ValueError("Paid amount cannot exceed bill total")

	outstanding = round(total - paid, 2)

	if not submitted:
		status = "Draft"
	elif total == 0 or paid <= 0:
		status = "Unpaid"
	elif outstanding <= 0:
		status = "Paid"
	else:
		status = "Partially Paid"

	return {
		"items": normalized_items,
		"total": total,
		"paid_amount": paid,
		"outstanding_amount": outstanding,
		"status": status,
	}
