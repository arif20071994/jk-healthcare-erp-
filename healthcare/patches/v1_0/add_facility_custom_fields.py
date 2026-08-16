# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals


def execute():
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	create_custom_fields({
		"Sales Invoice": [
			{
				"fieldname": "healthcare_facility",
				"label": "Hospital / Clinic",
				"fieldtype": "Link",
				"options": "Healthcare Facility",
				"insert_after": "patient_name",
			},
			{
				"fieldname": "healthcare_bill",
				"label": "Healthcare Bill",
				"fieldtype": "Link",
				"options": "Healthcare Bill",
				"insert_after": "healthcare_facility",
				"read_only": 1,
			},
		]
	}, update=True)
