# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe
from frappe import _
from frappe.model.document import Document

from healthcare.healthcare.operations import calculate_fitness_progress


class FitnessProgram(Document):
	def validate(self):
		self.validate_practitioner_role()
		self.set_progress()

	def validate_practitioner_role(self):
		role = frappe.db.get_value("Healthcare Practitioner", self.trainer, "practitioner_role")
		if role and role != "Fitness Trainer":
			frappe.throw(
				_("{0} is not a Fitness Trainer").format(frappe.bold(self.trainer_name or self.trainer)),
				title=_("Invalid Practitioner"),
			)

	def set_progress(self):
		if self.status == "Cancelled":
			return
		progress = calculate_fitness_progress(self.sessions_planned, self.sessions_completed)
		self.progress_percent = progress["progress_percent"]
		self.status = progress["status"]

	def add_completed_session(self):
		self.sessions_completed = int(self.sessions_completed or 0) + 1
		self.set_progress()
		self.save(ignore_permissions=True)

	def remove_completed_session(self):
		completed = int(self.sessions_completed or 0)
		self.sessions_completed = max(completed - 1, 0)
		self.set_progress()
		self.save(ignore_permissions=True)
