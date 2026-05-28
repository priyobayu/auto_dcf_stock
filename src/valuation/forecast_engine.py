from src.models.forecast import Forecast


class ForecastEngine:

    def forecast(self, financial_data, assumptions):

        current_revenue = (
            financial_data.revenue
        )

        revenues = self.forecast_revenue(
            current_revenue,
            assumptions.revenue_growth_rate,
            assumptions.terminal_growth_rate,
            assumptions.forecast_years
        )

        ebit = self.forecast_ebit(
            revenues,
            assumptions.operating_margin
        )

        nopat, reinvestment, fcff = self.forecast_fcff(
            revenues,
            ebit,
            assumptions.tax_rate,
            financial_data.tax_provision / financial_data.pretax_income if financial_data.pretax_income != 0 else 0,
            assumptions.sales_to_capital_ratio_init
        )

        print(revenues)

        return Forecast(
            revenue=revenues,
            ebit=ebit,
            nopat=nopat,
            reinvestment=reinvestment,
            fcff=fcff
        )
        
    def forecast_revenue(self, current_revenue, initial_growth_rate, terminal_growth_rate, years):

        revenues = [current_revenue]

        for year in range(0, years):
            current_revenue = revenues[-1] if revenues else current_revenue
            if year < 5:
                rate = initial_growth_rate
            else:
                rate = rate - (initial_growth_rate - terminal_growth_rate) / 5
            
            next_revenue = current_revenue * (1 + rate)
            revenues.append(next_revenue)

        return revenues
    
    def forecast_ebit(self, revenues, operating_margin):
        ebit = [revenue * operating_margin for revenue in revenues]
        return ebit
    
    def forecast_fcff(self, revenues, ebit, tax_rate, eff_tax_rate, sales_to_capital_ratio):
        fcff = []
        nopat = []
        reinvestment = []

        for i in range(len(revenues)):

            # =====================================
            # Calculate after-tax operating income
            # =====================================

            if i <= 5:
                use_tax_rate = eff_tax_rate
            else:
                use_tax_rate = use_tax_rate - (eff_tax_rate - tax_rate) / 5

            nopat_value = (
                ebit[i]* (1 - use_tax_rate)
            )
            
            nopat.append(nopat_value)

            # =====================================
            # Calculate revenue growth
            # =====================================

            if i == 0:

                revenue_change = 0

            else:

                revenue_change = (
                    revenues[i]
                    - revenues[i - 1]
                )

            # =====================================
            # Calculate reinvestment
            # =====================================

            reinvestment_value = (
                revenue_change
                / sales_to_capital_ratio
            )

            reinvestment.append(reinvestment_value)

            # =====================================
            # Calculate FCFF
            # =====================================

            fcff_value = (
                nopat_value
                - reinvestment_value
            )

            fcff.append(fcff_value)

        return nopat, reinvestment, fcff
    