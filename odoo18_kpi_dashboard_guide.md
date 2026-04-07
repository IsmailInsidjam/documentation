# Building KPI Dashboards in Odoo 18

This guide explains how to build Key Performance Indicator (KPI) dashboards in Odoo 18 using the Enterprise dashboard views and spreadsheet features.

## Overview

In Odoo 18, there are several ways to create KPI dashboards:

1. **Enterprise Dashboard Views** - Interactive dashboards with aggregations, charts, and widgets
2. **Spreadsheets** - Google Sheets or Odoo Spreadsheets integrated with live Odoo data
3. **SQL Views** - Custom models for complex reporting needs
4. **Graph/Pivot Views** - Built-in visualization tools

## Method 1: Enterprise Dashboard View

### Prerequisites
- Odoo Enterprise Edition
- `web_dashboard` module installed

### Basic Dashboard Structure

Create an XML file (e.g., `dashboard_views.xml`) in your module's `views/` directory:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_sales_dashboard" model="ir.ui.view">
        <field name="name">sales.dashboard</field>
        <field name="model">sale.order</field>
        <field name="arch" type="xml">
            <dashboard>
                <!-- Group 1: Key Metrics -->
                <group>
                    <aggregate name="total_revenue" 
                               string="Total Revenue" 
                               field="amount_total" 
                               group_operator="sum"
                               help="Sum of all confirmed orders"/>
                    
                    <aggregate name="avg_order_value" 
                               string="Average Order Value" 
                               field="amount_total" 
                               group_operator="avg"/>
                    
                    <aggregate name="order_count" 
                               string="Total Orders" 
                               field="id" 
                               group_operator="count"/>
                </group>
                
                <!-- Group 2: Charts -->
                <group>
                    <widget name="pie_chart" 
                            title="Orders by Stage" 
                            attrs="{'groupby': 'state'}"/>
                    
                    <widget name="bar_chart" 
                            title="Revenue by Salesperson" 
                            attrs="{'groupby': 'user_id', 'measure': 'amount_total'}"/>
                </group>
                
                <!-- Group 3: Sub-views -->
                <view type="graph"/>
                <view type="pivot"/>
            </dashboard>
        </field>
    </record>
    
    <!-- Add dashboard to action -->
    <record id="sale.sale_order_action" model="ir.actions.act_window">
        <field name="view_mode">tree,form,dashboard</field>
    </record>
</odoo>
```

### Dashboard Components

#### Aggregates
Display computed values from your data:

```xml
<aggregate name="metric_name"
           string="Display Label"
           field="field_name"
           group_operator="sum|avg|min|max|count|count_distinct"
           help="Tooltip description"
           domain="[('state', '=', 'sale')]"/>
```

Available operators:
- `sum` - Sum of field values
- `avg` - Average of field values
- `min` - Minimum value
- `max` - Maximum value
- `count` - Count of records
- `count_distinct` - Count of unique values

#### Widgets (Charts)

**Pie Chart:**
```xml
<widget name="pie_chart"
        title="Distribution by Category"
        attrs="{'groupby': 'category_id', 'measure': 'amount'}"/>
```

**Bar Chart:**
```xml
<widget name="bar_chart"
        title="Sales by Region"
        attrs="{'groupby': 'region_id', 'measure': 'revenue'}"/>
```

**Line Chart:**
```xml
<widget name="line_chart"
        title="Trend Over Time"
        attrs="{'groupby': 'date', 'measure': 'amount'}"/>
```

#### Sub-views
Embed other view types:

```xml
<view type="graph" ref="your_module.graph_view_id"/>
<view type="pivot" ref="your_module.pivot_view_id"/>
<view type="cohort" ref="your_module.cohort_view_id"/>
```

### Complete Example: CRM Dashboard

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_crm_lead_dashboard" model="ir.ui.view">
        <field name="name">crm.lead.dashboard</field>
        <field name="model">crm.lead</field>
        <field name="arch" type="xml">
            <dashboard>
                <!-- KPI Cards -->
                <group>
                    <aggregate name="total_leads" 
                               string="Total Leads" 
                               field="id" 
                               group_operator="count"/>
                    
                    <aggregate name="won_leads" 
                               string="Won Leads" 
                               field="id" 
                               group_operator="count"
                               domain="[('probability', '=', 100)]"/>
                    
                    <aggregate name="conversion_rate" 
                               string="Conversion Rate" 
                               field="probability" 
                               group_operator="avg"
                               help="Average probability of leads"/>
                    
                    <aggregate name="expected_revenue" 
                               string="Expected Revenue" 
                               field="expected_revenue" 
                               group_operator="sum"/>
                </group>
                
                <!-- Charts -->
                <group>
                    <widget name="pie_chart" 
                            title="Leads by Stage" 
                            attrs="{'groupby': 'stage_id'}"/>
                    
                    <widget name="bar_chart" 
                            title="Revenue by Sales Team" 
                            attrs="{'groupby': 'team_id', 'measure': 'expected_revenue'}"/>
                    
                    <widget name="line_chart" 
                            title="Lead Creation Trend" 
                            attrs="{'groupby': 'create_date', 'measure': 'id'}"/>
                </group>
                
                <!-- Detailed Views -->
                <view type="graph"/>
                <view type="pivot"/>
            </dashboard>
        </field>
    </record>
</odoo>
```

