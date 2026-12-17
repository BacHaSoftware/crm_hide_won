from lxml import etree

from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestOpportunityVisibility(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.lead_model = cls.env['crm.lead']
        cls.lead = cls.lead_model.create({
            'name': 'Won opportunity for visibility test',
            'type': 'opportunity',
            'partner_id': cls.env['res.partner'].create({'name': 'Visibility Test Customer'}).id,
        })

    def test_hide_marks_opportunity_hidden(self):
        self.lead.action_hide()
        self.assertTrue(self.lead.hide)

    def test_unhide_restores_opportunity_visibility(self):
        self.lead.action_hide()
        self.lead.action_unhide()
        self.assertFalse(self.lead.hide)

    def test_hidden_opportunity_excluded_by_module_domain(self):
        self.lead.action_hide()
        self.assertFalse(self.lead_model.search([
            ('hide', '=', False), ('id', '=', self.lead.id),
        ]))
        self.lead.action_unhide()
        self.assertIn(self.lead, self.lead_model.search([
            ('hide', '=', False), ('id', '=', self.lead.id),
        ]))

    def test_pipeline_action_has_hide_search_default(self):
        action = self.env.ref('crm.crm_lead_action_pipeline')
        context = action.context or '{}'
        self.assertIn('search_default_hide', context)
        self.assertEqual(action.search_view_id.model, 'crm.lead')
        arch = self.env['ir.ui.view'].get_view(action.search_view_id.id, 'search')['arch']
        root = etree.fromstring(arch.encode())
        hide_filters = root.xpath("//filter[@name='hide']")
        self.assertTrue(hide_filters)
        self.assertEqual(hide_filters[0].get('domain'), "[('hide', '=', False)]")
