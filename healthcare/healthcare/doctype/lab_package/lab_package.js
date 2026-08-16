// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Lab Package', {
	setup: function(frm) {
		frm.set_query('lab_test_template', 'tests', function() {
			return {
				filters: { disabled: 0 }
			};
		});
		frm.set_query('healthcare_facility', function() {
			return { filters: { is_active: 1 } };
		});
	}
});
