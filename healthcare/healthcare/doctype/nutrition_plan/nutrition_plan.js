// Copyright (c) 2026, JK Lifestyle Digital Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Nutrition Plan', {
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
		frm.set_query('healthcare_facility', function() {
			return { filters: { is_active: 1 } };
		});
		frm.set_query('patient', function() {
			return { filters: { status: 'Active' } };
		});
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