## Method 2: SQL Views for Complex KPIs

For advanced reporting needs, create custom SQL views:

### Python Model (`models/kpi_report.py`)

```python
from odoo import fields, models, tools


class KPIReport(models.Model):
    _name = 'kpi.report'
    _description = 'KPI Dashboard Report'
    _auto = False
    _rec_name = 'id'
    
    # Fields
    id = fields.Integer(string='ID', readonly=True)
    sale_order_id = fields.Many2one('sale.order', string='Sale Order', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer', readonly=True)
    amount_total = fields.Float(string='Total Amount', readonly=True)
    margin = fields.Float(string='Margin', readonly=True)
    margin_percent = fields.Float(string='Margin %', readonly=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('sent', 'Quotation Sent'),
        ('sale', 'Sales Order'),
        ('done', 'Locked'),
        ('cancel', 'Cancelled'),
    ], string='Status', readonly=True)
    date_order = fields.Datetime(string='Order Date', readonly=True)
    user_id = fields.Many2one('res.users', string='Salesperson', readonly=True)
    team_id = fields.Many2one('crm.team', string='Sales Team', readonly=True)
    
    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    row_number() OVER () as id,
                    so.id as sale_order_id,
                    so.partner_id,
                    so.amount_total,
                    so.amount_total - so.cost_price as margin,
                    CASE 
                        WHEN so.amount_total > 0 
                        THEN ((so.amount_total - so.cost_price) / so.amount_total * 100)
                        ELSE 0 
                    END as margin_percent,
                    so.state,
                    so.date_order,
                    so.user_id,
                    so.team_id
                FROM sale_order so
                WHERE so.state IN ('sale', 'done')
            )
        """ % (self._table,))
```

### Dashboard View (`views/kpi_report_views.xml`)

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Dashboard View -->
    <record id="view_kpi_dashboard" model="ir.ui.view">
        <field name="name">kpi.report.dashboard</field>
        <field name="model">kpi.report</field>
        <field name="arch" type="xml">
            <dashboard>
                <group>
                    <aggregate name="total_sales" 
                               string="Total Sales" 
                               field="amount_total" 
                               group_operator="sum"/>
                    
                    <aggregate name="avg_margin" 
                               string="Average Margin %" 
                               field="margin_percent" 
                               group_operator="avg"/>
                    
                    <aggregate name="total_orders" 
                               string="Completed Orders" 
                               field="id" 
                               group_operator="count"/>
                    
                    <aggregate name="total_margin" 
                               string="Total Margin" 
                               field="margin" 
                               group_operator="sum"/>
                </group>
                
                <group>
                    <widget name="pie_chart" 
                            title="Sales by Status" 
                            attrs="{'groupby': 'state'}"/>
                    
                    <widget name="bar_chart" 
                            title="Sales by Team" 
                            attrs="{'groupby': 'team_id', 'measure': 'amount_total'}"/>
                </group>
                
                <view type="graph"/>
                <view type="pivot"/>
            </dashboard>
        </field>
    </record>
    
    <!-- Menu Item -->
    <menuitem id="menu_kpi_dashboard"
              name="KPI Dashboard"
              parent="sale.sale_menu_root"
              action="action_kpi_dashboard"
              sequence="1"/>
    
    <!-- Window Action -->
    <record id="action_kpi_dashboard" model="ir.actions.act_window">
        <field name="name">KPI Dashboard</field>
        <field name="res_model">kpi.report</field>
        <field name="view_mode">dashboard,tree,pivot,graph</field>
    </record>
