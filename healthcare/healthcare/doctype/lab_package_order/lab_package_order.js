// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Lab Package Order', {
	setup: function(frm) {
		frm.set_query('lab_package', function() {
			return { filters: { is_active: 1 } };
		});
		frm.set_query('healthcare_facility', function() {
			return { filters: { is_active: 1 } };
		});
	},

	lab_package: function(frm) {
		if (!frm.doc.lab_package) {
			return;
		}
		frappe.db.get_doc('Lab Package', frm.doc.lab_package).then((package_doc) => {
			frm.clear_table('tests');
			(package_doc.tests || []).forEach((row) => {
				frm.add_child('tests', {
					lab_test_template: row.lab_test_template,
					test_name: row.test_name,
					rate: row.rate
				});
			});
			frm.set_value('package_rate', package_doc.package_rate);
			frm.set_value('list_total', package_doc.list_total);
			if (!frm.doc.healthcare_facility && package_doc.healthcare_facility) {
				frm.set_value('healthcare_facility', package_doc.healthcare_facility);
			}
			frm.refresh_field('tests');
		});
	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.invoiced) {
			frm.add_custom_button(__('Healthcare Bill'), function() {
				frappe.call({
					method: 'healthcare.healthcare.doctype.healthcare_bill.healthcare_bill.create_bill_from_lab_package_order',
					args: { order: frm.doc.name },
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
