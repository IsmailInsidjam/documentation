# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.tools import sql


class TtKpiDashboard(models.Model):
    _name = 'tt.kpi.dashboard'
    _description = 'KPI Dashboard Configuration'
    _order = 'sequence, name'

    name = fields.Char(string='Dashboard Name', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
    
    # Dashboard items (KPIs)
    line_ids = fields.One2many('tt.kpi.dashboard.line', 'dashboard_id', string='KPI Lines')
    
    def action_refresh_data(self):
        """Refresh all KPI data in the dashboard"""
        for line in self.line_ids:
            line._compute_kpi_value()
        return True


class TtKpiDashboardLine(models.Model):
    _name = 'tt.kpi.dashboard.line'
    _description = 'KPI Dashboard Line'
    _order = 'sequence, name'

    dashboard_id = fields.Many2one('tt.kpi.dashboard', string='Dashboard', required=True, ondelete='cascade')
    name = fields.Char(string='KPI Name', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    
    # KPI Type
    kpi_type = fields.Selection([
        ('number', 'Number'),
        ('percentage', 'Percentage'),
        ('currency', 'Currency'),
        ('chart_bar', 'Bar Chart'),
        ('chart_line', 'Line Chart'),
        ('chart_pie', 'Pie Chart'),
    ], string='KPI Type', default='number', required=True)
    
    # Data Source
    model_name = fields.Char(string='Model', help="Technical name of the model (e.g., sale.order)")
    domain = fields.Char(string='Domain', default="[]", help="Domain filter for records")
    field_name = fields.Char(string='Field to Aggregate', help="Field to aggregate (e.g., amount_total)")
    aggregate_func = fields.Selection([
        ('sum', 'Sum'),
        ('avg', 'Average'),
        ('count', 'Count'),
        ('max', 'Maximum'),
        ('min', 'Minimum'),
    ], string='Aggregate Function', default='sum')
    
    # Computed Values
    kpi_value = fields.Float(string='Current Value', compute='_compute_kpi_value', store=False)
    kpi_value_formatted = fields.Char(string='Formatted Value', compute='_compute_kpi_value', store=False)
    previous_value = fields.Float(string='Previous Period Value', compute='_compute_kpi_value', store=False)
    variation = fields.Float(string='Variation %', compute='_compute_kpi_value', store=False)
    
    # Chart Data (for chart types)
    chart_data = fields.Text(string='Chart Data JSON', compute='_compute_chart_data', store=False)
    
    @api.depends('model_name', 'domain', 'field_name', 'aggregate_func')
    def _compute_kpi_value(self):
        for line in self:
            line.kpi_value = 0.0
            line.kpi_value_formatted = "0"
            line.previous_value = 0.0
            line.variation = 0.0
            
            if not line.model_name or not line.field_name:
                continue
                
            try:
                model = self.env[line.model_name]
                
                # Current period calculation
                domain = safe_eval(line.domain) if line.domain and line.domain != '[]' else []
                
                if line.aggregate_func == 'count':
                    line.kpi_value = float(model.search_count(domain))
                else:
                    result = model.read_group(domain, [line.field_name], [])
                    if result and len(result) > 0:
                        line.kpi_value = result[0].get('__count') if line.aggregate_func == 'count' else result[0].get(line.field_name, 0.0)
                        if line.aggregate_func == 'avg' and '__count' in result[0]:
                            # For average, we might need special handling depending on the field
                            pass
                    
                # Format value based on type
                if line.kpi_type == 'currency':
                    line.kpi_value_formatted = f"${line.kpi_value:,.2f}"
                elif line.kpi_type == 'percentage':
                    line.kpi_value_formatted = f"{line.kpi_value:.1f}%"
                else:
                    line.kpi_value_formatted = f"{line.kpi_value:,.0f}" if line.kpi_value == int(line.kpi_value) else f"{line.kpi_value:.2f}"
                    
            except Exception as e:
                line.kpi_value_formatted = f"Error: {str(e)}"
    
    @api.depends('kpi_type', 'model_name', 'domain')
    def _compute_chart_data(self):
        for line in self:
            line.chart_data = '{}'
            if line.kpi_type not in ['chart_bar', 'chart_line', 'chart_pie']:
                continue
                
            try:
                if not line.model_name:
                    continue
                    
                model = self.env[line.model_name]
                domain = safe_eval(line.domain) if line.domain and line.domain != '[]' else []
                
                # Example: Group by date for line/bar charts
                # This is a simplified example - in production you'd want more sophisticated grouping
                if line.kpi_type == 'chart_pie':
                    # Example: Group by stage for CRM opportunities
                    if line.model_name == 'crm.lead':
                        groups = model.read_group(domain, ['stage_id'], ['stage_id'])
                        labels = [g.get('stage_id_display', 'Unknown') for g in groups]
                        values = [g.get('__count') for g in groups]
                        line.chart_data = f'{{"labels": {labels}, "values": {values}}}'
                    else:
                        line.chart_data = '{"labels": [], "values": []}'
                else:
                    # For bar/line charts, return empty structure (implement based on needs)
                    line.chart_data = '{"labels": [], "values": []}'
                    
            except Exception:
                line.chart_data = '{"error": "Could not compute chart data"}'


def safe_eval(s):
    """Safely evaluate a string containing a Python literal or container display."""
    import ast
    try:
        return ast.literal_eval(s)
    except (ValueError, SyntaxError):
        return []
