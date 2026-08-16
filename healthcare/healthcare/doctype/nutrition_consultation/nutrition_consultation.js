// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Nutrition Consultation', {
	setup: function(frm) {
		frm.set_query('nutritionist', function() {
			const filters = { status: 'Active', practitioner_role: 'Nutritionist' };
			if (frm.doc.healthcare_facility) {
				return {
					query: 'healthcare.healthcare.doctype.healthcare_facility.healthcare_facility.get_facility_practitioner_list',
					filters: Object.assign({ healthcare_facility: frm.doc.healthcare_facility }, filters)
				};
			}
			return { filters };
		});
		frm.set_query('nutrition_plan', function() {
			return {
				filters: {
					patient: frm.doc.patient || undefined,
					status: ['!=', 'Cancelled']
				}
			};
		});
		frm.set_query('healthcare_facility', function() {
			return { filters: { is_active: 1 } };
		});
	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.invoiced) {
			frm.add_custom_button(__('Healthcare Bill'), function() {
				frappe.call({
					method: 'healthcare.healthcare.doctype.healthcare_bill.healthcare_bill.create_bill_from_nutrition_consultation',
					args: { consultation: frm.doc.name },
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
