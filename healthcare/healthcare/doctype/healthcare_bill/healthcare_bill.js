// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Healthcare Bill', {
	setup: function(frm) {
		frm.set_query('patient', function() {
			return {
				filters: { status: 'Active' }
			};
		});
		frm.set_query('practitioner', function() {
			if (frm.doc.healthcare_facility) {
				return {
					query: 'healthcare.healthcare.doctype.healthcare_facility.healthcare_facility.get_facility_practitioner_list',
					filters: {
						healthcare_facility: frm.doc.healthcare_facility
					}
				};
			}
			return {
				filters: { status: 'Active' }
			};
		});
		frm.set_query('appointment', function() {
			const filters = { status: ['!=', 'Cancelled'] };
			if (frm.doc.patient) {
				filters.patient = frm.doc.patient;
			}
			if (frm.doc.healthcare_facility) {
				filters.healthcare_facility = frm.doc.healthcare_facility;
			}
			return { filters };
		});
		frm.set_query('healthcare_facility', function() {
			return {
				filters: { is_active: 1 }
			};
		});
	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.sales_invoice) {
			frm.add_custom_button(__('Sales Invoice'), function() {
				frappe.call({
					method: 'healthcare.healthcare.doctype.healthcare_bill.healthcare_bill.make_sales_invoice',
					args: { source_name: frm.doc.name },
					freeze: true,
					callback: function(r) {
						if (r.message) {
							frm.reload_doc();
							frappe.set_route('Form', 'Sales Invoice', r.message);
						}
					}
				});
			}, __('Create'));
		}

		if (frm.doc.sales_invoice) {
			frm.add_custom_button(__('Sales Invoice'), function() {
				frappe.set_route('Form', 'Sales Invoice', frm.doc.sales_invoice);
			}, __('View'));
		}
	},

	patient: function(frm) {
		if (frm.doc.patient && !frm.doc.healthcare_facility) {
			frappe.db.get_value('Patient', frm.doc.patient, 'healthcare_facility', (r) => {
				if (r && r.healthcare_facility) {
					frm.set_value('healthcare_facility', r.healthcare_facility);
				}
			});
		}
	}
});
