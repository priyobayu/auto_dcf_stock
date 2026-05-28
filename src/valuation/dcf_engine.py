import pandas as pd

class DCFValuationEngine:
    def __init__(self):
        pass

    def run_valuation(self, forecast, assumptions, cost_of_capital, shares_outstanding, terminal_disc_rate):
        discount_rate = cost_of_capital
        present_value,cdf = self.calculate_present_value(
            forecast.fcff, discount_rate, terminal_disc_rate
            )
        
        terminal_pv = self.calculate_terminal_value(
            forecast.fcff[-1], terminal_disc_rate, discount_rate, cdf
            )
        
        total_value = present_value + terminal_pv
        intrinsic_value_per_share = self.calculate_intrinsic_value(
            present_value, terminal_pv, assumptions, cost_of_capital
            )/shares_outstanding

        df_value = pd.DataFrame({
            "Present Value": [present_value],
            "Terminal Value": [terminal_pv],
            "Intrinsic Value": [intrinsic_value_per_share]
        })

        return df_value

    
    def calculate_intrinsic_value(self, present_value, terminal_value, assumptions, cost_of_capital):
        discount_rate = cost_of_capital
        total_value = present_value + terminal_value
        intrinsic_value_per_share = total_value  # Simplified for demonstration
        return intrinsic_value_per_share
    
    def calculate_present_value(self, cash_flows, discount_rate, terminal_disc_rate):
        present_value = 0
        cum_disc_factor = 1
        for i, cash_flow in enumerate(cash_flows):
            if i==0:
                continue
            elif i<5:
                rate = discount_rate
            else:
                rate =  rate - (discount_rate - terminal_disc_rate) / 5
            cum_disc_factor = cum_disc_factor/(1+rate)
            present_value += cash_flow * cum_disc_factor
        return present_value, cum_disc_factor
    
    def calculate_terminal_value(self, last_cash_flow, terminal_rate, discount_rate, cdf):
        terminal_value = last_cash_flow / terminal_rate
        terminal_pv = terminal_value * cdf
        return terminal_pv