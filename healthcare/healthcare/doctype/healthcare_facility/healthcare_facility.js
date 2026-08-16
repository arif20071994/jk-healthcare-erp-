// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Healthcare Facility', {
	refresh: function(frm) {
		frm.set_query('practitioner', 'practitioners', function() {
			return {
				filters: {
					status: 'Active'
				}
			};
		});
	}
});