</odoo>
```

### Manifest File (`__manifest__.py`)

```python
{
    'name': 'KPI Dashboard',
    'version': '18.0.1.0.0',
    'category': 'Reporting',
    'summary': 'Custom KPI Dashboards for Odoo',
    'depends': ['sale', 'web_dashboard'],
    'data': [
        'security/ir.model.access.csv',
        'views/kpi_report_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
```

### Security File (`security/ir.model.access.csv`)

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_kpi_report_user,access.kpi.report.user,model_kpi_report,sales_team.group_sale_salesman,1,0,0,0
access_kpi_report_manager,access.kpi.report.manager,model_kpi_report,sales_team.group_sale_manager,1,1,1,1
```

## Method 3: Spreadsheet Integration

### Google Spreadsheet

1. **Enable Google Integration:**
   - Go to Settings → General Settings
   - Enable "Google Drive" and "Google Spreadsheet"
   - Get authorization code and link your Google account

2. **Create Spreadsheet from Odoo:**
   - Navigate to any list view (e.g., Sales Orders)
   - Click Favorites → Add to Google Spreadsheet
   - A new spreadsheet is created in your Google Drive

3. **Use Odoo Formulas:**

**Retrieve Data:**
```
=OE_BROWSE("sale.order";"name,amount_total,state";[["state","=","sale"]];"date_order desc";100)
```

**Retrieve Grouped Sums:**
```
=OE_READ_GROUP("sale.order";["amount_total:sum"];["team_id"];[["state","=","sale"]];"";0)
```

Formula syntax:
```
=OE_BROWSE(table; columns; filters; orderby; limit)
=OE_READ_GROUP(table; columns; group_by; filters; orderby; limit)
```

### Odoo Spreadsheet (Built-in)

Odoo 18 includes native spreadsheet functionality:

1. **Create New Spreadsheet:**
   - Go to Documents → Spreadsheets
   - Click Create
   - Choose template or start blank

2. **Insert Odoo Data:**
   - Click Insert → Odoo Data
   - Select model and fields
   - Apply filters and groupings

3. **Build KPI Dashboard:**
   - Use formulas to calculate KPIs
   - Insert charts and graphs
   - Create interactive filters
   - Share with team members

## Best Practices

### 1. Performance Optimization
- Use indexed fields in filters
- Limit the number of records displayed
- Use SQL views for complex calculations
- Cache frequently accessed data

### 2. User Experience
- Group related KPIs together
- Use clear, descriptive labels
- Add helpful tooltips
- Provide drill-down capabilities
- Use appropriate chart types

### 3. Security
- Define proper access rights
- Use domains to restrict data visibility
- Consider multi-company rules
- Test with different user groups

### 4. Maintenance
- Document your KPI calculations
- Version control your dashboard definitions
- Test with realistic data volumes
- Monitor query performance

## Common KPI Examples

### Sales KPIs
```xml
<aggregate name="monthly_revenue" 
           string="Monthly Revenue" 
           field="amount_total" 
           group_operator="sum"
           domain="[('date_order', '&gt;', (context_today() - relativedelta(months=1)).strftime('%Y-%m-%d'))]"/>

<aggregate name="win_rate" 
           string="Win Rate" 
           field="probability" 
           group_operator="avg"
           domain="[('stage_id.is_won', '=', True)]"/>
```

### Inventory KPIs
```xml
<aggregate name="stock_value" 
           string="Stock Value" 
           field="quantity" 
           group_operator="sum"/>

<aggregate name="turnover_rate" 
           string="Turnover Rate" 
           field="qty_delivered" 
           group_operator="sum"/>
```

### Project KPIs
```xml
<aggregate name="project_progress" 
           string="Average Progress" 
           field="progress" 
           group_operator="avg"/>

<aggregate name="on_time_delivery" 
           string="On-Time Delivery" 
           field="id" 
           group_operator="count"
           domain="[('date_deadline', '&gt;=', date_done)]"/>
```

## Troubleshooting

### Dashboard Not Showing
1. Check `view_mode` includes "dashboard"
2. Verify `web_dashboard` module is installed
3. Clear browser cache
4. Check user access rights

### Incorrect Calculations
1. Verify field names match exactly
2. Check domain filters
3. Ensure proper group_operator
4. Test SQL queries directly in database

### Performance Issues
1. Add indexes to filtered fields
2. Reduce record limits
3. Optimize SQL views
4. Use stored computed fields where appropriate

## Resources

- Official Documentation: `/content/developer/howtos/rdtraining/K_dashboard.rst`
- Reference: `/content/developer/reference/views/dashboard`
- GitHub Examples: https://github.com/odoo/enterprise (restricted access)

## Conclusion

Building effective KPI dashboards in Odoo 18 requires understanding:
- Dashboard view structure and components
- When to use SQL views vs standard models
- Spreadsheet integration options
- Performance considerations
- Security and access control

Start with simple aggregates and gradually add complexity as needed. Always test with realistic data and validate calculations against known values.
