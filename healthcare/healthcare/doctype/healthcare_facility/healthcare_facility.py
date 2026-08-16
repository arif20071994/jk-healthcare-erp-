# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document

from healthcare.healthcare.operations import get_assigned_practitioner_names


class HealthcareFacility(Document):
	def validate(self):
		self.validate_duplicate_practitioners()

	def validate_duplicate_practitioners(self):
		seen = set()
		for row in self.practitioners or []:
			if not row.practitioner:
				continue
			if row.practitioner in seen:
				frappe.throw(
					_("Practitioner {0} is assigned more than once").format(
						frappe.bold(row.practitioner_name or row.practitioner)
					)
				)
			seen.add(row.practitioner)

	def get_assigned_practitioners(self, active_only=True):
		rows = []
		for row in self.practitioners or []:
			if active_only and not row.is_active:
				continue
			rows.append({
				"practitioner": row.practitioner,
				"consultation_charge": row.consultation_charge,
				"is_active": row.is_active,
			})
		return get_assigned_practitioner_names(rows)


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_facility_practitioner_list(doctype, txt, searchfield, start, page_len, filters=None):
	filters = filters or {}
	if isinstance(filters, dict):
		filters = {key: value for key, value in filters.items() if value}
	facility = filters.pop("healthcare_facility", None) if isinstance(filters, dict) else None

	if facility:
		assigned = frappe.get_all(
			"Healthcare Facility Practitioner",
			filters={"parent": facility, "parenttype": "Healthcare Facility", "is_active": 1},
			pluck="practitioner",
		)
		primary = frappe.get_all(
			"Healthcare Practitioner",
			filters={"healthcare_facility": facility, "status": "Active"},
			pluck="name",
		)
		allowed = list({name for name in assigned + primary if name})
		if not allowed:
			return []
		filters["name"] = ["in", allowed]

	return frappe.get_all(
		"Healthcare Practitioner",
		fields=["name", "practitioner_name", "mobile_phone"],
		filters={**{"status": "Active"}, **filters},
		or_filters={
			"name": ("like", "%%%s%%" % txt),
			"practitioner_name": ("like", "%%%s%%" % txt),
		},
		start=start,
		page_length=page_len,
		order_by="practitioner_name",
		as_list=1,
	)
