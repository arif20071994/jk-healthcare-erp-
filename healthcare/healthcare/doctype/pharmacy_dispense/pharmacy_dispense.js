// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Pharmacy Dispense', {
	setup: function(frm) {
		frm.set_query('patient', function() {
			return { filters: { status: 'Active' } };
		});
		frm.set_query('healthcare_facility', function() {
			return { filters: { is_active: 1 } };
		});
		frm.set_query('item', 'items', function() {
			return {
				filters: {
					is_stock_item: 1,
					disabled: 0
				}
			};
		});
	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.invoiced) {
			frm.add_custom_button(__('Healthcare Bill'), function() {
				frappe.call({
					method: 'healthcare.healthcare.doctype.healthcare_bill.healthcare_bill.create_bill_from_pharmacy_dispense',
					args: { dispense: frm.doc.name },
					freeze: true,
					callback: function(r) {
						if (r.message) {
							frappe.set_route('Form', 'Healthcare Bill', r.message.name);
						}
					}
				});
			}, __('Create'));
		}
	}
});
