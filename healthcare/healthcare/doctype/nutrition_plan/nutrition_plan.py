# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document

from healthcare.healthcare.operations import calculate_nutrition_totals


class NutritionPlan(Document):
	def validate(self):
		self.validate_practitioner_role()
		self.set_totals()

	def validate_practitioner_role(self):
		role = frappe.db.get_value("Healthcare Practitioner", self.nutritionist, "practitioner_role")
		if role and role != "Nutritionist":
			frappe.throw(
				_("{0} is not a Nutritionist").format(frappe.bold(self.nutritionist_name or self.nutritionist)),
				title=_("Invalid Practitioner"),
			)

	def set_totals(self):
		totals = calculate_nutrition_totals(
			[
				{
					"calories": row.calories,
					"protein_g": row.protein_g,
					"carbs_g": row.carbs_g,
					"fat_g": row.fat_g,
				}
				for row in self.meals or []
			],
			{"target_calories": self.target_calories},
		)
		self.total_calories = totals["calories"]
		self.total_protein = totals["protein"]
		self.total_carbs = totals["carbs"]
		self.total_fat = totals["fat"]
