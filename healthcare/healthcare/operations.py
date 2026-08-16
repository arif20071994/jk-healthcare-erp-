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


def build_wellness_bill_item(charge, description, item_type="Consultation"):
	"""Build a bill line for doctor, nutritionist, or fitness services."""
	rate = float(charge or 0)
	return {
		"item_type": item_type,
		"description": description,
		"qty": 1,
		"rate": rate,
		"amount": rate,
	}


def build_consultation_bill_item(charge, description="Consultation Fee"):
	"""Build a single consultation line for a Healthcare Bill."""
	return build_wellness_bill_item(charge, description, item_type="Consultation")


def calculate_bmi(weight_kg, height_cm):
	"""Return BMI and WHO category from weight (kg) and height (cm)."""
	weight = float(weight_kg or 0)
	height = float(height_cm or 0)
	if weight <= 0 or height <= 0:
		raise ValueError("Weight and height must be greater than zero")
	height_m = height / 100.0
	bmi = round(weight / (height_m * height_m), 1)
	if bmi < 18.5:
		category = "Underweight"
	elif bmi < 25:
		category = "Normal"
	elif bmi < 30:
		category = "Overweight"
	else:
		category = "Obese"
	return {"bmi": bmi, "bmi_category": category}


def calculate_nutrition_totals(meals, targets=None):
	"""Sum meal macros and check the daily calorie target."""
	totals = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
	for meal in meals or []:
		totals["calories"] += float(meal.get("calories") or 0)
		totals["protein"] += float(meal.get("protein_g") or meal.get("protein") or 0)
		totals["carbs"] += float(meal.get("carbs_g") or meal.get("carbs") or 0)
		totals["fat"] += float(meal.get("fat_g") or meal.get("fat") or 0)
	for key in totals:
		totals[key] = round(totals[key], 2)

	targets = targets or {}
	target_calories = float(targets.get("target_calories") or 0)
	totals["target_calories"] = target_calories
	if target_calories:
		totals["within_calorie_target"] = abs(totals["calories"] - target_calories) <= (
			target_calories * 0.10
		)
	else:
		totals["within_calorie_target"] = True
	return totals


def calculate_fitness_progress(sessions_planned, sessions_completed):
	"""Return fitness program progress from planned vs completed sessions."""
	planned = int(sessions_planned or 0)
	completed = int(sessions_completed or 0)
	if planned < 0:
		raise ValueError("Planned sessions cannot be negative")
	if completed < 0:
		raise ValueError("Completed sessions cannot be negative")
	if planned and completed > planned:
		raise ValueError("Completed sessions cannot exceed planned sessions")

	if completed <= 0:
		status = "Not Started"
	elif planned and completed >= planned:
		status = "Completed"
	else:
		status = "In Progress"

	percent = 0.0 if planned == 0 else round((completed / float(planned)) * 100, 1)
	return {
		"sessions_planned": planned,
		"sessions_completed": completed,
		"progress_percent": percent,
		"status": status,
	}


def calculate_pharmacy_totals(items):
	"""Sum pharmacy dispense lines."""
	if not items:
		raise ValueError("Add at least one medicine to dispense")
	return calculate_bill_totals(items, paid_amount=0, submitted=False)


def calculate_lab_package_pricing(tests, package_rate=None, discount_percent=0):
	"""Price a lab package from individual tests and an optional discount."""
	if not tests:
		raise ValueError("Add at least one lab test to the package")

	list_total = 0.0
	for test in tests:
		list_total += float(test.get("rate") or 0)
	list_total = round(list_total, 2)

	discount_percent = float(discount_percent or 0)
	if discount_percent < 0 or discount_percent > 100:
		raise ValueError("Discount percent must be between 0 and 100")

	if discount_percent:
		selling = round(list_total * (1 - discount_percent / 100.0), 2)
	elif package_rate not in (None, ""):
		selling = round(float(package_rate), 2)
	else:
		selling = list_total

	if selling < 0:
		raise ValueError("Package rate cannot be negative")

	return {
		"list_total": list_total,
		"package_rate": selling,
		"discount_percent": discount_percent,
		"savings": round(list_total - selling, 2),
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
