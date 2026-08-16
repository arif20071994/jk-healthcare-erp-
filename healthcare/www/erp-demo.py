# -*- coding: utf-8 -*-
# Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
# For license information, please see license.txt

from __future__ import unicode_literals

import frappe

no_cache = 1


def get_context(context):
	frappe.local.flags.redirect_location = "/assets/healthcare/erp_demo/index.html"
	raise frappe.Redirect
