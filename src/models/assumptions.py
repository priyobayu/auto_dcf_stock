class Assumptions:

    def __init__(
        self,
        country,
        industry,
        revenue_growth_rate,
        operating_margin,
        target_operating_margin,
        tax_rate,
        risk_free_rate,
        terminal_growth_rate,
        sales_to_capital_ratio_init,
        sales_to_capital_ratio_final,
        cagr,
        forecast_years,
    ):

        self.country = country
        self.industry = industry
        self.revenue_growth_rate = revenue_growth_rate
        self.operating_margin = operating_margin
        self.target_operating_margin = target_operating_margin
        self.tax_rate = tax_rate
        self.risk_free_rate = risk_free_rate
        self.terminal_growth_rate = terminal_growth_rate
        self.sales_to_capital_ratio_init = sales_to_capital_ratio_init
        self.sales_to_capital_ratio_final = sales_to_capital_ratio_final
        self.cagr = cagr
        self.forecast_years = forecast_years
